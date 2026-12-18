#!/usr/bin/env python3
"""Smoke-check AAPS Visual Contour JSON Schemas (stdlib only)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "schemas"
REQUIRED = [
    "cycle_contract.schema.json",
    "I74_character_identity.schema.json",
    "I75_style_identity.schema.json",
    "C12_composition_blueprint.schema.json",
    "C13_camera_package.schema.json",
    "C14_animatic_package.schema.json",
    "C16_generation_record.schema.json",
    "C17_visual_bible.schema.json",
    "F28_layout_scene.schema.json",
    "handoff_package.schema.json",
]

fails = []
for name in REQUIRED:
    path = ROOT / name
    if not path.exists():
        fails.append(f"MISSING {name}")
        continue
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("$schema") is None:
            fails.append(f"NO_$SCHEMA {name}")
        if data.get("title") is None:
            fails.append(f"NO_TITLE {name}")
        if data.get("type") != "object":
            fails.append(f"NOT_OBJECT {name}")
    except Exception as e:
        fails.append(f"PARSE_ERROR {name}: {e}")

if fails:
    print("FAIL")
    for f in fails:
        print(" ", f)
    sys.exit(1)

print(f"PASS {len(REQUIRED)} schemas")
sys.exit(0)
