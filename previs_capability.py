"""Previsualization capabilities: storyboard panels and animatic timing.

No rendered media while production PAUSE is in force — packages are structured evidence only.
"""
from __future__ import annotations

from typing import Any


def storyboard(inputs: dict[str, Any], parents: dict[str, Any]) -> Any:
    from intent_runtime import ContractError

    panels = inputs.get("panels")
    parent_story_hash = None
    parent_beats: list = []
    for art in parents.values():
        if isinstance(art.content, dict) and art.content.get("kind") == "story_package":
            parent_story_hash = art.content_hash
            parent_beats = list(art.content.get("beats") or [])
            break
    if panels is None:
        if not parent_beats:
            raise ContractError("storyboard requires inputs.panels or parent story_package beats")
        panels = [
            {
                "id": f"P{i+1:02d}",
                "beat_id": str(b.get("id", f"B{i+1:02d}")),
                "description": str(b.get("text", "")),
                "shot": "MS",
            }
            for i, b in enumerate(parent_beats)
        ]
    if not isinstance(panels, list) or not panels:
        raise ContractError("storyboard requires non-empty panels")
    clean = []
    for i, p in enumerate(panels):
        if not isinstance(p, dict) or not p.get("description"):
            raise ContractError(f"invalid panel at index {i}")
        clean.append(
            {
                "id": str(p.get("id", f"P{i+1:02d}")),
                "beat_id": str(p.get("beat_id", "")),
                "description": str(p["description"]),
                "shot": str(p.get("shot", "MS")),
            }
        )
    return {
        "kind": "storyboard_package",
        "panels": clean,
        "panel_count": len(clean),
        "parent_story_hash": parent_story_hash,
    }


def animatic(inputs: dict[str, Any], parents: dict[str, Any]) -> Any:
    from intent_runtime import ContractError

    parent_sb_hash = None
    panels: list = []
    for art in parents.values():
        if isinstance(art.content, dict) and art.content.get("kind") == "storyboard_package":
            parent_sb_hash = art.content_hash
            panels = list(art.content.get("panels") or [])
            break
    duration_per = float(inputs.get("seconds_per_panel", 2.0))
    if duration_per <= 0:
        raise ContractError("seconds_per_panel must be positive")
    if not panels and not inputs.get("frames"):
        raise ContractError("animatic requires parent storyboard_package or inputs.frames")
    frames = inputs.get("frames")
    if frames is None:
        frames = []
        t = 0.0
        for i, p in enumerate(panels):
            frames.append(
                {
                    "id": f"F{i+1:02d}",
                    "panel_id": p.get("id", f"P{i+1:02d}"),
                    "start_s": round(t, 3),
                    "duration_s": duration_per,
                    "description": p.get("description", ""),
                }
            )
            t += duration_per
    if not isinstance(frames, list) or not frames:
        raise ContractError("animatic frames empty")
    total = sum(float(f.get("duration_s", 0)) for f in frames)
    return {
        "kind": "animatic_package",
        "frames": frames,
        "frame_count": len(frames),
        "duration_s": round(total, 3),
        "parent_storyboard_hash": parent_sb_hash,
        "media": None,
    }
