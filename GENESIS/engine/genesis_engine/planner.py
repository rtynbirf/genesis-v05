# -*- coding: utf-8 -*-
"""GENESIS ENGINE — планировщик.

Механизм 3 (Planner): профили проекта, план по 71 этапам, критический путь,
очередь к исполнению (только READY-операции, человек-ворота помечены отдельно).

Механизм 5 (Agent Manager): маршрутизация брифов владельцам WP01–WP17, INT, QA.
"""
from __future__ import annotations

from dataclasses import dataclass

from .core import Registry, DependencyEngine, Operation

# ------------------------------------------------------------------ профили
PROFILES: dict[str, dict] = {
    "FULL": dict(
        title="Полный цикл (2D/3D/stop-motion/hybrid — все 71 этапов)",
        excluded_stages=[],
        note="Все этапы и операции активны.",
    ),
    "AI-2D-SERIES": dict(
        title="AI-сериал 2D (генеративный слой, модель «А ПОЧЕМУ?»)",
        excluded_stages=[19, 20, 21, 23, 65, 66],
        note="Отключены: 19-21 (3D-моделирование/ретопология), 23 (риггинг 3D), 65 (трад. 2D), "
             "66 (stop-motion). Включён AI-слой: фиксированные seed, LoRA-консистентность, "
             "реестр промптов, AI-QC, маркировка ИИ-контента при публикации.",
        ai_overlay=True,
    ),
    "AI-3D-FILM": dict(
        title="AI-3D фильм (3D-конвейер + генеративный слой)",
        excluded_stages=[65, 66],
        note="Отключены только традиционные технологии (65, 66).",
        ai_overlay=True,
    ),
    "LITE": dict(
        title="LITE — короткое видео / минимальный цикл",
        excluded_stages=[15, 33, 58, 65, 66, 67, 68],
        note="Отключены: previz (15), спец. виды анимации (33), локализация (58), спец. технологии (65-68).",
        ai_overlay=False,
    ),
}

# маршрутизация: семья операций → рабочий пакет-владелец (issues #161–#177)
FAMILY_TO_WP = {
    "SPEC": "WP15", "RESEARCH": "WP01", "CONCEPT": "WP01", "STORY": "WP01",
    "SCRIPT": "WP01", "BREAKDOWN": "WP15", "DESIGN": "WP02", "APPROVE": "HUMAN",
    "MODEL": "WP04", "RIG": "WP04", "TEXTURE": "WP04", "LAYOUT": "WP05",
    "ANIMATE": "WP05", "LIGHT": "WP05", "RENDER": "WP06", "COMPOSITE": "WP06",
    "EDIT": "WP07", "MUSIC": "WP03", "SOUND": "WP03", "VOICE": "WP03",
    "QC": "WP08", "DELIVER": "WP09", "TRAD2D": "WP10", "STOPMO": "WP11",
    "HYBRID": "WP12", "VFX": "WP13", "INFRA": "WP14", "MANAGE": "WP15",
    "LEGAL": "WP16", "CROSS": "WP17",
}
WP_ISSUES = {
    "WP01": "#161", "WP02": "#162", "WP03": "#163", "WP04": "#164",
    "WP05": "#165", "WP06": "#166", "WP07": "#167", "WP08": "#168",
    "WP09": "#169", "WP10": "#170", "WP11": "#171", "WP12": "#172",
    "WP13": "#173", "WP14": "#174", "WP15": "#175", "WP16": "#176",
    "WP17": "#177", "INT": "#178", "QA": "#179", "HUMAN": "человек-специалист",
}


@dataclass
class PlanRow:
    stage: int
    title: str
    ops: int
    families: list
    gate: str
    active: bool


class Planner:
    def __init__(self, registry: Registry, deps: DependencyEngine, profile: str = "AI-2D-SERIES"):
        self.reg = registry
        self.deps = deps
        if profile not in PROFILES:
            raise SystemExit(f"Профиль {profile} не найден. Доступны: {', '.join(PROFILES)}")
        self.profile = profile
        self.p = PROFILES[profile]
        self.excluded = set(self.p["excluded_stages"])

    def plan_rows(self) -> list[PlanRow]:
        rows = []
        for st in self.reg.stages:
            ops = self.reg.stage_ops(st)
            if not ops:
                continue
            gate = next(
                (g for g, v in self.reg.catalog_gates.items() if v["stages"][0] <= st <= v["stages"][1]),
                None,
            )
            rows.append(PlanRow(
                stage=st, title=ops[0].stage_title, ops=len(ops),
                families=sorted({o.family for o in ops}),
                gate=gate or "-", active=st not in self.excluded,
            ))
        return rows

    def queue(self, limit: int = 12) -> dict:
        """Очередь к исполнению: READY-операции по порядку этапов.

        Возвращает машину-исполняемые брифы и отдельно человеческие ворота —
        машина никогда не берёт семейство APPROVE на себя.
        """
        ready, human, blocked = [], [], []
        for oid in self.deps.topological_order():
            op = self.reg.get(oid)
            if op.stage is not None and op.stage in self.excluded:
                continue
            if op.status in {"APPROVED", "LOCKED"}:
                continue
            if op.status == "BLOCKED":
                blocked.append(op)
                continue
            if op.status in {"NOT_STARTED", "READY", "NEEDS_REVISION", "NEEDS_RECHECK"}:
                if self.deps.is_ready(oid):
                    (human if op.is_human_gate else ready).append(op)
        return {
            "profile": self.profile,
            "executable": [self.brief_ref(o) for o in ready[:limit]],
            "executable_total": len(ready),
            "human_gates": [self.brief_ref(o) for o in human[:limit]],
            "human_total": len(human),
            "blocked_total": len(blocked),
        }

    @staticmethod
    def brief_ref(op: Operation) -> dict:
        wp = FAMILY_TO_WP.get(op.family, "INT")
        return {
            "id": op.id, "no": op.global_no, "hier": op.hier,
            "stage": op.stage, "family": op.family, "owner": wp,
            "issue": WP_ISSUES.get(wp, "#178"),
            "human_gate": op.is_human_gate,
            "text": op.op_text,
        }
