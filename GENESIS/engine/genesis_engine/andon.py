# -*- coding: utf-8 -*-
"""GENESIS ENGINE v2 — андо-доска (TPS Toyota).

Практика мира: jidoka (остановка линии при дефекте), andon (визуальная доска
статуса линии), heijunka (выравнивание нагрузки). Здесь: поэтапная доска
цветов линии, автоматический «сигнал андо» при узком месте и превышении
WIP-лимитов, выравнивающая подсказка pulls по семьям работ.

Цвета этапа:
  GREEN  — линия течёт: есть готовые/выполненные, нет застрявших
  YELLOW — предупреждение: превышен WIP-лимит или накопился REVIEW
  RED    — стоп-линия: есть BLOCKED либо NEEDS_REVISION без хода
"""
from __future__ import annotations

from collections import Counter

from .core import Registry
from .metrics import FlowMetrics, DEFAULT_WIP_LIMIT


class AndonBoard:
    def __init__(self, reg: Registry, metrics: FlowMetrics,
                 wip_limit: int = DEFAULT_WIP_LIMIT):
        self.reg = reg
        self.metrics = metrics
        self.wip_limit = wip_limit

    def stage_color(self, stage: int) -> tuple[str, str]:
        d = self.metrics.wip_by_stage().get(stage)
        if not d:
            return "GREEN", "нет активных операций"
        if d["blocked"] > 0:
            return "RED", f"blocked={d['blocked']} — стоп-линия, нужен recovery"
        # NEEDS_REVISION считается в wip; ревью без хода — предупреждение
        if d["wip"] + d["review"] > self.wip_limit:
            return "YELLOW", (f"активных {d['wip'] + d['review']} > лимита "
                              f"{self.wip_limit} — heijunka: притормозить запуск")
        if d["review"] > 0 and d["wip"] == 0:
            return "YELLOW", f"review={d['review']} ждёт проверки"
        return "GREEN", f"done={d['done']}/{d['total']}"

    def board(self, active_only: bool = True) -> list[dict]:
        rows = []
        for stage in sorted(self.metrics.wip_by_stage()):
            d = self.metrics.wip_by_stage()[stage]
            color, msg = self.stage_color(stage)
            if active_only and color == "GREEN" and d["done"] == d["total"] and d["ready"] == 0:
                continue
            rows.append({
                "stage": stage, "title": d["title"],
                "color": color, "signal": msg,
                "wip": d["wip"], "review": d["review"], "blocked": d["blocked"],
                "ready": d["ready"], "done": d["done"], "total": d["total"],
            })
        return rows

    def pulls_by_family(self, k: int = 3) -> list[dict]:
        """Heijunka-подсказка: какие семьи работ сбалансированно вытягивать."""
        c = Counter()
        for op in self.reg.ops.values():
            if op.status in {"APPROVED", "LOCKED"}:
                continue
            if op.status in {"NOT_STARTED", "READY", "NEEDS_REVISION", "NEEDS_RECHECK"}:
                c[op.family] += 1
        return [{"family": f, "pending": n} for f, n in c.most_common(k)]

    def render(self) -> str:
        rows = self.board()
        bottleneck = self.metrics.bottleneck()
        lines = [
            "╔══════════════════════════════════════════════════════════════╗",
            "║  ANDON — доска состояния производственной линии GENESIS       ║",
            "╚══════════════════════════════════════════════════════════════╝",
            f"Логические часы журнала: {self.metrics.ledger.clock}",
        ]
        if bottleneck:
            lines.append(f"УЗКОЕ МЕСТО (ToC): этап {bottleneck['stage']} "
                         f"«{bottleneck['title'][:40]}» — застрявших {bottleneck['stuck']}")
        over = self.metrics.over_limit_stages()
        if over:
            lines.append(f"WIP-ЛИМИТ ПРЕВЫШЕН: {', '.join('этап ' + str(o['stage']) for o in over)}")
        lines.append("-" * 64)
        for r in rows:
            mark = {"GREEN": "●", "YELLOW": "◐", "RED": "▲"}[r["color"]]
            lines.append(
                f"{mark} {r['color']:<6} Э{r['stage']:>02} {r['title'][:36]:<36} "
                f"WIP {r['wip']} · REV {r['review']} · BLK {r['blocked']} · "
                f"RDY {r['ready']} · OK {r['done']}/{r['total']}"
            )
        lines.append("-" * 64)
        pulls = self.pulls_by_family()
        if pulls:
            lines.append("HEIJUNKA (выравнивание пуллов): "
                         + ", ".join(f"{p['family']} ({p['pending']})" for p in pulls))
        return "\n".join(lines)
