# -*- coding: utf-8 -*-
"""GENESIS ENGINE v2 — реестр событий (event sourcing / durable execution).

Практика мира (Temporal.io): краш-прочное исполнение строится на append-only
журнале событий; состояние — детерминированная свёртка журнала, а не хранимый
слепок. Здесь: out/ledger.jsonl — единственный источник истины об изменениях;
replay() восстанавливает статусы операций из событий.

Правила:
  - события записываются ТОЛЬКО при реальных действиях и наблюдениях мира
    (переход статуса, импорт базлайна, дельта ворот конвейера, сработка
    пока-ёкэ, план восстановления, кайдзен-предложение);
  - выводимые вычисления (очередь, поверка доказательств) событиями НЕ
    являются — они пересчитываются каждый тик (replay = события только);
  - журнал детерминирован: логические часы = длина журнала, стенное время
    в поле ts хранится для аудита, но в детерминированные вычисления не входит.
"""
from __future__ import annotations

import json
import pathlib
from datetime import datetime, timezone

from .core import Registry, REPO_ROOT

LEDGER_PATH = REPO_ROOT / "GENESIS" / "engine" / "out" / "ledger.jsonl"

EVENT_TYPES = {
    "baseline_import",     # импорт наблюдаемого мира при усыновлении движком
    "transition",          # переход операции по машине состояний
    "gate_observation",    # дельта статуса ворот живого конвейера
    "pokayoke_reject",     # пока-ёкэ: артефакт не допущен до проверки
    "recovery",            # исполнен план восстановления
    "kaizen_proposal",     # предложение улучшения процесса
    # --- v3.0.0: контракты замысла, планирование, исполнение, обучение (M3–M7) ---
    "intent_validated",    # замысел прошёл/не прошёл контракт §4.1
    "plan_built",          # минимально-достаточный план §4.4 построен
    "artifact_registered", # версия артефакта в реестре §4.7
    "artifact_reused",     # переиспользование принятого артефакта (DoD-3)
    "wave_executed",       # исполнена волна параллельного фронтира §4.5
    "op_executed",         # исполнение операции (idempotency key run_id+op+attempt)
    "budget_exhausted",    # бюджет исчерпан (честная остановка, не маскировка)
    "cancelled",           # явная отмена операции
    "proposal_proven",     # M7: предложение доказано на регрессионных случаях
    "proposal_adopted",    # M7: предложение принято после регрессии
    "proposal_rejected",   # M7: предложение отвергнуто регрессией
    "dod_check",           # пункт Definition of Done §7 исполнен с вердиктом
}


class Ledger:
    """Append-only журнал событий с детерминированным replay."""

    def __init__(self, path: pathlib.Path = LEDGER_PATH):
        self.path = pathlib.Path(path)
        self.events: list[dict] = []
        if self.path.is_file():
            for line in self.path.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if line:
                    self.events.append(json.loads(line))

    # ------------------------------------------------------------ запись
    def append(self, ev_type: str, payload: dict, actor: str = "engine",
               reason: str = "") -> dict:
        if ev_type not in EVENT_TYPES:
            raise ValueError(f"Неизвестный тип события {ev_type!r}")
        ev = {
            "seq": len(self.events),
            "type": ev_type,
            "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "actor": actor,
            "reason": reason,
            "payload": payload,
        }
        self.events.append(ev)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(ev, ensure_ascii=False, sort_keys=True) + "\n")
        return ev

    # ------------------------------------------------------------ чтение
    @property
    def clock(self) -> int:
        """Логические часы производства = число событий."""
        return len(self.events)

    def of_type(self, ev_type: str) -> list[dict]:
        return [e for e in self.events if e["type"] == ev_type]

    def transitions_of(self, op_id: str) -> list[dict]:
        return [
            e for e in self.events
            if e["type"] == "transition" and e["payload"].get("op") == op_id
        ]

    def replay(self, reg: Registry) -> int:
        """Свёртка журнала в статусы реестра. Возвращает число применённых событий.

        Базлайны (baseline_import) применяются первыми по seq; затем переходы.
        Статусы из roadmap-реестра перекрываются только если по операции есть
        события в журнале (журнал — более свежая истина, чем реестр-дорожка).
        """
        applied = 0
        for ev in sorted(self.events, key=lambda e: e["seq"]):
            p = ev["payload"]
            if ev["type"] == "baseline_import":
                for oid, status in p.get("op_statuses", {}).items():
                    if oid in reg.ops:
                        reg.get(oid).status = status
                applied += 1
            elif ev["type"] == "transition":
                op = reg.get(p["op"])
                if op.status != p["to"]:
                    op.status = p["to"]
                applied += 1
        return applied

    def diff_against_world(self, reg: Registry) -> list[dict]:
        """Дельты «журнал vs реестр» — события, которых журнал ещё не знает."""
        deltas = []
        for oid, op in reg.ops.items():
            last = None
            for ev in self.transitions_of(oid):
                last = ev["payload"]["to"]
            if last is None:
                for ev in self.of_type("baseline_import"):
                    last = ev["payload"].get("op_statuses", {}).get(oid)
            if last is not None and last != op.status:
                deltas.append({"op": oid, "ledger": last, "registry": op.status})
        return deltas
