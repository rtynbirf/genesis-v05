#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for GENESIS 3.0 bridge."""
from __future__ import annotations

from acceptance_contract_v30 import AcceptanceContract, AcceptanceLevel
from creative_director_v30 import CreativeDirector, hypothesis_from_axes
from editorial_state_v30 import Clip, EditorialState, TimeRange, TrackKind
from genesis_bridge_v30 import (
    director_to_intent_payload,
    impact_after_entity_change,
    run_director_then_intent,
    shot_worker_context,
)
from living_film_model_v30 import EntityKind, LivingFilmModel, make_create, make_update
from planner_v06 import IntentSpec


def _setup():
    m = LivingFilmModel()
    m.apply(make_create("e0", 0, EntityKind.CHARACTER, "CHAR_A", {"has_key": True}))
    m.register_shot_dependencies("SHOT_01", ["character:CHAR_A"])
    m.register_shot_dependencies("SHOT_02", ["character:CHAR_A"])

    ed = EditorialState(fps=24)
    ed.add_track("V1", TrackKind.VIDEO)
    ed.append_clip("V1", Clip(
        clip_id="c1", shot_ref="SHOT_01", media_ref="media_01",
        source_range=TimeRange(0, 48), timeline_range=TimeRange(0, 48),
    ))
    ed.append_clip("V1", Clip(
        clip_id="c2", shot_ref="SHOT_02", media_ref="media_02",
        source_range=TimeRange(0, 24), timeline_range=TimeRange(48, 24),
    ))
    return m, ed


def test_shot_worker_context_has_entities_and_clips():
    m, ed = _setup()
    ctx = shot_worker_context(m, ed, shot_id="SHOT_01")
    assert ctx["schema"] == "GENESIS-SHOT-CONTEXT-3.0"
    assert "character:CHAR_A" in ctx["living_film"]["entities"]
    assert len(ctx["clips"]) == 1
    assert ctx["clips"][0]["clip_id"] == "c1"
    assert ctx["context_sha256"]


def test_impact_links_shots_to_media():
    m, ed = _setup()
    m.apply(make_update(
        "e1", 1, EntityKind.CHARACTER, "CHAR_A",
        {"has_key": False}, expected_revision=0, parents=["e0"],
    ))
    impact = impact_after_entity_change(m, ed, ["character:CHAR_A"])
    assert "SHOT_01" in impact["invalidated_shots"]
    assert "SHOT_02" in impact["invalidated_shots"]
    assert "media_01" in impact["invalidated_media"]
    assert "c1" in impact["invalidated_clips"]


def test_director_to_intent_roundtrip():
    d = CreativeDirector(require_distinct=2)
    hs = [
        hypothesis_from_axes("h1", 0.9, 0.8, 0.5, 0.8, 0.7, 0.6, 0.9),
        hypothesis_from_axes("h2", 0.6, 0.6, 0.7, 0.6, 0.6, 0.5, 0.6),
    ]
    report = d.evaluate("INTENT_REF", hs)
    ac = AcceptanceContract(
        contract_id="AC1",
        artifact_type="film",
        intent_ref="INTENT_REF",
        levels_required=[AcceptanceLevel.L1_DETERMINISTIC, AcceptanceLevel.L3_NARRATIVE],
        deterministic_checks=["sha256_matches"],
    )
    payload = director_to_intent_payload(
        report,
        required_outputs=["final_film"],
        acceptance=ac,
    )
    assert payload["status"] == "READY"
    intent = payload["intent"]
    # must be parseable by existing IntentSpec
    spec = IntentSpec.from_mapping(intent)
    assert spec.intent_id.startswith("intent_from_")
    assert "final_film" in spec.required_outputs
    assert spec.preferences["selected_hypothesis"] == report.selected


def test_run_director_then_intent_blocked():
    d = CreativeDirector(require_distinct=5)
    hs = [hypothesis_from_axes("h1", 0.8, 0.7, 0.5, 0.7, 0.6, 0.6, 0.8)]
    out = run_director_then_intent(
        d, "INTENT_REF", hs, required_outputs=["final_film"],
    )
    assert out["intent_payload"]["status"] == "BLOCKED"
    assert out["director_report"]["blocked"] is True
