#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for Creative Director Q-function v3.0."""
from __future__ import annotations

from creative_director_v30 import (
    CreativeDirector,
    Hypothesis,
    PIXAR_CONSTRAINTS,
    hypothesis_from_axes,
)


def test_selects_highest_q_under_constraints():
    d = CreativeDirector(require_distinct=2)
    h1 = hypothesis_from_axes("h1", 0.9, 0.8, 0.5, 0.8, 0.7, 0.6, 0.9)
    h2 = hypothesis_from_axes("h2", 0.6, 0.6, 0.9, 0.5, 0.5, 0.5, 0.6)
    h3 = hypothesis_from_axes("h3", 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7)
    report = d.evaluate("INTENT_01", [h1, h2, h3])
    assert report.blocked is False
    assert report.selected == "h1"
    assert "h1" in report.shortlist


def test_constraint_failure_zeros_q():
    d = CreativeDirector(require_distinct=1)
    bad = hypothesis_from_axes(
        "bad", 0.95, 0.9, 0.9, 0.9, 0.9, 0.9, 0.9,
        constraints={c: True for c in PIXAR_CONSTRAINTS},
    )
    bad.constraints_ok["has_conflict"] = False
    good = hypothesis_from_axes("good", 0.7, 0.7, 0.5, 0.7, 0.6, 0.6, 0.7)
    report = d.evaluate("INTENT_01", [bad, good])
    bad_r = next(r for r in report.evaluated if r.hypothesis_id == "bad")
    assert bad_r.constraints_ok is False
    assert bad_r.q_score == 0.0
    assert report.selected == "good"


def test_blocked_when_too_few_distinct():
    d = CreativeDirector(require_distinct=3)
    h1 = hypothesis_from_axes("h1", 0.8, 0.7, 0.5, 0.7, 0.6, 0.6, 0.8)
    h2 = hypothesis_from_axes("h2", 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5)
    report = d.evaluate("INTENT_01", [h1, h2])
    assert report.blocked is True
    assert report.selected is None


def test_missing_axis_blocks():
    d = CreativeDirector()
    h = Hypothesis(
        hypothesis_id="broken",
        scores={"narrative_coherence": 0.5},  # incomplete
        constraints_ok={c: True for c in PIXAR_CONSTRAINTS},
    )
    report = d.evaluate("INTENT_01", [h])
    assert report.blocked is True


def test_pareto_marks_dominated():
    d = CreativeDirector(require_distinct=1)
    # h_dom is strictly better or equal on every axis
    h_dom = hypothesis_from_axes("dom", 0.9, 0.9, 0.9, 0.9, 0.9, 0.9, 0.9)
    h_weak = hypothesis_from_axes("weak", 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5)
    report = d.evaluate("INTENT_01", [h_dom, h_weak])
    weak_r = next(r for r in report.evaluated if r.hypothesis_id == "weak")
    assert weak_r.dominated is True
    assert report.selected == "dom"


def test_report_hash_stable():
    d = CreativeDirector(require_distinct=2)
    hs = [
        hypothesis_from_axes("h1", 0.8, 0.7, 0.5, 0.7, 0.6, 0.6, 0.8),
        hypothesis_from_axes("h2", 0.6, 0.6, 0.8, 0.6, 0.7, 0.5, 0.6),
    ]
    r1 = d.evaluate("INTENT_01", hs)
    r2 = d.evaluate("INTENT_01", hs)
    assert r1.report_hash == r2.report_hash
    assert r1.report_hash
