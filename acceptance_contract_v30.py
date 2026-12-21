#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS 3.0 — Acceptance Contract + Independent Film Evaluator contracts.

Four levels of acceptance. Creator cannot self-approve Level 4.
Event-based narrative QA contracts are first-class data.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Any, Optional


class AcceptanceLevel(str, Enum):
    L1_DETERMINISTIC = "L1_deterministic"
    L2_PERCEPTUAL = "L2_perceptual"
    L3_NARRATIVE = "L3_narrative"
    L4_ARTISTIC = "L4_artistic"


class Verdict(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    BLOCKED = "BLOCKED"
    PENDING = "PENDING"


@dataclass
class EventObservationContract:
    """Machine-checkable story event."""
    event_id: str
    story_requirement: str
    participants: list[str]
    object_id: Optional[str] = None
    action: Optional[str] = None
    expected_observation: dict[str, Any] = field(default_factory=dict)
    shot_refs: list[str] = field(default_factory=list)
    time_range: Optional[list[float]] = None  # [start_s, end_s]
    verification_method: str = "multimodal"  # multimodal | deterministic | human
    status: str = "pending"  # pending | verified | failed

    def fingerprint(self) -> str:
        raw = json.dumps(asdict(self), sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()


@dataclass
class AcceptanceContract:
    contract_id: str
    artifact_type: str
    intent_ref: str
    levels_required: list[AcceptanceLevel]
    deterministic_checks: list[str] = field(default_factory=list)
    narrative_events: list[EventObservationContract] = field(default_factory=list)
    artistic_criteria: list[str] = field(default_factory=list)
    allow_self_approval: bool = False  # must stay False for L4

    def validate(self) -> None:
        if AcceptanceLevel.L4_ARTISTIC in self.levels_required and self.allow_self_approval:
            raise ValueError("L4 artistic acceptance forbids self-approval")
        if not self.levels_required:
            raise ValueError("at least one acceptance level required")

    def fingerprint(self) -> str:
        payload = {
            "contract_id": self.contract_id,
            "artifact_type": self.artifact_type,
            "intent_ref": self.intent_ref,
            "levels": [l.value for l in self.levels_required],
            "deterministic_checks": self.deterministic_checks,
            "narrative_events": [e.fingerprint() for e in self.narrative_events],
            "artistic_criteria": self.artistic_criteria,
            "allow_self_approval": self.allow_self_approval,
        }
        raw = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()


@dataclass
class LevelResult:
    level: AcceptanceLevel
    verdict: Verdict
    evidence: list[dict[str, Any]] = field(default_factory=list)
    reasons: list[str] = field(default_factory=list)


@dataclass
class AcceptanceReport:
    contract_id: str
    contract_fingerprint: str
    artifact_digest: str
    levels: list[LevelResult]
    overall: Verdict
    evaluator_id: str
    independent: bool  # True only if evaluator != producer

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": "GENESIS-ACCEPTANCE-3.0",
            "contract_id": self.contract_id,
            "contract_fingerprint": self.contract_fingerprint,
            "artifact_digest": self.artifact_digest,
            "overall": self.overall.value,
            "independent": self.independent,
            "evaluator_id": self.evaluator_id,
            "levels": [
                {
                    "level": lr.level.value,
                    "verdict": lr.verdict.value,
                    "evidence": lr.evidence,
                    "reasons": lr.reasons,
                }
                for lr in self.levels
            ],
        }


class IndependentEvaluator:
    """Minimal deterministic + narrative gate. Perceptual/Artistic are stubs for real workers."""

    def __init__(self, evaluator_id: str) -> None:
        self.evaluator_id = evaluator_id

    def evaluate(
        self,
        contract: AcceptanceContract,
        *,
        artifact_digest: str,
        producer_id: str,
        deterministic_results: dict[str, bool] | None = None,
        narrative_results: dict[str, bool] | None = None,
        perceptual_ok: bool | None = None,
        artistic_ok: bool | None = None,
    ) -> AcceptanceReport:
        contract.validate()
        independent = self.evaluator_id != producer_id
        levels: list[LevelResult] = []
        det = deterministic_results or {}
        nar = narrative_results or {}

        for level in contract.levels_required:
            if level == AcceptanceLevel.L1_DETERMINISTIC:
                fails = [c for c in contract.deterministic_checks if not det.get(c, False)]
                if fails:
                    levels.append(LevelResult(level, Verdict.FAIL, reasons=[f"failed: {fails}"]))
                else:
                    levels.append(LevelResult(level, Verdict.PASS, evidence=[{"checks": contract.deterministic_checks}]))

            elif level == AcceptanceLevel.L2_PERCEPTUAL:
                if perceptual_ok is None:
                    levels.append(LevelResult(level, Verdict.PENDING, reasons=["no perceptual evidence"]))
                elif perceptual_ok:
                    levels.append(LevelResult(level, Verdict.PASS))
                else:
                    levels.append(LevelResult(level, Verdict.FAIL, reasons=["perceptual failure"]))

            elif level == AcceptanceLevel.L3_NARRATIVE:
                fails = []
                for ev in contract.narrative_events:
                    ok = nar.get(ev.event_id, False)
                    if not ok:
                        fails.append(ev.event_id)
                if fails:
                    levels.append(LevelResult(level, Verdict.FAIL, reasons=[f"unverified events: {fails}"]))
                else:
                    levels.append(LevelResult(
                        level, Verdict.PASS,
                        evidence=[{"events": [e.event_id for e in contract.narrative_events]}],
                    ))

            elif level == AcceptanceLevel.L4_ARTISTIC:
                if not independent:
                    levels.append(LevelResult(
                        level, Verdict.BLOCKED,
                        reasons=["L4 requires independent evaluator"],
                    ))
                elif artistic_ok is None:
                    levels.append(LevelResult(level, Verdict.PENDING, reasons=["no artistic evidence"]))
                elif artistic_ok:
                    levels.append(LevelResult(level, Verdict.PASS))
                else:
                    levels.append(LevelResult(level, Verdict.FAIL, reasons=["artistic rejection"]))

        overall = Verdict.PASS
        for lr in levels:
            if lr.verdict == Verdict.FAIL:
                overall = Verdict.FAIL
                break
            if lr.verdict in (Verdict.BLOCKED, Verdict.PENDING) and overall == Verdict.PASS:
                overall = lr.verdict

        return AcceptanceReport(
            contract_id=contract.contract_id,
            contract_fingerprint=contract.fingerprint(),
            artifact_digest=artifact_digest,
            levels=levels,
            overall=overall,
            evaluator_id=self.evaluator_id,
            independent=independent,
        )
