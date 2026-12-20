# -*- coding: utf-8 -*-
"""GENESIS ENGINE v2 — flow-метрики производства.

Практика мира: DORA (lead time, change failure rate, MTTR, deployment
frequency) + канбан-flow (WIP, throughput, cycle time) + ToC (узкое место).
Маппинг на производственный цикл:

  DORA                        → GENESIS
  lead time for changes       → событийная дистанция IN_PROGRESS → APPROVED
  change failure rate         → доля NEEDS_REVISION среди проверок (rework rate)
  MTTR                        → событийная дистанция BLOCKED/NEEDS_REVISION → IN_PROGRESS
  deployment frequency        → плотность APPROVED/LOCKED в журнале
  WIP                         → операции в IN_PROGRESS/REVIEW по этапам
  throughput                  → APPROVED на логический тик журнала

Все дистанции — в ЛОГИЧЕСКИХ часах (номера событий журнала): детерминировано
и честно, без стенного времени.
"""
from __future__ import annotations

from statistics import median

from .core import Registry
from .events import Ledger

# WIP-лимиты этапа (канбан-практика; эвристика по умолчанию)
DEFAULT_WIP_LIMIT = 3


class FlowMetrics:
    def __init__(self, reg: Registry, ledger: Ledger, wip_limit: int = DEFAULT_WIP_LIMIT):
        self.reg = reg
        self.ledger = ledger
        self.wip_limit = wip_limit

    # ------------------------------------------------------------ база
    def _review_history(self, op_id: str) -> list[dict]:
        return [e for e in self.ledger.transitions_of(op_id)
                if e["payload"]["to"] in {"REVIEW", "NEEDS_REVISION", "APPROVED"}]

    def lead_times(self) -> list[int]:
        """IN_PROGRESS → APPROVED (событийная дистанция) по завершённым операциям."""
        out = []
        for oid in self.reg.ops:
            evs = self.ledger.transitions_of(oid)
            start = next((e["seq"] for e in evs if e["payload"]["to"] == "IN_PROGRESS"), None)
            end = next((e["seq"] for e in evs if e["payload"]["to"] == "APPROVED"), None)
            if start is not None and end is not None and end > start:
                out.append(end - start)
        return out

    def recovery_times(self) -> list[int]:
        """BLOCKED/NEEDS_REVISION → IN_PROGRESS (MTTR-аналог)."""
        out = []
        for oid in self.reg.ops:
            evs = self.ledger.transitions_of(oid)
            bad = [e["seq"] for e in evs if e["payload"]["to"] in {"BLOCKED", "NEEDS_REVISION"}]
            fixed = [e["seq"] for e in evs if e["payload"]["to"] == "IN_PROGRESS"]
            for b in bad:
                nxt = next((f for f in fixed if f > b), None)
                if nxt is not None:
                    out.append(nxt - b)
        return out

    # ------------------------------------------------------------ DORA-панель
    def dora(self) -> dict:
        lt = self.lead_times()
        rt = self.recovery_times()
        reviews = 0
        reworks = 0
        for oid in self.reg.ops:
            for e in self._review_history(oid):
                if e["payload"]["to"] == "REVIEW":
                    reviews += 1
                elif e["payload"]["to"] == "NEEDS_REVISION":
                    reworks += 1
        approvals = sum(1 for e in self.ledger.events
                        if e["type"] == "transition" and e["payload"]["to"] == "APPROVED")
        locks = sum(1 for e in self.ledger.events
                    if e["type"] == "transition" and e["payload"]["to"] == "LOCKED")
        n = max(self.ledger.clock, 1)
        return {
            "clock_logical": self.ledger.clock,
            "lead_time_median": median(lt) if lt else None,
            "lead_time_samples": len(lt),
            "rework_rate": round(reworks / reviews, 3) if reviews else None,
            "reviews": reviews,
            "reworks": reworks,
            "mttr_median": median(rt) if rt else None,
            "mttr_samples": len(rt),
            "approval_density": round(approvals / n, 3),
            "lock_density": round(locks / n, 3),
            "throughput_total": approvals + locks,
        }

    # ------------------------------------------------------------ WIP / ToC
    def wip_by_stage(self) -> dict[int, dict]:
        wip: dict[int, dict] = {}
        for op in self.reg.ops.values():
            if op.stage is None:
                continue
            d = wip.setdefault(op.stage, {"stage": op.stage, "title": op.stage_title,
                                          "wip": 0, "blocked": 0, "review": 0,
                                          "ready": 0, "done": 0, "total": 0})
            d["total"] += 1
            if op.status in {"IN_PROGRESS", "NEEDS_REVISION"}:
                d["wip"] += 1
            elif op.status == "REVIEW":
                d["review"] += 1
            elif op.status == "BLOCKED":
                d["blocked"] += 1
            elif op.status == "READY" or (op.status == "NOT_STARTED"):
                d["ready"] += 1
            elif op.status in {"APPROVED", "LOCKED"}:
                d["done"] += 1
        return wip

    def bottleneck(self) -> dict | None:
        """Узкое место (ToC): этап с максимумом «застрявших» (WIP+review+blocked)."""
        stuck = []
        for d in self.wip_by_stage().values():
            s = d["wip"] + d["review"] + d["blocked"]
            if s > 0:
                stuck.append((s, d["stage"], d["title"]))
        if not stuck:
            return None
        stuck.sort(reverse=True)
        s, stage, title = stuck[0]
        return {"stage": stage, "title": title, "stuck": s,
                "runner_up": stuck[1][1] if len(stuck) > 1 else None}

    def over_limit_stages(self) -> list[dict]:
        out = []
        for d in self.wip_by_stage().values():
            active = d["wip"] + d["review"]
            if active > self.wip_limit:
                out.append({"stage": d["stage"], "active": active,
                            "limit": self.wip_limit})
        return out

    # ------------------------------------------------------------ ретейк-хиты (kaizen-вход)
    def rework_hotspots(self, min_hits: int = 2) -> list[dict]:
        out = []
        for oid in self.reg.ops:
            hits = sum(1 for e in self.ledger.transitions_of(oid)
                       if e["payload"]["to"] == "NEEDS_REVISION")
            if hits >= min_hits:
                out.append({"op": oid, "rework_hits": hits})
        return sorted(out, key=lambda x: -x["rework_hits"])
