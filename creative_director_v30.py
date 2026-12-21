#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS 3.0 — Creative Director Q-function.

Multi-factor evaluation of creative hypotheses:
  Q = f(N, E, O, C, V, A, F)

Hard constraints from Pixar storytelling rules + Disney 12 principles.
Pareto shortlist. Fail-closed when required axes are missing or
constraints are violated.

This is a ranking / gating machine over structured hypotheses,
not a text generator and not a final artistic judge (L4 stays independent).
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Any, Optional


class Axis(str, Enum):
    N = "narrative_coherence"      # N
    E = "emotional_impact"         # E
    O = "originality"              # O
    C = "character_development"    # C
    V = "visual_expression"        # V
    A = "audiovisual_integration"  # A
    F = "faithfulness_to_intent"   # F


# Hard storytelling constraints (must not be violated)
PIXAR_CONSTRAINTS = (
    "has_character_desire",
    "has_conflict",
    "has_change_or_stakes",
    "cause_and_effect_chain",
    "ending_resolves_setup",
)

# Disney 12-principles oriented production constraints (for motion/visual hypotheses)
ANIMATION_CONSTRAINTS = (
    "readable_staging",
    "intentional_timing",
    "anticipation_or_motivation",
    "appeal_or_clarity",
)


@dataclass
class Hypothesis:
    hypothesis_id: str
    scores: dict[str, float]          # axis.value -> 0.0..1.0
    constraints_ok: dict[str, bool]   # constraint name -> satisfied
    metadata: dict[str, Any] = field(default_factory=dict)

    def fingerprint(self) -> str:
        payload = {
            "id": self.hypothesis_id,
            "scores": self.scores,
            "constraints": self.constraints_ok,
            "metadata": self.metadata,
        }
        raw = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()


@dataclass
class Weights:
    """Relative weights; must sum ~1.0 but we normalize."""
    values: dict[str, float] = field(default_factory=lambda: {
        Axis.N.value: 0.20,
        Axis.E.value: 0.15,
        Axis.O.value: 0.10,
        Axis.C.value: 0.15,
        Axis.V.value: 0.15,
        Axis.A.value: 0.10,
        Axis.F.value: 0.15,
    })

    def normalized(self) -> dict[str, float]:
        total = sum(self.values.values()) or 1.0
        return {k: v / total for k, v in self.values.items()}


@dataclass
class EvaluationResult:
    hypothesis_id: str
    q_score: float
    axis_scores: dict[str, float]
    constraints_ok: bool
    failed_constraints: list[str]
    dominated: bool
    selected: bool
    reasons: list[str] = field(default_factory=list)


@dataclass
class DirectorReport:
    schema: str
    intent_ref: str
    evaluated: list[EvaluationResult]
    shortlist: list[str]
    selected: Optional[str]
    blocked: bool
    block_reasons: list[str]
    report_hash: str


