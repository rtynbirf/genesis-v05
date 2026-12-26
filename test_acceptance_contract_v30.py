#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for Acceptance Contract v3.0."""
from __future__ import annotations

import pytest

from acceptance_contract_v30 import (
    AcceptanceContract,
    AcceptanceLevel,
    EventObservationContract,
    IndependentEvaluator,
    Verdict,
)


def _basic_contract() -> AcceptanceContract:
    return AcceptanceContract(
        contract_id="AC_001",
        artifact_type="final_film",
        intent_ref="INTENT_001",
        levels_required=[
            AcceptanceLevel.L1_DETERMINISTIC,
            AcceptanceLevel.L3_NARRATIVE,
            AcceptanceLevel.L4_ARTISTIC,
        ],
        deterministic_checks=["file_decodes", "sha256_matches", "duration_ok"],
        narrative_events=[
            EventObservationContract(
                event_id="EVT_014",
                story_requirement="character_hands_over_key",
                participants=["CHAR_A", "CHAR_B"],
                object_id="KEY_01",
                action="transfer",
            )
        ],
        artistic_criteria=["emotional_clarity", "rhythm"],
        allow_self_approval=False,
    )


def test_l4_forbids_self_approval():
    c = _basic_contract()
    c.allow_self_approval = True
    with pytest.raises(ValueError, match="forbids self-approval"):
        c.validate()


def test_independent_evaluator_blocks_self_l4():
    c = _basic_contract()
    ev = IndependentEvaluator(evaluator_id="producer_same")
    report = ev.evaluate(
        c,
        artifact_digest="abc",
        producer_id="producer_same",
        deterministic_results={"file_decodes": True, "sha256_matches": True, "duration_ok": True},
        narrative_results={"EVT_014": True},
        artistic_ok=True,
    )
    assert report.overall == Verdict.BLOCKED
    l4 = next(lr for lr in report.levels if lr.level == AcceptanceLevel.L4_ARTISTIC)
    assert l4.verdict == Verdict.BLOCKED


def test_full_pass_independent():
    c = _basic_contract()
    ev = IndependentEvaluator(evaluator_id="qa_independent")
    report = ev.evaluate(
        c,
        artifact_digest="deadbeef",
        producer_id="worker_anim",
        deterministic_results={"file_decodes": True, "sha256_matches": True, "duration_ok": True},
        narrative_results={"EVT_014": True},
        artistic_ok=True,
    )
    assert report.overall == Verdict.PASS
    assert report.independent is True


def test_narrative_failure():
    c = _basic_contract()
    ev = IndependentEvaluator(evaluator_id="qa_independent")
    report = ev.evaluate(
        c,
        artifact_digest="deadbeef",
        producer_id="worker_anim",
        deterministic_results={"file_decodes": True, "sha256_matches": True, "duration_ok": True},
        narrative_results={"EVT_014": False},
        artistic_ok=True,
    )
    assert report.overall == Verdict.FAIL


def test_contract_fingerprint_stable():
    c1 = _basic_contract()
    c2 = _basic_contract()
    assert c1.fingerprint() == c2.fingerprint()
