# -*- coding: utf-8 -*-
"""GENESIS ENGINE — ядро: онтология, машина состояний, движок зависимостей.

Механизмы GENESIS, реализованные здесь как исполняемый код:
  1. Process Ontology    — реестр 1585 операций + база алгоритмов (загрузка, индексация)
  7. State Machine       — легальные переходы статусов, запрет нелегальных
  2. Dependency Engine   — топологическое разрешение depends_on, детект циклов,
                           готовность операции = все зависимости APPROVED/LOCKED

Данные берутся ТОЛЬКО из репозитория (self-contained): QA может запустить
движок на чистом клоне без внешних зависимостей.
"""
from __future__ import annotations

import json
import pathlib
from dataclasses import dataclass, field

PKG = pathlib.Path(__file__).resolve().parent
ENGINE_ROOT = PKG.parent                     # GENESIS/engine
REPO_ROOT = ENGINE_ROOT.parent.parent        # корень репозитория genesis-v05

DB_PATH = ENGINE_ROOT / "data" / "algorithms_1585.json"
REGISTRY_PATH = (
    REPO_ROOT / "GENESIS" / "production" / "full-cycle-1585" / "full_cycle_registry_1585.json"
)

# ------------------------------------------------------------------ состояния
STATES = [
    "NOT_STARTED",     # не начата
    "READY",           # зависимости удовлетворены — можно стартовать (вычисляется)
    "IN_PROGRESS",     # исполнитель работает
    "REVIEW",          # артефакт подан на проверку
    "NEEDS_REVISION",  # проверка вернула на доработку (возврат к IN_PROGRESS)
    "NEEDS_RECHECK",   # каскад: отказ предка → зависимые APPROVED требуют перепроверки
    "BLOCKED",         # блокировка с доказательством (BLOCKED_WITH_EVIDENCE)
    "APPROVED",        # проверка пройдена (ворота/контроль качества)
    "LOCKED",          # зафиксировано, изменение только через смену-рекорд
]

# легальные переходы машины состояний
TRANSITIONS = {
    "NOT_STARTED":    {"READY", "IN_PROGRESS", "BLOCKED"},
    "READY":          {"IN_PROGRESS", "BLOCKED"},
    "IN_PROGRESS":    {"REVIEW", "BLOCKED", "NEEDS_REVISION"},
    "REVIEW":         {"APPROVED", "NEEDS_REVISION"},
    "NEEDS_REVISION": {"IN_PROGRESS", "BLOCKED"},
    "NEEDS_RECHECK":  {"REVIEW", "APPROVED", "BLOCKED"},
    "BLOCKED":        {"IN_PROGRESS", "NOT_STARTED", "READY"},
    "APPROVED":       {"LOCKED", "NEEDS_RECHECK"},
    "LOCKED":         {"NEEDS_RECHECK"},
}

# статусы-свидетельства, удовлетворяющие зависимость
SATISFYING = {"APPROVED", "LOCKED"}

# человек-ворота: семейство APPROVE никогда не подписывается машиной
HUMAN_GATE_FAMILIES = {"APPROVE"}


class IllegalTransition(Exception):
    """Попытка нелегального перехода машины состояний."""


def can_transition(src: str, dst: str) -> bool:
    return dst in TRANSITIONS.get(src, set())


# ------------------------------------------------------------------ онтология
@dataclass
class Operation:
    """Одна операция производственного цикла (из базы алгоритмов)."""
    id: str
    global_no: int
    hier: str
    stage: int | None
    stage_title: str
    op_text: str
    mode: str                  # sequential | cross
    family: str
    agent_role: str
    trigger: str
    steps: list = field(default_factory=list)
    gate: dict = field(default_factory=dict)
    outputs: list = field(default_factory=list)
    evidence: list = field(default_factory=list)
    fallback: str = ""
    tools: list = field(default_factory=list)
    depends_on: list = field(default_factory=list)
    gate_ref: str | None = None
    # живое состояние (из реестра/стора)
    status: str = "NOT_STARTED"

    @property
    def is_cross(self) -> bool:
        return self.mode == "cross"

    @property
    def is_human_gate(self) -> bool:
        return self.family in HUMAN_GATE_FAMILIES


