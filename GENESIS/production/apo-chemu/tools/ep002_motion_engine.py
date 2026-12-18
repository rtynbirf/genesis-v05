#!/usr/bin/env python3
"""Fail-closed entrypoint for EP002 motion-first production.
A contact sheet or a sequence of still holds is never accepted as animation.
"""
from __future__ import annotations
import argparse, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "EP002_MOTION_PLAN.json"
KINDS = {"translate", "rotate", "scale", "deform", "follow"}

def load_plan():
    data = json.loads(PLAN.read_text(encoding="utf-8"))
    if data.get("format") != "apo-chemu-motion-plan-v1":
        raise ValueError("unsupported motion plan")
    if not data.get("shots"):
        raise ValueError("motion plan has no shots")
    for shot in data["shots"]:
        if shot.get("duration_frames", 0) <= 0 or not shot.get("actions"):
            raise ValueError(f"{shot.get('id')}: no duration/actions")
        if not any(a.get("kind") in KINDS for a in shot["actions"]):
            raise ValueError(f"{shot['id']}: no animated action")
        if not shot.get("actors"):
            raise ValueError(f"{shot['id']}: no actors")
    return data

def missing_assets(plan):
    paths = []
    for shot in plan["shots"]:
        paths += [shot["background"], *shot["actors"].values()]
    return sorted({p for p in paths if not (ROOT / p).is_file()})

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--render", action="store_true")
    args = parser.parse_args()
    plan = load_plan()
    missing = missing_assets(plan)
    if missing:
        print("BLOCKED: missing approved layered animation assets; no slideshow fallback:")
        print("\n".join(" - " + p for p in missing))
        return 2
    if args.check:
        print(f"PASS: {len(plan['shots'])} motion shots; {sum(s['duration_frames'] for s in plan['shots'])} frames")
        return 0
    if args.render:
        renderer = ROOT / "tools" / "render_layered_shots.py"
        if not renderer.is_file():
            print("BLOCKED: layered character renderer is not installed", file=sys.stderr)
            return 2
        subprocess.run([sys.executable, str(renderer), str(PLAN)], check=True)
        return 0
    parser.print_help()
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
