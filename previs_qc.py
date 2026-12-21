"""Previs QC capability: fail-closed structural checks for storyboard/animatic packages.

Checks only structure and timing. No media is produced or inspected (PAUSE-safe).
"""
from __future__ import annotations

import math
from typing import Any

EPS = 1e-3


def _num(value: Any, name: str, issues: list[str]) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        issues.append(f"{name} is not a finite number: {value!r}")
        return None
    return float(value)


def check_storyboard(pkg: dict[str, Any]) -> list[str]:
    issues: list[str] = []
    panels = pkg.get("panels")
    if not isinstance(panels, list) or not panels:
        return ["storyboard.panels missing or empty"]
    seen: set[str] = set()
    for i, p in enumerate(panels):
        pid = p.get("id") if isinstance(p, dict) else None
        if not pid:
            issues.append(f"panel[{i}] has no id")
            continue
        if pid in seen:
            issues.append(f"duplicate panel id: {pid}")
        seen.add(pid)
    if pkg.get("panel_count") != len(panels):
        issues.append("panel_count does not match panels")
    return issues


def check_animatic(pkg: dict[str, Any], panel_ids: set[str] | None = None) -> list[str]:
    issues: list[str] = []
    frames = pkg.get("frames")
    if not isinstance(frames, list) or not frames:
        return ["animatic.frames missing or empty"]
    if pkg.get("media") is not None:
        issues.append("animatic.media must be null while production is PAUSED")
    cursor = 0.0
    total = 0.0
    seen: set[str] = set()
    for i, f in enumerate(frames):
        if not isinstance(f, dict):
            issues.append(f"frame[{i}] is not an object")
            continue
        fid = f.get("id", f"#{i}")
        if fid in seen:
            issues.append(f"duplicate frame id: {fid}")
        seen.add(fid)
        dur = _num(f.get("duration_s"), f"frame {fid}.duration_s", issues)
        if dur is not None:
            if dur <= 0:
                issues.append(f"frame {fid}.duration_s must be > 0")
            else:
                total += dur
        if "start_s" in f:
            start = _num(f["start_s"], f"frame {fid}.start_s", issues)
            if start is not None:
                if start + EPS < cursor:
                    issues.append(f"frame {fid} overlaps previous frame")
                elif start > cursor + EPS:
                    issues.append(f"gap before frame {fid}")
                cursor = start + (dur if dur and dur > 0 else 0.0)
        else:
            cursor += dur if dur and dur > 0 else 0.0
        if panel_ids is not None and f.get("panel_id") not in panel_ids:
            issues.append(f"frame {fid} references unknown panel: {f.get('panel_id')!r}")
    declared = pkg.get("duration_s")
    d = _num(declared, "animatic.duration_s", issues)
    if d is not None and abs(d - total) > EPS:
        issues.append(f"duration_s {d} != sum of frames {round(total, 3)}")
    if pkg.get("frame_count") != len(frames):
        issues.append("frame_count does not match frames")
    return issues


def previs_qc(inputs: dict[str, Any], parents: dict[str, Any]) -> Any:
    """Verify parent storyboard_package / animatic_package; raise on any issue."""
    from intent_runtime import ContractError

    sb = an = None
    sb_hash = an_hash = None
    for art in parents.values():
        c = art.content
        if isinstance(c, dict) and c.get("kind") == "storyboard_package":
            sb, sb_hash = c, art.content_hash
        elif isinstance(c, dict) and c.get("kind") == "animatic_package":
            an, an_hash = c, art.content_hash
    if sb is None and an is None:
        raise ContractError("previs_qc requires a storyboard_package or animatic_package parent")
    issues: list[str] = []
    panel_ids = None
    if sb is not None:
        issues += check_storyboard(sb)
        panel_ids = {p["id"] for p in sb.get("panels", []) if isinstance(p, dict) and p.get("id")}
    if an is not None:
        issues += check_animatic(an, panel_ids)
        if sb is not None and an.get("parent_storyboard_hash") not in (None, sb_hash):
            issues.append("animatic.parent_storyboard_hash does not match storyboard")
    if issues:
        raise ContractError("previs QC failed: " + "; ".join(issues))
    return {
        "kind": "previs_qc_report",
        "passed": True,
        "checked": [k for k, v in (("storyboard", sb), ("animatic", an)) if v is not None],
        "storyboard_hash": sb_hash,
        "animatic_hash": an_hash,
        "issues": [],
    }
