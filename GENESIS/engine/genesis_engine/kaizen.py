# -*- coding: utf-8 -*-
"""GENESIS ENGINE v2 — кайдзен (непрерывное улучшение, Learning Loop).

Практика мира: kaizen (TPS) — система сама предлагает улучшения процесса
на основе фактов: ретейк-хиты операций, перегруженные этапы, грязные
зависимости (готовые операции с долгими каскадами), ворота с нарушениями.
Каждое предложение — структурировано, адресно, с evidence.
"""
from __future__ import annotations

from .core import Registry, DependencyEngine
from .events import Ledger
from .metrics import FlowMetrics

# семья → адресат предложения (кто улучшает процесс)
FAMILY_OWNER_HINT = {
    "APPROVE": "человек-специалист (человеческие ворота)",
    "SPEC": "WP15 (#175)", "RESEARCH": "WP01 (#161)", "CONCEPT": "WP01 (#161)",
    "STORY": "WP01 (#161)", "SCRIPT": "WP01 (#161)", "DESIGN": "WP02 (#162)",
    "MUSIC": "WP03 (#163)", "SOUND": "WP03 (#163)", "VOICE": "WP03 (#163)",
    "MODEL": "WP04 (#164)", "ANIMATE": "WP05 (#165)", "QC": "WP08 (#168)",
}


class Kaizen:
    def __init__(self, reg: Registry, deps: DependencyEngine,
                 ledger: Ledger, metrics: FlowMetrics):
        self.reg = reg
        self.deps = deps
        self.ledger = ledger
        self.metrics = metrics

    def proposals(self) -> list[dict]:
        out: list[dict] = []
        # 1. Ретейк-хиты: операция возвращалась на доработку ≥2 раз
        for h in self.metrics.rework_hotspots(min_hits=2):
            op = self.reg.get(h["op"])
            out.append({
                "kind": "rework_hotspot",
                "target": h["op"],
                "evidence": f"NEEDS_REVISION ×{h['rework_hits']} в журнале",
                "proposal": f"разобрать причину возвратов «{op.op_text[:60]}…»: "
                            "уточнить критерий выхода или добавить пока-ёкэ-валидатор",
                "owner": FAMILY_OWNER_HINT.get(op.family, "INT (#178)"),
            })
        # 2. Узкое место этапа: предложение выравнивания
        b = self.metrics.bottleneck()
        if b and b["stuck"] >= 3:
            out.append({
                "kind": "bottleneck",
                "target": f"stage {b['stage']}",
                "evidence": f"застрявших {b['stuck']} (WIP+REVIEW+BLOCKED)",
                "proposal": f"этап «{b['title'][:60]}» — разбить партию работ, "
                            "подключить второй исполнительный агент или поднять приоритет проверки",
                "owner": "WP15 (#175) + INT (#178)",
            })
        # 3. Блокировки с политикой отката «нет в базе»
        for op in self.reg.ops.values():
            if op.status == "BLOCKED" and not op.fallback:
                out.append({
                    "kind": "missing_fallback",
                    "target": op.id,
                    "evidence": "BLOCKED без политики отката в базе алгоритмов",
                    "proposal": "дописать fallback в контракт операции (поле отказ/восстановление)",
                    "owner": "INT (#178)",
                })
        # 4. Пока-ёкэ-отказы из журнала
        for ev in self.ledger.of_type("pokayoke_reject"):
            out.append({
                "kind": "pokayoke_reject",
                "target": ev["payload"].get("artifact", "?"),
                "evidence": f"артефакт не допущен до ворот: {ev['payload'].get('violations')}",
                "proposal": "исправить артефакт до подачи; если маркер лишний — "
                            "изменить валидатор записью в DECISIONS_LOG",
                "owner": ev["payload"].get("actor", "INT (#178)"),
            })
        # 5. Кайдзен-предложения из журнала не дублируем
        proposed = {e["payload"].get("target") for e in self.ledger.of_type("kaizen_proposal")}
        out = [p for p in out if p["target"] not in proposed]
        return out
