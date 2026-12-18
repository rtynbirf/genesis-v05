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
SOURCE_REGISTER_PATH = "AAPS/research/review_candidate_register.v0.1.0.jsonl"
REQUIRED = {
    "assessment_id", "source_candidate_id", "source_dossier", "source_candidate_register",
    "source_text_locator", "source_line", "source_register_blob_sha", "atomic_ideas",
    "disposition", "own_decision", "existing_mechanism_mapping", "evidence_basis",
    "uncertainty", "reopening_condition", "implementation_status", "authority", "assessed_at"
}

def validate(source_records: list[dict], assessments: list[dict]) -> list[str]:
    errors = []
    source_ids = [r.get("candidate_id") for r in source_records]
    if len(source_ids) != len(set(source_ids)):
        errors.append("source candidate IDs are not unique")
    source_by_id = {r.get("candidate_id"): r for r in source_records}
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
        source = source_by_id.get(cid)
        if source is not None:
            if item.get("assessment_id") != f"AAPS-REV-ASSESS-{i:04d}":
                errors.append(f"assessment {i}: assessment_id is not append-order stable")
            if item.get("source_dossier") != source.get("source_dossier"):
                errors.append(f"assessment {i}: source_dossier does not match source register")
            if item.get("source_candidate_register") != SOURCE_REGISTER_PATH:
                errors.append(f"assessment {i}: source_candidate_register path mismatch")
            if item.get("source_line") != source.get("source_line"):
                errors.append(f"assessment {i}: source_line does not match source register")
            if not isinstance(item.get("source_text_locator"), str) or cid not in item.get("source_text_locator", ""):
                errors.append(f"assessment {i}: source_text_locator does not identify candidate")
            if not isinstance(item.get("source_register_blob_sha"), str) or len(item.get("source_register_blob_sha", "")) != 40:
                errors.append(f"assessment {i}: source_register_blob_sha is not a Git blob SHA")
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
    missing = set(source_ids) - seen
    if missing:
        errors.append(f"coverage incomplete: {len(missing)} source candidates have no assessment")
    blob_shas = {item.get("source_register_blob_sha") for item in assessments}
    if len(blob_shas) > 1:
        errors.append("assessments reference multiple source-register blob SHAs")
    for sha in blob_shas:
        if not isinstance(sha, str) or len(sha) != 40 or any(c not in "0123456789abcdef" for c in sha):
            errors.append("source-register blob SHA must be a 40-character lowercase hex Git blob SHA")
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
