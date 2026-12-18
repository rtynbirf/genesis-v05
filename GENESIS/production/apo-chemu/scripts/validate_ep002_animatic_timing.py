#!/usr/bin/env python3
"""Validate the EP002 EDL against its recorded cue sheet. Standard library only."""
from __future__ import annotations
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EDL = ROOT / "PILOT_002_ANIMATIC_TIMING.md"
CUES = ROOT / "PILOT_002_AUDIO_CUE_SHEET.md"
ROW = re.compile(r"^\|\s*(ID\d{2}|\d{2}[A-Z]{1,2})\s*\|\s*(\d{2}:\d{2})\s*\|\s*(\d{2}:\d{2})\s*\|\s*(\d+)\s*\|(.+)$")
CUE = re.compile(r"v(\d{2})")
CUE_ROW = re.compile(r"\|\s*v(\d{2})_[^|]+\|\s*(\d+)\s*\|")

def seconds(tc: str) -> int:
    m, s = map(int, tc.split(":"))
    if s >= 60:
        raise ValueError(f"invalid timecode: {tc}")
    return m * 60 + s

def parse_edl(text: str):
    rows = []
    for line in text.splitlines():
        m = ROW.match(line)
        if not m:
            continue
        shot, start, end, duration, sound = m.groups()
        rows.append((shot, seconds(start), seconds(end), int(duration), sound))
    return rows

def parse_cues(text: str):
    cues = {}
    for line in text.splitlines():
        m = CUE_ROW.search(line)
        if m:
            cues[int(m.group(1))] = int(m.group(2))
    return cues

def validate(edl_text: str, cue_text: str):
    errors = []
    rows = parse_edl(edl_text)
    cues = parse_cues(cue_text)
    if len(rows) != 29:
        errors.append(f"expected 29 shots (27 picture + 2 ident), found {len(rows)}")
    if len(cues) != 30 or set(cues) != set(range(1, 31)):
        errors.append("cue sheet must contain each cue v01..v30 exactly once")
    cursor = 0
    used = []
    for shot, start, end, duration, sound in rows:
        if start != cursor:
            errors.append(f"{shot}: gap/overlap; expected start {cursor}s, got {start}s")
        if end <= start or end - start != duration:
            errors.append(f"{shot}: invalid duration {start}-{end} ({duration}s)")
        cursor = end
        scene_match = re.match(r"(\d{2})", shot)
        if scene_match and not shot.startswith("ID"):
            scene = int(scene_match.group(1))
            for n in CUE.findall(sound):
                cue = int(n)
                used.append(cue)
                if cue not in cues:
                    errors.append(f"{shot}: references missing cue v{cue:02d}")
                elif cues[cue] != scene:
                    errors.append(f"{shot}: cue v{cue:02d} belongs to scene {cues[cue]}, not {scene}")
    if cursor != 260:
        errors.append(f"timeline must end at 260s, ends at {cursor}s")
    if used != list(range(1, 31)):
        errors.append(f"EDL cue sequence must use v01..v30 exactly once; got {used}")
    if sum(r[3] for r in rows if not r[0].startswith("ID")) != 230:
        errors.append("story picture duration must be 230s")
    if sum(r[3] for r in rows if r[0].startswith("ID")) != 30:
        errors.append("series ident duration must be 30s")
    ids = [r[0] for r in rows if r[0].startswith("ID")]
    if ids != ["ID01", "ID02"]:
        errors.append(f"expected ID01, ID02 ident holds; got {ids}")
    for required in ("no strobe", "9:16", "adult", "never"):
        if required not in edl_text.lower():
            errors.append(f"missing safety/continuity constraint: {required}")
    return errors

def main():
    errors = validate(EDL.read_text(encoding="utf-8"), CUES.read_text(encoding="utf-8"))
    if errors:
        print("\n".join(f"FAIL: {e}" for e in errors))
        return 1
    print("PASS: 29 shots, 260s total (230s story + 30s ident), cue IDs v01-v30 exactly once and scene-matched.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
