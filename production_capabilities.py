"""Deterministic CORE storyboard and animatic metadata capabilities.

These workers create editable production planning artifacts, not rendered media.
They consume accepted upstream story/storyboard artifacts and emit validated,
content-addressable JSON through IntentRuntime.
"""
from __future__ import annotations

import math
from typing import Any


class ProductionCapabilityError(ValueError):
    """Invalid production capability input or parent artifact."""


def _positive_number(value: Any, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ProductionCapabilityError(f"{label} must be a positive finite number")
    try:
        valid = math.isfinite(value) and value > 0
    except (OverflowError, TypeError, ValueError):
        valid = False
    if not valid:
        raise ProductionCapabilityError(f"{label} must be a positive finite number")
    return float(value)


def _parent_of_kind(parents: dict[str, Any], kind: str) -> Any:
    for artifact in parents.values():
        content = getattr(artifact, "content", None)
        if isinstance(content, dict) and content.get("kind") == kind:
            return artifact
    raise ProductionCapabilityError(f"required parent artifact missing: {kind}")


def storyboard(inputs: dict[str, Any], parents: dict[str, Any]) -> dict[str, Any]:
    """Create one editable shot card per story beat unless explicit shots are supplied."""
    story_artifact = _parent_of_kind(parents, "story_package")
    story = story_artifact.content
    beats = story.get("beats")
    if not isinstance(beats, list) or not beats:
        raise ProductionCapabilityError("story_package must contain non-empty beats")
    raw_shots = inputs.get("shots")
    if raw_shots is None:
        raw_shots = [
            {
                "beat_id": beat["id"],
                "description": beat["text"],
                "shot_type": "MEDIUM",
                "duration_seconds": 4.0,
            }
            for beat in beats
        ]
    if not isinstance(raw_shots, list) or not raw_shots:
        raise ProductionCapabilityError("shots must be a non-empty list")
    beat_ids = {str(beat.get("id")) for beat in beats if isinstance(beat, dict)}
    seen: set[str] = set()
    clean: list[dict[str, Any]] = []
    for index, raw in enumerate(raw_shots, 1):
        if not isinstance(raw, dict):
            raise ProductionCapabilityError(f"shots[{index - 1}] must be an object")
        shot_id = str(raw.get("shot_id", f"SH{index:03d}")).strip()
        beat_id = str(raw.get("beat_id", "")).strip()
        description = str(raw.get("description", "")).strip()
        if not shot_id or shot_id in seen:
            raise ProductionCapabilityError(f"duplicate or empty shot_id: {shot_id!r}")
        if beat_id not in beat_ids:
            raise ProductionCapabilityError(f"shot {shot_id} references unknown beat: {beat_id}")
        if not description:
            raise ProductionCapabilityError(f"shot {shot_id} requires description")
        duration = _positive_number(raw.get("duration_seconds", 4), f"{shot_id}.duration_seconds")
        seen.add(shot_id)
        clean.append({
            "shot_id": shot_id,
            "beat_id": beat_id,
            "description": description,
            "shot_type": str(raw.get("shot_type", "MEDIUM")).upper(),
            "duration_seconds": duration,
        })
    return {
        "kind": "storyboard_package",
        "schema": "genesis.storyboard.v1",
        "shots": clean,
        "source_story_hash": story_artifact.content_hash,
        "rendered": False,
    }


def animatic(inputs: dict[str, Any], parents: dict[str, Any]) -> dict[str, Any]:
    """Turn storyboard shot durations into a deterministic frame-accurate timeline."""
    board_artifact = _parent_of_kind(parents, "storyboard_package")
    board = board_artifact.content
    shots = board.get("shots")
    if not isinstance(shots, list) or not shots:
        raise ProductionCapabilityError("storyboard_package must contain non-empty shots")
    fps = _positive_number(inputs.get("fps", 24), "fps")
    if not fps.is_integer():
        raise ProductionCapabilityError("fps must be an integer")
    cursor = 0
    timeline: list[dict[str, Any]] = []
    for shot in shots:
        duration = _positive_number(shot.get("duration_seconds"), f"{shot.get('shot_id')}.duration_seconds")
        frames = max(1, round(duration * fps))
        timeline.append({
            "shot_id": shot["shot_id"],
            "beat_id": shot["beat_id"],
            "start_frame": cursor,
            "end_frame": cursor + frames,
            "duration_frames": frames,
        })
        cursor += frames
    return {
        "kind": "animatic_timeline",
        "schema": "genesis.animatic.v1",
        "fps": int(fps),
        "timeline": timeline,
        "duration_frames": cursor,
        "duration_seconds": cursor / fps,
        "source_storyboard_hash": board_artifact.content_hash,
        "rendered": False,
    }
