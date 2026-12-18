#!/usr/bin/env python3
"""Verify the complete source-position registry against its immutable source snapshot."""
from __future__ import annotations
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "AAPS/source/PRODUCTION_INVENTORY_SOURCE_v1.txt"
REGISTRY = ROOT / "AAPS/source/production_position_registry.v0.1.0.jsonl"
MANIFEST = ROOT / "AAPS/source/production_position_registry.v0.1.0.manifest.json"

def validate_records(source_text: str, records: list[dict], manifest: dict) -> list[str]:
    errors: list[str] = []
    lines = source_text.splitlines()
    if len(records) != 1585:
        errors.append(f"expected 1585 records, got {len(records)}")
    numbers = [r.get("source_number") for r in records]
    if numbers != list(range(1, 1586)):
        errors.append("source positions must be a contiguous 1..1585 sequence")
    ids = [r.get("position_id") for r in records]
    if len(ids) != len(set(ids)):
        errors.append("position IDs must be unique")
    if ids != [f"SRC-POS-{n:04d}" for n in range(1, 1586)]:
        errors.append("stable position IDs must match source numbers 1..1585")
    stage = [r for r in records if r.get("record_type") == "STAGE_OPERATION"]
    cross = [r for r in records if r.get("record_type") == "CROSS_CUTTING_PROCESS"]
    if len(stage) != 1560:
        errors.append(f"expected 1560 stage operations, got {len(stage)}")
    if len(cross) != 25:
        errors.append(f"expected 25 cross-cutting processes, got {len(cross)}")
    for record in records:
        n = record.get("source_number")
        line_no = record.get("source_line")
        if not isinstance(line_no, int) or not 1 <= line_no <= len(lines):
            errors.append(f"{record.get('position_id')}: invalid source line")
            continue
        raw = lines[line_no - 1]
        if record.get("record_type") == "STAGE_OPERATION":
            match = re.match(r"^\s*(\d{1,4})[.)]\s+(.+)$", raw)
            if not match or int(match.group(1)) != n or match.group(2) != record.get("source_text"):
                errors.append(f"{record.get('position_id')}: source text/line mismatch")
            if not isinstance(record.get("source_stage"), int) or not 1 <= record["source_stage"] <= 71:
                errors.append(f"{record.get('position_id')}: invalid source stage")
        elif record.get("record_type") == "CROSS_CUTTING_PROCESS":
            match = re.match(r"^\|\s*(15\d\d)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|", raw)
            if not match or int(match.group(1)) != n or match.group(2) != record.get("source_text") or match.group(3) != record.get("source_timing"):
                errors.append(f"{record.get('position_id')}: cross-cutting source text/line mismatch")
        else:
            errors.append(f"{record.get('position_id')}: unknown record_type")
        if record.get("assessment_status") != "UNASSESSED" or record.get("applicability") != "UNASSESSED" or record.get("ownership") != "UNASSIGNED" or record.get("target_domain") != "UNASSIGNED":
            errors.append(f"{record.get('position_id')}: normalization must not silently assess or assign the source item")
    source_hash = hashlib.sha256(source_text.encode("utf-8")).hexdigest()
    expected_hash = manifest.get("source", {}).get("sha256")
    if expected_hash != source_hash:
        errors.append(f"manifest source SHA-256 mismatch: expected {expected_hash}, actual {source_hash}")
    return errors

def main() -> int:
    try:
        source_text = SOURCE.read_text(encoding="utf-8")
        raw_lines = REGISTRY.read_text(encoding="utf-8").splitlines()
        records = [json.loads(line) for line in raw_lines if line.strip()]
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"INVALID: {exc}", file=sys.stderr)
        return 2
    errors = validate_records(source_text, records, manifest)
    if errors:
        print("\n".join(f"ERROR: {e}" for e in errors), file=sys.stderr)
        return 1
    print("VALID: 1,560 stage operations + 25 cross-cutting processes = 1,585 source positions; IDs, source lines, exact text, UNASSESSED status and source SHA-256 verified.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
