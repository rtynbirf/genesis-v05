#!/usr/bin/env python3
"""Validate the append-only semantic assessment ledger against captured source IDs."""
from __future__ import annotations
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "AAPS/research/review_candidate_register.v0.1.0.jsonl"
LEDGER = ROOT / "AAPS/research/review_assessment_ledger.v0.1.0.jsonl"
ALLOWED = {"retain", "transform", "combine", "test", "defer", "not_selected_for_this_use_case"}
REQUIRED = {
    "assessment_id", "source_candidate_id", "source_dossier", "source_candidate_register",
    "source_text_locator", "atomic_ideas", "disposition", "own_decision",
    "existing_mechanism_mapping", "evidence_basis", "uncertainty",
    "reopening_condition", "implementation_status", "authority", "assessed_at"
}

def validate(source_records: list[dict], assessments: list[dict]) -> list[str]:
    errors = []
    source_ids = [r.get("candidate_id") for r in source_records]
    if len(source_ids) != len(set(source_ids)):
        errors.append("source candidate IDs are not unique")
    seen = set()
    for i, item in enumerate(assessments, 1):
        missing = REQUIRED - item.keys()
        if missing:
            errors.append(f"assessment {i}: missing fields {sorted(missing)}")
        cid = item.get("source_candidate_id")
        if cid not in source_ids:
            errors.append(f"assessment {i}: unknown source candidate {cid}")
        if cid in seen:
            errors.append(f"assessment {i}: duplicate assessment for {cid}")
        seen.add(cid)
        if item.get("disposition") not in ALLOWED:
            errors.append(f"assessment {i}: invalid disposition {item.get('disposition')}")
        if not isinstance(item.get("atomic_ideas"), list) or not item.get("atomic_ideas"):
            errors.append(f"assessment {i}: atomic_ideas must be a non-empty list")
        for field in ("own_decision", "existing_mechanism_mapping", "evidence_basis",
                      "uncertainty", "reopening_condition", "source_text_locator"):
            if not isinstance(item.get(field), str) or not item[field].strip():
                errors.append(f"assessment {i}: {field} must be non-empty")
        if item.get("implementation_status") != "NOT_IMPLEMENTED_BY_THIS_ASSESSMENT":
            errors.append(f"assessment {i}: assessment cannot claim implementation")
        if item.get("authority") != "ASSESSMENT_PROPOSAL_ONLY; no production execution or canonical cycle authority":
            errors.append(f"assessment {i}: authority boundary missing or changed")
    return errors

def main() -> int:
    try:
        source = [json.loads(x) for x in SOURCE.read_text(encoding="utf-8").splitlines() if x.strip()]
        ledger = [json.loads(x) for x in LEDGER.read_text(encoding="utf-8").splitlines() if x.strip()]
    except (OSError, json.JSONDecodeError) as exc:
        print(f"INVALID: {exc}", file=sys.stderr)
        return 2
    errors = validate(source, ledger)
    if errors:
        print("\n".join(f"ERROR: {e}" for e in errors[:50]), file=sys.stderr)
        return 1
    print(f"VALID: {len(ledger)} assessed records resolve to {len(source)} preserved source candidates; no implementation authority claimed.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
