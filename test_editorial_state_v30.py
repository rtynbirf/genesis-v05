#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for Editorial State v3.0."""
from __future__ import annotations

import pytest

from editorial_state_v30 import (
    Clip,
    EditorialState,
    TimeRange,
    TrackKind,
    Transition,
    TransitionKind,
)


def _clip(cid: str, shot: str, start: int, dur: int, media: str | None = None) -> Clip:
    return Clip(
        clip_id=cid,
        shot_ref=shot,
        media_ref=media,
        source_range=TimeRange(0, dur),
        timeline_range=TimeRange(start, dur),
    )


def test_append_and_duration():
    ed = EditorialState(fps=24)
    ed.add_track("V1", TrackKind.VIDEO)
    ed.append_clip("V1", _clip("c1", "SHOT_01", 0, 48, "media_a"))
    ed.append_clip("V1", _clip("c2", "SHOT_02", 48, 24, "media_b"))
    assert ed.total_duration_frames() == 72
    assert abs(ed.duration_seconds() - 3.0) < 1e-9


def test_retime_shifts_later_clips():
    ed = EditorialState(fps=24)
    ed.add_track("V1", TrackKind.VIDEO)
    ed.append_clip("V1", _clip("c1", "SHOT_01", 0, 48, "media_a"))
    ed.append_clip("V1", _clip("c2", "SHOT_02", 48, 24, "media_b"))
    ed.append_clip("V1", _clip("c3", "SHOT_03", 72, 24))

    impact = ed.retime_clip("V1", "c1", 60)  # +12 frames
    assert impact.retimed_clips == ["c1"]
    assert impact.shifted_clips == ["c2", "c3"]
    assert "media_a" in impact.invalidated_media

    c2 = next(c for c in ed.tracks["V1"].clips if c.clip_id == "c2")
    assert c2.timeline_range.start_frame == 60
    c3 = next(c for c in ed.tracks["V1"].clips if c.clip_id == "c3")
    assert c3.timeline_range.start_frame == 84
    assert ed.total_duration_frames() == 108


def test_retime_zero_delta_noop():
    ed = EditorialState(fps=24)
    ed.add_track("V1", TrackKind.VIDEO)
    ed.append_clip("V1", _clip("c1", "SHOT_01", 0, 48))
    impact = ed.retime_clip("V1", "c1", 48)
    assert impact.retimed_clips == []
    assert impact.shifted_clips == []


def test_overlap_on_append_rejected():
    ed = EditorialState(fps=24)
    ed.add_track("V1", TrackKind.VIDEO)
    ed.append_clip("V1", _clip("c1", "SHOT_01", 0, 48))
    with pytest.raises(ValueError, match="overlaps"):
        ed.append_clip("V1", _clip("c2", "SHOT_02", 24, 24))


def test_otio_like_shape():
    ed = EditorialState(fps=24, name="reel")
    ed.add_track("V1", TrackKind.VIDEO)
    ed.append_clip("V1", _clip("c1", "SHOT_01", 0, 24, "m1"))
    doc = ed.to_otio_like()
    assert doc["OTIO_SCHEMA"] == "Timeline.1"
    assert doc["tracks"][0]["children"][0]["metadata"]["shot_ref"] == "SHOT_01"
    assert doc["metadata"]["genesis_schema"] == "GENESIS-EDIT-3.0"


def test_clip_at():
    ed = EditorialState(fps=24)
    ed.add_track("V1", TrackKind.VIDEO)
    ed.append_clip("V1", _clip("c1", "SHOT_01", 0, 48))
    ed.append_clip("V1", _clip("c2", "SHOT_02", 48, 24))
    assert ed.clip_at("V1", 10).clip_id == "c1"
    assert ed.clip_at("V1", 48).clip_id == "c2"
    assert ed.clip_at("V1", 100) is None