class Registry:
    """Механизм 1 — Process Ontology: единый индекс 1585 операций + 16 ворот."""

    def __init__(self, db_path: pathlib.Path = DB_PATH, registry_path: pathlib.Path = REGISTRY_PATH):
        self.db = json.loads(pathlib.Path(db_path).read_text(encoding="utf-8"))
        self.rules: list[str] = self.db["production_cycle_rules"]
        self.catalog_gates: dict[str, dict] = {g["id"]: g for g in self.db["gates"]}
        self.ops: dict[str, Operation] = {}
        for a in self.db["algorithms"]:
            ev = a.get("evidence", [])
            if isinstance(ev, str):
                ev = [ev] if ev else []
            self.ops[a["id"]] = Operation(
                id=a["id"], global_no=a["global_no"], hier=a["hier"],
                stage=a["stage"], stage_title=a["stage_title"], op_text=a["op_text"],
                mode=a["mode"], family=a["family"], agent_role=a["agent_role"],
                trigger=a["trigger"], steps=a["steps"], gate=a.get("gate", {}),
                outputs=a.get("outputs", []), evidence=ev, fallback=a.get("fallback", ""),
                tools=a.get("tools", []), depends_on=a.get("depends_on", []),
                gate_ref=a.get("gate_ref"),
            )
        self._by_no: dict[int, str] | None = None
        # живые статусы из реестра дорожной карты (5-й элемент кортежа)
        self.roadmap = json.loads(pathlib.Path(registry_path).read_text(encoding="utf-8"))
        for no, _text, _stage, _st_title, status in self.roadmap["item_registry"]:
            oid = self.ops_by_no().get(no)
            op = self.ops.get(oid) if oid else None
            if op is not None:
                op.status = status

    def ops_by_no(self) -> dict[int, str]:
        """global_no -> OPS-id (ленивый индекс)."""
        if self._by_no is None:
            self._by_no = {op.global_no: op.id for op in self.ops.values()}
        return self._by_no

    def get(self, op_id: str) -> Operation:
        return self.ops[op_id]

    def stage_ops(self, stage: int) -> list[Operation]:
        return sorted(
            (o for o in self.ops.values() if o.stage == stage),
            key=lambda o: o.global_no,
        )

    @property
    def stages(self) -> list[int]:
        return sorted({o.stage for o in self.ops.values() if o.stage is not None})

    @property
    def cross_ops(self) -> list[Operation]:
        return sorted(
            (o for o in self.ops.values() if o.is_cross),
            key=lambda o: o.global_no,
        )

    def stats(self) -> dict:
        fams: dict[str, int] = {}
        for o in self.ops.values():
            fams[o.family] = fams.get(o.family, 0) + 1
        statuses: dict[str, int] = {}
        for o in self.ops.values():
            statuses[o.status] = statuses.get(o.status, 0) + 1
        return {
            "total": len(self.ops),
            "stage_ops": len(self.ops) - len(self.cross_ops),
            "cross_ops": len(self.cross_ops),
            "gates": len(self.catalog_gates),
            "stages": len(self.stages),
            "families": dict(sorted(fams.items(), key=lambda kv: -kv[1])),
            "statuses": statuses,
        }


