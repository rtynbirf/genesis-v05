# -*- coding: utf-8 -*-
"""GENESIS ENGINE v3 — детерминированный исполнитель и планировщик ресурсов
(Orchestrator/Scheduler, ТЗ §4.5; M4–M6).

Механизм из ТЗ GENESIS_ENGINE_ARCHITECTURE_TARGET_v1.md §4.5:

  Own task state, queues, leases, retries, deadlines, cancellation, locks,
  concurrency, and resource budgets. Execution is idempotent where possible.
  Every state transition is recorded. Failed or timed-out work is not
  silently treated as completed.

И DoD §7:
  п.4 «schedules independent tasks concurrently within budgets»,
  п.7 «detects a seeded failure and replans only affected work»,
  п.8 «resumes after interruption without corrupting state or duplicating
      non-idempotent actions».

Практика мира: Temporal (durable execution: idempotency keys, retry policy),
Airflow (waves/frontiers), TPS heijunka (выравнивание лайнов по ресурсам).

Исполнитель LocalExecutor — МОК-исполнение для proving workload (M4 ТЗ прямо
разрешает local/mock tasks): материализует выходы операции как файлы,
детерминированно, с хэшем; внедрение дефекта — только явно заданным
fail-набором (никогда не маскируется как успех).
"""
from __future__ import annotations

import json
import pathlib
from dataclasses import dataclass, field

from .core import Registry, DependencyEngine, StateMachine, IllegalTransition, SATISFYING
from .artifacts import ArtifactRegistry, inputs_signature
from .planning import Plan
from .events import Ledger

BUDGET_KEYS = ("max_ops", "max_waves", "max_retries", "max_parallel")


class SchedulerInterrupted(Exception):
    """Исполнение прервано (имитация сбоя среды) — состояние сохранено в журнале."""


# ---------------------------------------------------------------- исполнитель
class LocalExecutor:
    """Мок-исполнение операции: детерминированная материализация выходов.

    Инъекция дефекта ТОЛЬКО явная: fail_ops (отказ на попытке ≤ fail_attempts),
    crash_ops (исключение среды — имитация прерывания).
    """

    def __init__(self, run_dir: pathlib.Path, artifacts: ArtifactRegistry,
                 ledger: Ledger, fail_ops: set[str] | None = None,
                 fail_attempts: int = 1, crash_ops: set[str] | None = None,
                 omit_evidence_ops: set[str] | None = None):
        self.run_dir = pathlib.Path(run_dir)
        self.artifacts = artifacts
        self.ledger = ledger
        self.fail_ops = set(fail_ops or [])
        self.fail_attempts = fail_attempts
        self.crash_ops = set(crash_ops or [])
        self.omit_evidence_ops = set(omit_evidence_ops or [])

    def execute(self, op, attempt: int) -> dict:
        op_id = op.id
        if op_id in self.crash_ops:
            raise SchedulerInterrupted(f"{op_id}: сбой среды (имитация прерывания)")
        if op_id in self.fail_ops and attempt <= self.fail_attempts:
            return {"ok": False, "reason": f"дефект исполнителя: {op_id} попытка {attempt}"}
        if op_id in self.omit_evidence_ops:
            # генератор ЗАЯВЛЯЕТ успех без доказательства — ворота обязаны это поймать
            return {"ok": True, "reason": "заявлено без доказательства (инъекция для DoD-6)",
                    "artifact": None, "uri": "", "sha256": ""}
        # детерминированное содержание артефакта: контракт операции + попытка
        steps_text = " | ".join(
            f"{st.get('no')}:{st.get('action', '')}" for st in op.steps[:12])
        content = (
            f"ARTIFACT {op_id}\noperation: {op.op_text}\nfamily: {op.family}\n"
            f"attempt: {attempt}\nsteps: {steps_text}\noutputs: {', '.join(op.outputs[:4])}\n"
        ).encode("utf-8")
        self.run_dir.mkdir(parents=True, exist_ok=True)
        path = self.run_dir / f"{op_id}.txt"
        path.write_bytes(content)
        parents = [f"ART-{d}" for d in getattr(op, "_plan_inputs", [])] or \
                  [f"ART-{d}" for d in (op.depends_on[:3])]
        art, created = self.artifacts.register(
            artifact_id=f"ART-{op_id}", type_=op.family, content=content,
            uri=str(path), producer_task=op_id, source_inputs=parents,
            seq=self.ledger.clock, verification_status="PASS",
            evidence_links=[f"inputs:{inputs_signature({d: 'exec' for d in op.depends_on[:3]})}"],
        )
        return {"ok": True, "artifact": art.versioned_id, "created": created,
                "uri": str(path), "sha256": art.content_hash}


