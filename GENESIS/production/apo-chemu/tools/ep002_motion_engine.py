#!/usr/bin/env python3
"""EP002 motion production entrypoint. Uses real character-sheet sprites, not slides."""
from __future__ import annotations
import argparse, json, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PLAN=ROOT/"EP002_MOTION_PLAN.json"
RENDERER=ROOT/"tools/ep002_puppet_renderer.py"
SHEETS={k:ROOT/f"characters/{k}/{k}_model_sheet_v001.png" for k in ("tim","mira","beep","pixel","bublik")}
KINDS={"translate","rotate","scale","deform","follow"}

def validate():
    data=json.loads(PLAN.read_text(encoding="utf-8"))
    if data.get("format")!="apo-chemu-motion-plan-v1" or not data.get("shots"):
        raise ValueError("invalid or empty EP002 motion plan")
    for shot in data["shots"]:
        if shot.get("duration_frames",0)<=0 or not shot.get("actors"):
            raise ValueError(f"{shot.get('id')}: duration/actors missing")
        if not any(a.get("kind") in KINDS for a in shot.get("actions",[])):
            raise ValueError(f"{shot.get('id')}: no time-based action")
    missing=[str(p.relative_to(ROOT)) for p in SHEETS.values() if not p.is_file()]
    if missing: raise FileNotFoundError("missing character sheets: "+", ".join(missing))
    if not RENDERER.is_file(): raise FileNotFoundError(RENDERER)
    return data

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--check",action="store_true")
    ap.add_argument("--render",action="store_true")
    ap.add_argument("--output",type=Path)
    a=ap.parse_args()
    data=validate()
    if a.render:
        cmd=[sys.executable,str(RENDERER)]
        if a.output: cmd += ["--output",str(a.output)]
        subprocess.run(cmd,check=True)
    else:
        print(f"PASS: {len(data['shots'])} motion beats; {sum(s['duration_frames'] for s in data['shots'])} planned frames; 5 canon character sheets")
    return 0
if __name__=="__main__": raise SystemExit(main())
