#!/usr/bin/env python3
"""Build a fail-closed 2D character rig readiness manifest from GENESIS assets.

Model sheets are references, not separable animation layers. This tool never
pretends a flat sheet is a rig. It reports exact missing cutout layers and
emits a deterministic rig contract for the next art/rigging pass.
"""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "GENESIS/production/apo-chemu"
MODEL = BASE / "assets/model-sheets"
RIG_SOURCE = BASE / "assets/rig-source"
OUT = BASE / "assets/rigs"
CHARACTERS = ("tim", "mira", "beep", "pixel", "bublik")
REQUIRED_LAYERS = (
    "body", "head", "eye_L", "eye_R", "mouth",
    "arm_L", "arm_R", "leg_L", "leg_R",
)
PIVOTS = {
    "body": [0.50, 0.55], "head": [0.50, 0.85],
    "eye_L": [0.40, 0.45], "eye_R": [0.60, 0.45],
    "mouth": [0.50, 0.68], "arm_L": [0.18, 0.20],
    "arm_R": [0.82, 0.20], "leg_L": [0.38, 0.08],
    "leg_R": [0.62, 0.08],
}
def sha256(path: Path) -> str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024), b""): h.update(chunk)
    return h.hexdigest()
def build() -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    records=[]
    for character in CHARACTERS:
        sheet=MODEL / f"MS_{character.upper()}_v1.png"
        source_dir=RIG_SOURCE / character
        found={name:(source_dir/f"{name}.png").is_file() for name in REQUIRED_LAYERS}
        missing=[name for name,exists in found.items() if not exists]
        records.append({
            "character_id":character,
            "model_sheet":str(sheet.relative_to(ROOT)) if sheet.is_file() else None,
            "model_sheet_sha256":sha256(sheet) if sheet.is_file() else None,
            "model_sheet_is_rig_source":False,
            "required_layers":list(REQUIRED_LAYERS),
            "available_layers":[name for name,exists in found.items() if exists],
            "missing_layers":missing,
            "pivot_contract_normalized":PIVOTS,
            "rig_status":"READY_FOR_RIG_BUILD" if not missing and sheet.is_file() else "BLOCKED_MISSING_LAYERED_ART",
            "blockers":(["missing model sheet"] if not sheet.is_file() else []) +
                       ([f"missing cutout layers: {', '.join(missing)}"] if missing else []),
        })
    report={
        "schema_version":"1.0.0",
        "pipeline":"GENESIS_2D_CUTOUT_RIG",
        "status":"READY_FOR_RIG_BUILD" if all(x["rig_status"]=="READY_FOR_RIG_BUILD" for x in records) else "BLOCKED",
        "principle":"A flat model sheet is a visual reference, never an animation rig.",
        "characters":records,
    }
    target=OUT/"rig_readiness.json"
    target.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return report
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--strict",action="store_true",help="exit non-zero while any character is blocked")
    args=parser.parse_args()
    report=build()
    print(json.dumps({"status":report["status"],"characters":len(report["characters"]),
                      "ready":sum(x["rig_status"]=="READY_FOR_RIG_BUILD" for x in report["characters"]),
                      "blocked":[x["character_id"] for x in report["characters"] if x["blockers"]],
                      "manifest":str((OUT/"rig_readiness.json").relative_to(ROOT))},ensure_ascii=False))
    if args.strict and report["status"]!="READY_FOR_RIG_BUILD": raise SystemExit(2)
if __name__=="__main__": main()