# ---------------------------------------------------------------- бюджеты
@dataclass
class SchedulerBudget:
    max_ops: int = 64
    max_waves: int = 32
    max_retries: int = 2
    max_parallel: int = 4

    @classmethod
    def from_intent(cls, intent) -> "SchedulerBudget":
        b = intent.budget or {}
        return cls(max_ops=int(b.get("max_ops", 64)),
                   max_waves=int(b.get("max_waves", 32)),
                   max_retries=int(b.get("max_retries", 2)),
                   max_parallel=int(b.get("max_parallel", 4)))


# ---------------------------------------------------------------- планировщик
class Scheduler:
    """Волны × лайны: параллельные фронтиры в бюджетах, лизы, ретраи,
    отмена, resume по журналу (idempotency keys)."""

    def __init__(self, reg: Registry, deps: DependencyEngine, sm: StateMachine,
                 ledger: Ledger, artifacts: ArtifactRegistry,
                 executor: LocalExecutor, budget: SchedulerBudget | None = None,
                 cancel_ops: set[str] | None = None):
        self.reg = reg
        self.deps = deps
        self.sm = sm
        self.ledger = ledger
        self.artifacts = artifacts
        self.executor = executor
        self.budget = budget or SchedulerBudget()
        self.cancel_ops = set(cancel_ops or [])
        self.used_ops = 0
        self.used_waves = 0

    # ------------------------------------------------------------ resume-знания
    def _executed_keys(self, run_id: str) -> dict[str, list[dict]]:
        """Идемпотентность: что уже исполнено в этом run_id по журналу."""
        done: dict[str, list[dict]] = {}
        for ev in self.ledger.of_type("op_executed"):
            if ev["payload"].get("run_id") == run_id:
                done.setdefault(ev["payload"]["op"], []).append(ev["payload"])
        return done

    # ------------------------------------------------------------ лайны волны
    def _lanes(self, wave_ops: list[str]) -> list[list[str]]:
        """Heijunka-выравнивание: операции с общими инструментами не в одном
        лайне (ресурсная эксклюзия); лайнов ≤ max_parallel; пока лайны можно
        открывать — независимые операции расходятся по новым лайнам (максимум
        параллелизма фронтира), дальше — в наименее загруженный совместимый."""
        lanes: list[dict] = []          # [{"tools": set, "ops": [ids]}]
        for oid in wave_ops:
            tools = {t.lower() for t in (self.reg.get(oid).tools or [])}
            # 1) эксклюзия: операции с тем же инструментом — в ОДИН лайн
            #    (лайны идут параллельно, внутри лайна — последовательно)
            overlap = [L for L in lanes if L["tools"] & tools]
            if overlap:
                target = min(overlap, key=lambda L: len(L["ops"]))
            elif len(lanes) < self.budget.max_parallel:
                target = None           # 2) новый лайн — максимум параллелизма
            elif lanes:
                target = min(lanes, key=lambda L: len(L["ops"]))  # 3) вынужденно
            else:
                target = None
            if target is None:
                lanes.append({"tools": tools, "ops": [oid]})
            else:
                target["tools"] |= tools
                target["ops"].append(oid)
        return [lane["ops"] for lane in lanes]

    # ------------------------------------------------------------ главный прогон
    def run(self, plan: Plan, run_id: str, abort_after_ops: int | None = None) -> dict:
        """Исполняет план по волнам. Прерывание (abort_after_ops) имитирует
        сбой среды: исключение после N исполненных операций; состояние —
        в журнале, resume продолжает без дубликатов."""
        executed, skipped_resume, cancelled, retries, blocked = ([] for _ in range(5))
        failed_final: list[str] = []
        op_executed_total = 0
        done_map = self._executed_keys(run_id)

        # переиспользование принятых артефактов фиксируется событием (DoD-3)
        for oid, node in plan.nodes.items():
            if node.decision == "REUSED":
                self.ledger.append("artifact_reused",
                                   {"run_id": run_id, "op": oid},
                                   actor="scheduler", reason=node.reason)

        for wno, wave in enumerate(plan.waves):
            if self.used_waves >= self.budget.max_waves:
                self.ledger.append("budget_exhausted",
                                   {"run_id": run_id, "kind": "max_waves",
                                    "limit": self.budget.max_waves},
                                   actor="scheduler", reason="бюджет волн исчерпан")
                break
            self.used_waves += 1
            lanes = self._lanes(wave)
            self.ledger.append("wave_executed",
                               {"run_id": run_id, "wave": wno, "lanes": len(lanes),
                                "ops": sum(len(l) for l in lanes)},
                               actor="scheduler", reason="фронтир зависимостей: входы готовы")
            for lane_no, lane_ops in enumerate(lanes):
                for oid in lane_ops:
                    if abort_after_ops is not None and op_executed_total >= abort_after_ops:
                        raise SchedulerInterrupted(
                            f"run {run_id}: прервано после {op_executed_total} исполнений")
                    node = plan.nodes.get(oid)
                    if node is None:
                        continue
                    op = self.reg.get(oid)
                    # уже принято в реестре — повторно не производим (DoD-3)
                    if op.status in SATISFYING:
                        skipped_resume.append(oid)
                        continue
                    if oid in self.cancel_ops:
                        cancelled.append(oid)
                        self.ledger.append("cancelled",
                                           {"run_id": run_id, "op": oid},
                                           actor="scheduler", reason="явная отмена")
                        continue
                    if any(e.get("ok") for e in done_map.get(oid, [])):
                        # resume: успешно исполнено по журналу — НЕ дублируем
                        skipped_resume.append(oid)
                        continue
                    # зависимости на момент исполнения: отказ предка не
                    # маскируется — потомок честно блокируется (DoD-7)
                    reused_ok = {d for d in self.deps.deps_of(oid)
                                 if (plan.nodes.get(d) is not None
                                     and plan.nodes[d].decision == "REUSED")}
                    unsat = [d for d in self.deps.deps_of(oid)
                             if self.reg.get(d).status not in SATISFYING
                             and d not in reused_ok]
                    if unsat:
                        self._safe_transition(oid, "BLOCKED", f"scheduler:{run_id}",
                                              "зависимость не принята: " +
                                              ", ".join(sorted(unsat)[:3]))
                        self.ledger.append("op_executed",
                                           {"run_id": run_id, "op": oid, "attempt": 0,
                                            "ok": False,
                                            "reason": "зависимость не принята: " +
                                                      ", ".join(sorted(unsat)[:3])},
                                           actor="scheduler", reason="блокировка по предку")
                        blocked.append(oid)
                        continue
                    if self.used_ops >= self.budget.max_ops:
                        self.ledger.append("budget_exhausted",
                                           {"run_id": run_id, "kind": "max_ops",
                                            "limit": self.budget.max_ops},
                                           actor="scheduler", reason="бюджет операций исчерпан")
                        return self._report(run_id, plan, executed, skipped_resume,
                                            cancelled, retries, blocked, failed_final)
                    attempt = len(done_map.get(oid, [])) + 1
                    ok = self._run_single(plan, run_id, oid, attempt,
                                          retries, blocked, failed_final)
                    op_executed_total += 1
                    self.used_ops += 1
                    if ok:
                        executed.append(oid)
                    # ретрай-петля в бюджетах
                    local_retries = 0
                    while (not ok and local_retries < self.budget.max_retries
                           and self.used_ops < self.budget.max_ops):
                        local_retries += 1
                        retries.append(oid)
                        attempt += 1
                        self.used_ops += 1
                        op_executed_total += 1
                        ok = self._run_single(plan, run_id, oid, attempt,
                                              retries, blocked, failed_final)
                        if ok:
                            executed.append(oid)
        return self._report(run_id, plan, executed, skipped_resume,
                            cancelled, retries, blocked, failed_final)

    # ------------------------------------------------------------ одна операция
    def _run_single(self, plan: Plan, run_id: str, oid: str, attempt: int,
                    retries: list, blocked: list, failed_final: list) -> bool:
        op = self.reg.get(oid)
        node = plan.nodes[oid]
        # входы для сигнатуры reuse (честная привязка артефактов)
        dep_ids = self.deps.deps_of(oid)[:3]
        op._plan_inputs = dep_ids
        input_sig = inputs_signature({
            d: (self.artifacts.latest(f"ART-{d}").content_hash
                if self.artifacts.latest(f"ART-{d}") else "none")
            for d in dep_ids
        })
        # переходы: старт
        start_state = op.status
        try:
            if start_state == "NOT_STARTED":
                self.sm.transition(oid, "IN_PROGRESS", actor=f"scheduler:{run_id}",
                                   reason=f"попытка {attempt}")
            elif start_state == "BLOCKED":
                self.sm.transition(oid, "IN_PROGRESS", actor=f"scheduler:{run_id}",
                                   reason=f"resume после блокировки, попытка {attempt}")
            elif start_state == "NEEDS_REVISION":
                self.sm.transition(oid, "IN_PROGRESS", actor=f"scheduler:{run_id}",
                                   reason=f"доработка, попытка {attempt}")
        except IllegalTransition:
            return False
        try:
            result = self.executor.execute(op, attempt)
        except SchedulerInterrupted as e:
            self._safe_transition(oid, "BLOCKED", f"scheduler:{run_id}",
                                  f"сбой среды: {e}")
            self.ledger.append("op_executed",
                               {"run_id": run_id, "op": oid, "attempt": attempt,
                                "ok": False, "reason": str(e)},
                               actor="scheduler", reason="сбой среды")
            blocked.append(oid)
            return False
        ok = bool(result.get("ok"))
        # верификация доказательства: исполнитель заявил успех — доказательство
        # (файл артефакта) обязано существовать (DoD-6: генератор не сертифицирует себя)
        if ok:
            art = self.artifacts.latest(f"ART-{oid}")
            uri = pathlib.Path(result.get("uri", ""))
            if art is None or not uri.is_file() or uri.stat().st_size == 0:
                ok = False
                result = {"ok": False,
                          "reason": "доказательство отсутствует/пусто — APPROVED запрещён"}
        self.ledger.append("op_executed",
                           {"run_id": run_id, "op": oid, "attempt": attempt, "ok": ok,
                            "artifact": result.get("artifact"),
                            "reason": result.get("reason", "")},
                           actor="scheduler", reason=f"wave {node.wave} lane")
        if not ok:
            self._safe_transition(oid, "NEEDS_REVISION", f"scheduler:{run_id}",
                                  result.get("reason", "дефект"))
            return False
        # REVIEW → APPROVED (доказательство проверено)
        cur = op.status
        if cur == "IN_PROGRESS":
            self._safe_transition(oid, "REVIEW", f"scheduler:{run_id}", "артефакт подан")
        cur = op.status
        if cur == "REVIEW":
            self._safe_transition(oid, "APPROVED", f"scheduler:{run_id}",
                                  f"доказательство принято: {result.get('artifact')}")
        return op.status == "APPROVED"

    def _safe_transition(self, oid: str, dst: str, actor: str, reason: str) -> None:
        try:
            self.sm.transition(oid, dst, actor=actor, reason=reason)
        except IllegalTransition:
            pass

    # ------------------------------------------------------------ отчёт
    def _report(self, run_id: str, plan: Plan, executed: list, skipped_resume: list,
                cancelled: list, retries: list, blocked: list, failed_final: list) -> dict:
        return {
            "run_id": run_id,
            "executed": sorted(set(executed)),
            "skipped_resume": sorted(set(skipped_resume)),
            "cancelled": sorted(set(cancelled)),
            "retries": sorted(set(retries)),
            "blocked": sorted(set(blocked)),
            "failed_final": sorted(set(failed_final)),
            "waves_used": self.used_waves,
            "budget": {"max_ops": self.budget.max_ops, "max_waves": self.budget.max_waves,
                       "max_retries": self.budget.max_retries,
                       "max_parallel": self.budget.max_parallel,
                       "used_ops": self.used_ops},
            "plan_totals": plan.to_dict()["totals"],
        }