class CreativeDirector:
    """Rank and gate creative hypotheses under hard narrative/animation constraints."""

    def __init(
        self,
        *,
        weights: Weights | None = None,
        required_constraints: tuple[str, ...] = PIXAR_CONSTRAINTS,
        min_q: float = 0.0,
        require_distinct: int = 2,
    ) -> None:
        self.weights = weights or Weights()
        self.required_constraints = required_constraints
        self.min_q = min_q
        self.require_distinct = require_distinct

    def __init__(self, **kwargs: Any) -> None:
        # explicit __init__ for callers
        self.weights = kwargs.get("weights") or Weights()
        self.required_constraints = kwargs.get("required_constraints", PIXAR_CONSTRAINTS)
        self.min_q = float(kwargs.get("min_q", 0.0))
        self.require_distinct = int(kwargs.get("require_distinct", 2))

    def evaluate(
        self,
        intent_ref: str,
        hypotheses: list[Hypothesis],
        *,
        originality_cap_vs_clarity: bool = True,
    ) -> DirectorReport:
        if not hypotheses:
            return self._blocked(intent_ref, [], ["no hypotheses"])

        # validate structure
        for h in hypotheses:
            for ax in Axis:
                if ax.value not in h.scores:
                    return self._blocked(
                        intent_ref, [],
                        [f"hypothesis {h.hypothesis_id} missing axis {ax.value}"],
                    )
                s = h.scores[ax.value]
                if not (0.0 <= s <= 1.0):
                    return self._blocked(
                        intent_ref, [],
                        [f"hypothesis {h.hypothesis_id} axis {ax.value} out of range"],
                    )

        w = self.weights.normalized()
        results: list[EvaluationResult] = []

        for h in hypotheses:
            failed = [
                c for c in self.required_constraints
                if not h.constraints_ok.get(c, False)
            ]
            constraints_ok = len(failed) == 0

            # optional soft rule: originality must not outrun narrative clarity
            reasons: list[str] = []
            scores = dict(h.scores)
            if originality_cap_vs_clarity and scores[Axis.O.value] > scores[Axis.N.value] + 0.25:
                # penalize, do not hard-fail
                scores[Axis.O.value] = min(scores[Axis.O.value], scores[Axis.N.value] + 0.25)
                reasons.append("originality capped relative to narrative coherence")

            q = sum(scores[ax] * w.get(ax, 0.0) for ax in scores)
            if not constraints_ok:
                q = 0.0
                reasons.append(f"failed constraints: {failed}")

            results.append(EvaluationResult(
                hypothesis_id=h.hypothesis_id,
                q_score=round(q, 6),
                axis_scores=scores,
                constraints_ok=constraints_ok,
                failed_constraints=failed,
                dominated=False,
                selected=False,
                reasons=reasons,
            ))

        # Pareto: mark dominated (worse or equal on all axes, strictly worse on one)
        eligible = [r for r in results if r.constraints_ok and r.q_score >= self.min_q]
        for i, a in enumerate(eligible):
            for b in eligible:
                if a.hypothesis_id == b.hypothesis_id:
                    continue
                if self._dominates(b.axis_scores, a.axis_scores):
                    a.dominated = True
                    a.reasons.append(f"dominated by {b.hypothesis_id}")
                    break

        shortlist = [
            r.hypothesis_id for r in eligible
            if not r.dominated
        ]
        shortlist_sorted = sorted(
            shortlist,
            key=lambda hid: next(r.q_score for r in results if r.hypothesis_id == hid),
            reverse=True,
        )

        if len(shortlist_sorted) < self.require_distinct:
            return self._blocked(
                intent_ref, results,
                [
                    f"need >= {self.require_distinct} distinct non-dominated hypotheses, "
                    f"got {len(shortlist_sorted)}"
                ],
            )

        selected = shortlist_sorted[0]
        for r in results:
            if r.hypothesis_id == selected:
                r.selected = True
                r.reasons.append("selected by Q + Pareto")

        report = DirectorReport(
            schema="GENESIS-DIRECTOR-3.0",
            intent_ref=intent_ref,
            evaluated=results,
            shortlist=shortlist_sorted,
            selected=selected,
            blocked=False,
            block_reasons=[],
            report_hash="",
        )
        report.report_hash = self._hash_report(report)
        return report

    @staticmethod
    def _dominates(a: dict[str, float], b: dict[str, float]) -> bool:
        """True if a dominates b (all >= and at least one >)."""
        keys = set(a) | set(b)
        ge = all(a.get(k, 0.0) >= b.get(k, 0.0) for k in keys)
        gt = any(a.get(k, 0.0) > b.get(k, 0.0) for k in keys)
        return ge and gt

    def _blocked(
        self,
        intent_ref: str,
        results: list[EvaluationResult],
        reasons: list[str],
    ) -> DirectorReport:
        report = DirectorReport(
            schema="GENESIS-DIRECTOR-3.0",
            intent_ref=intent_ref,
            evaluated=results,
            shortlist=[],
            selected=None,
            blocked=True,
            block_reasons=reasons,
            report_hash="",
        )
        report.report_hash = self._hash_report(report)
        return report

    @staticmethod
    def _hash_report(report: DirectorReport) -> str:
        payload = {
            "intent_ref": report.intent_ref,
            "selected": report.selected,
            "shortlist": report.shortlist,
            "blocked": report.blocked,
            "block_reasons": report.block_reasons,
            "evaluated": [
                {
                    "id": r.hypothesis_id,
                    "q": r.q_score,
                    "ok": r.constraints_ok,
                    "dominated": r.dominated,
                    "selected": r.selected,
                }
                for r in report.evaluated
            ],
        }
        raw = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def hypothesis_from_axes(
    hypothesis_id: str,
    n: float, e: float, o: float, c: float, v: float, a: float, f: float,
    constraints: dict[str, bool] | None = None,
    metadata: dict[str, Any] | None = None,
) -> Hypothesis:
    """Convenience builder with all Pixar constraints default True."""
    ok = {name: True for name in PIXAR_CONSTRAINTS}
    if constraints:
        ok.update(constraints)
    return Hypothesis(
        hypothesis_id=hypothesis_id,
        scores={
            Axis.N.value: n,
            Axis.E.value: e,
            Axis.O.value: o,
            Axis.C.value: c,
            Axis.V.value: v,
            Axis.A.value: a,
            Axis.F.value: f,
        },
        constraints_ok=ok,
        metadata=metadata or {},
    )
