#!/usr/bin/env python3
"""Validate I74/I75 packages against required keys (stdlib)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "packages"
fails = []

I74_REQUIRED = {"character_id", "package_version", "status", "immutable_features", "allowed_variations"}
I75_REQUIRED = {"style_id", "package_version", "status", "visual_language"}

for path in sorted((ROOT / "I74").glob("*.json")) if (ROOT / "I74").exists() else []:
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
        missing = I74_REQUIRED - set(d.keys())
        if missing:
            fails.append(f"{path.name} missing {missing}")
        if d.get("status") not in {"DRAFT", "APPROVED", "LOCKED", "DEPRECATED"}:
            fails.append(f"{path.name} bad status {d.get('status')}")
    except Exception as e:
        fails.append(f"{path.name} {e}")

for path in sorted((ROOT / "I75").glob("*.json")) if (ROOT / "I75").exists() else []:
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
        missing = I75_REQUIRED - set(d.keys())
        if missing:
            fails.append(f"{path.name} missing {missing}")
    except Exception as e:
        fails.append(f"{path.name} {e}")

if fails:
    print("FAIL")
    for f in fails:
        print(" ", f)
    sys.exit(1)

n74 = len(list((ROOT / "I74").glob("*.json"))) if (ROOT / "I74").exists() else 0
n75 = len(list((ROOT / "I75").glob("*.json"))) if (ROOT / "I75").exists() else 0
print(f"PASS I74={n74} I75={n75}")
sys.exit(0)