class DependencyEngine:
    """Механизм 2 — Dependency Engine: depends_on → готовность, порядок, циклы."""

    def __init__(self, registry: Registry):
        self.reg = registry
        self._order: list[str] | None = None

    def deps_of(self, op_id: str) -> list[str]:
        """Список OPS-id зависимостей. Зависимости в базе задаются номера
        этапов/иерархией — нормализуем: ссылки вида 'Э..' и 'OPS-..'."""
        op = self.reg.get(op_id)
        out = []
        for dep in op.depends_on:
            dep = dep.strip()
            if dep.startswith("OPS-"):
                out.append(dep)
            elif dep.startswith("Э"):
                # иерархическая ссылка → найти OPS-id
                found = next(
                    (o.id for o in self.reg.ops.values() if o.hier == dep), None
                )
                if found:
                    out.append(found)
        return out

    def is_ready(self, op_id: str) -> bool:
        """READY = все зависимости в APPROVED/LOCKED (или зависимостей нет)."""
        op = self.reg.get(op_id)
        if op.status in SATISFYING:
            return False                      # уже исполнено — не «к исполнению»
        deps = self.deps_of(op_id)
        return all(self.reg.get(d).status in SATISFYING for d in deps)

    def topological_order(self) -> list[str]:
        """Кахан-топосортировка всех операций; ValueError при цикле."""
        if self._order is not None:
            return self._order
        # индекс иерархии для разрешения Э-ссылок
        hier_index = {o.hier: o.id for o in self.reg.ops.values()}
        adj: dict[str, list[str]] = {oid: [] for oid in self.reg.ops}
        indeg: dict[str, int] = {oid: 0 for oid in self.reg.ops}
        for op in self.reg.ops.values():
            for dep in op.depends_on:
                dep = dep.strip()
                dep_id = dep if dep.startswith("OPS-") else hier_index.get(dep)
                if dep_id and dep_id in adj:
                    adj[dep_id].append(op.id)
                    indeg[op.id] += 1
        from collections import deque

        q = deque(sorted(oid for oid, d in indeg.items() if d == 0))
        order: list[str] = []
        while q:
            oid = q.popleft()
            order.append(oid)
            for nxt in adj[oid]:
                indeg[nxt] -= 1
                if indeg[nxt] == 0:
                    q.append(nxt)
        if len(order) != len(self.reg.ops):
            cyc = sorted(oid for oid, d in indeg.items() if d > 0)
            raise ValueError(f"Цикл зависимостей: {cyc[:10]}")
        self._order = order
        return order

    def descendants_of(self, op_id: str) -> list[str]:
        """Все операции, прямо или косвенно зависящие от op_id (для каскада NEEDS_RECHECK)."""
        hier_index = {o.hier: o.id for o in self.reg.ops.values()}
        dependents: dict[str, list[str]] = {oid: [] for oid in self.reg.ops}
        for op in self.reg.ops.values():
            for dep in op.depends_on:
                dep = dep.strip()
                dep_id = dep if dep.startswith("OPS-") else hier_index.get(dep)
                if dep_id and dep_id in dependents:
                    dependents[dep_id].append(op.id)
        seen: set[str] = set()
        stack = [op_id]
        while stack:
            cur = stack.pop()
            for nxt in dependents.get(cur, []):
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        return sorted(seen)


class StateMachine:
    """Механизм 7 — State Machine: легальные переходы, журнал изменений.

    v2.0: при подключённом Ledger каждый легальный переход записывается
    в append-only журнал событий (практика Temporal durable execution) —
    состояние всегда можно восстановить replay() из событий.
    """

    def __init__(self, registry: Registry, ledger=None):
        self.reg = registry
        self.ledger = ledger
        self.journal: list[dict] = []

    def transition(self, op_id: str, dst: str, actor: str, reason: str = "") -> dict:
        op = self.reg.get(op_id)
        if dst not in STATES:
            raise IllegalTransition(f"Неизвестное состояние {dst!r}")
        if op.is_human_gate and dst in {"APPROVED", "LOCKED"}:
            raise IllegalTransition(
                f"{op_id} — человеческие ворота (семейство {op.family}): "
                "машина не подписывает за человека"
            )
        if not can_transition(op.status, dst):
            raise IllegalTransition(
                f"{op_id}: {op.status} → {dst} нелегален; "
                f"легально: {sorted(TRANSITIONS.get(op.status, set()))}"
            )
        rec = {
            "op": op_id, "from": op.status, "to": dst,
            "actor": actor, "reason": reason,
        }
        op.status = dst
        self.journal.append(rec)
        if self.ledger is not None:
            self.ledger.append("transition", rec, actor=actor, reason=reason)
        return rec
