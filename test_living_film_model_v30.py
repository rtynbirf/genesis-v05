#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for Living Film Model v3.0."""
from __future__ import annotations

import pytest

from living_film_model_v30 import (
    EntityKind,
    LivingFilmModel,
    TransitionType,
    make_create,
    make_update,
)


def test_create_and_update_chain():
    m = LivingFilmModel()
    e0 = make_create("evt0", 0, EntityKind.CHARACTER, "CHAR_A", {"name": "A", "has_key": True})
    st0 = m.apply(e0)
    assert st0.revision == 0
    assert st0.attrs["has_key"] is True

    e1 = make_update(
        "evt1", 1, EntityKind.CHARACTER, "CHAR_A",
        {"has_key": False}, expected_revision=0, parents=["evt0"],
    )
    st1 = m.apply(e1)
    assert st1.revision == 1
    assert st1.attrs["has_key"] is False
    assert st1.causal_parent == "evt1"


def test_stale_revision_rejected():
    m = LivingFilmModel()
    m.apply(make_create("evt0", 0, EntityKind.CHARACTER, "CHAR_A", {"x": 1}))
    with pytest.raises(ValueError, match="stale revision"):
        m.apply(make_update(
            "evt1", 1, EntityKind.CHARACTER, "CHAR_A",
            {"x": 2}, expected_revision=99,
        ))


def test_idempotent_replay():
    m = LivingFilmModel()
    e = make_create("evt0", 0, EntityKind.PROP, "KEY_01", {"color": "gold"})
    m.apply(e)
    st2 = m.apply(e)  # exact replay
    assert st2.revision == 0
    assert st2.attrs["color"] == "gold"


def test_conflicting_event_id():
    m = LivingFilmModel()
    m.apply(make_create("evt0", 0, EntityKind.PROP, "KEY_01", {"color": "gold"}))
    bad = make_create("evt0", 0, EntityKind.PROP, "KEY_01", {"color": "silver"})
    with pytest.raises(ValueError, match="conflicting"):
        m.apply(bad)


def test_impact_analysis():
    m = LivingFilmModel()
    m.apply(make_create("evt0", 0, EntityKind.CHARACTER, "CHAR_A", {"has_key": True}))
    m.apply(make_create("evt1", 1, EntityKind.PROP, "KEY_01", {"owner": "CHAR_A"}))
    m.register_shot_dependencies("SHOT_021", ["character:CHAR_A", "prop:KEY_01"])
    m.register_shot_dependencies("SHOT_022", ["character:CHAR_B"])

    report = m.impact_analysis(["character:CHAR_A"])
    assert "SHOT_021" in report.invalidated_shots
    assert "SHOT_022" not in report.invalidated_shots


def test_shot_context_contains_current_state():
    m = LivingFilmModel()
    m.apply(make_create("evt0", 0, EntityKind.CHARACTER, "CHAR_A", {"has_key": True}))
    m.register_shot_dependencies("SHOT_021", ["character:CHAR_A"])
    ctx = m.shot_context("SHOT_021")
    assert "character:CHAR_A" in ctx["entities"]
    assert ctx["entities"]["character:CHAR_A"]["attrs"]["has_key"] is True
    assert ctx["model_chain_hash"]


def test_snapshot_stable():
    m = LivingFilmModel()
    m.apply(make_create("evt0", 0, EntityKind.CHARACTER, "CHAR_A", {"name": "A"}))
    s1 = m.snapshot()
    s2 = m.snapshot()
    assert s1["chain_hash"] == s2["chain_hash"]
    assert s1["schema"] == "GENESIS-LFM-3.0"
