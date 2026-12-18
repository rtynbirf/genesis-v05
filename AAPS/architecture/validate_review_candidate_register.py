#!/usr/bin/env python3
"""Verify the line-level candidate register against the preserved critique appendix."""
from __future__ import annotations
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOSSIER = ROOT / "AAPS/research/AAPS-SOURCE-REVIEW-001_production_list_critique_alternatives_decision_input.md"
REGISTER = ROOT / "AAPS/research/review_candidate_register.v0.1.0.jsonl"
MANIFEST = ROOT / "AAPS/research/review_candidate_register.v0.1.0.manifest.json"

def extract_expected(dossier: str) -> list[dict]:
    lines = dossier.splitlines()
    section = "Unsectioned review"
    out = []
    for line_no in range(64, 786):
        raw = lines[line_no - 1]
        if re.match(r"^#{1,6}\s", raw):
            section = re.sub(r"^#{1,6}\s*", "", raw).strip()
        numbered = re.match(r"^(\s*)(\d{1,3})[.)]\s+(.+)$", raw)
        bullet = re.match(r"^(\s*)([-*])\s+(.+)$", raw)
        if numbered:
            out.append({"record_type":"NUMBERED_REVIEW_UNIT","source_line":line_no,"source_section":section,"source_marker":numbered.group(2)+".","indent":len(numbered.group(1)),"verbatim_text":numbered.group(3)})
        elif bullet:
            out.append({"record_type":"BULLETED_REVIEW_UNIT","source_line":line_no,"source_section":section,"source_marker":bullet.group(2)+" ","indent":len(bullet.group(1)),"verbatim_text":bullet.group(3)})
    return out

def validate(dossier: str, records: list[dict], manifest: dict) -> list[str]:
    errors = []
    expected = extract_expected(dossier)
    if len(records) != len(expected):
        errors.append(f"expected {len(expected)} enumerated review units, got {len(records)}")
    if len(records) != manifest.get("counts", {}).get("total_enumerated_units"):
        errors.append("manifest record count mismatch")
    for index, (actual, source) in enumerate(zip(records, expected), start=1):
        if actual.get("candidate_id") != f"REV-ITEM-{index:04d}":
            errors.append(f"record {index}: candidate ID/order mismatch")
        for field, value in source.items():
            if actual.get(field) != value:
                errors.append(f"record {index}: {field} does not match source appendix")
        if actual.get("status") != "CAPTURED_NOT_ASSESSED" or actual.get("decision") != "UNDECIDED":
            errors.append(f"record {index}: candidate was silently assessed or decided")
    return errors

def main() -> int:
    try:
        dossier = DOSSIER.read_text(encoding="utf-8")
        records = [json.loads(x) for x in REGISTER.read_text(encoding="utf-8").splitlines() if x.strip()]
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"INVALID: {exc}", file=sys.stderr)
        return 2
    errors = validate(dossier, records, manifest)
    if errors:
        print("\n".join(f"ERROR: {e}" for e in errors[:50]), file=sys.stderr)
        return 1
    print(f"VALID: {len(records)} enumerated critique/recommendation occurrences match the preserved appendix; all remain undecided.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
