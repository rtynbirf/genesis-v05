#!/usr/bin/env python3
"""Validate the append-only semantic assessment ledger for source production positions."""
from __future__ import annotations
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "AAPS/source/production_position_registry.v0.1.0.jsonl"
MANIFEST = ROOT / "AAPS/source/production_position_registry.v0.1.0.manifest.json"
SOURCE_TEXT = ROOT / "AAPS/source/PRODUCTION_INVENTORY_SOURCE_v1.txt"
LEDGER = ROOT / "AAPS/source/production_position_assessment_ledger.v0.1.0.jsonl"
ALLOWED_DISPOSITIONS = {"retain", "transform", "combine", "test", "defer", "not_selected_for_this_use_case"}
ALLOWED_APPLICABILITY = {"CORE", "CONDITIONAL", "OPTIONAL", "PROFILE_REQUIRED", "NOT_APPLICABLE"}
ALLOWED_OWNERSHIP = {"EXISTING_OWNER", "PARTIAL", "GAP_UNVERIFIED", "DUPLICATE_RISK"}
ALLOWED_EVIDENCE_KINDS = {"PROPOSED_MODEL", "SOURCE_INSPECTED", "CI_VERIFIED_SOURCE", "PRODUCTION_ARTIFACT"}
REQUIRED = {
    "assessment_id", "source_position_id", "source_number", "source_stage", "source_line",
    "source_registry_path", "source_registry_blob_sha", "source_inventory_path",
    "source_inventory_sha256", "source_text_locator", "assessment_status", "assessment_method",
    "atomic_ideas", "purpose", "applicability", "applicability_reason", "disposition",
    "own_decision", "ownership_state", "existing_mechanism_mapping", "related_position_ids",
    "relationship_semantics", "alternatives", "evidence_refs", "evidence_basis", "uncertainty",
    "reopening_condition", "related_review_candidate_ids", "implementation_status", "authority",
    "assessed_at",
}
AUTHORITY = "ASSESSMENT_PROPOSAL_ONLY; no canonical cycle or production execution authority"
RELATIONSHIP_SEMANTICS = "SEMANTIC_LINK_ONLY_NOT_EXECUTION_OR_SCHEDULING_EDGE"

def git_blob_sha(data: bytes) -> str:
    header = b"blob " + str(len(data)).encode("ascii") + bytes([0])
    return hashlib.sha1(header + data).hexdigest()

def validate(source_records: list[dict], manifest: dict, source_text: bytes,
             source_registry_bytes: bytes, assessments: list[dict]) -> list[str]:
    errors: list[str] = []
    source_ids = [r.get("position_id") for r in source_records]
    if len(source_ids) != len(set(source_ids)):
        errors.append("source position IDs are not unique")
    source_map = {r.get("position_id"): r for r in source_records}
    actual_text_sha = hashlib.sha256(source_text).hexdigest()
    expected_text_sha = manifest.get("source", {}).get("sha256")
    if actual_text_sha != expected_text_sha:
        errors.append("immutable source inventory SHA-256 does not match manifest")
    actual_registry_sha = git_blob_sha(source_registry_bytes)
    seen_assessments: set[str] = set()
    seen_positions: set[str] = set()
    for i, item in enumerate(assessments, 1):
        missing = REQUIRED - item.keys()
        if missing:
            errors.append(f"assessment {i}: missing fields {sorted(missing)}")
            continue
        aid = item.get("assessment_id")
        expected_aid = f"AAPS-SRC-ASSESS-{i:04d}"
        if aid != expected_aid:
            errors.append(f"assessment {i}: expected append-only ID {expected_aid}, got {aid}")
        if aid in seen_assessments:
            errors.append(f"assessment {i}: duplicate assessment ID {aid}")
        seen_assessments.add(aid)
        pid = item.get("source_position_id")
        if pid not in source_map:
            errors.append(f"assessment {i}: unknown source position {pid}")
            continue
        if pid in seen_positions:
            errors.append(f"assessment {i}: duplicate assessment for {pid}")
        seen_positions.add(pid)
        source = source_map[pid]
        for field in ("source_number", "source_stage", "source_line"):
            if item.get(field) != source.get(field):
                errors.append(f"assessment {i}: {field} does not match source registry")
        if item.get("source_registry_path") != "AAPS/source/production_position_registry.v0.1.0.jsonl":
            errors.append(f"assessment {i}: source registry path mismatch")
        if item.get("source_inventory_path") != manifest.get("source", {}).get("path"):
            errors.append(f"assessment {i}: source inventory path mismatch")
        if item.get("source_text_locator") != f"AAPS/source/production_position_registry.v0.1.0.jsonl#{pid}":
            errors.append(f"assessment {i}: source text locator mismatch")
        if item.get("source_registry_blob_sha") != actual_registry_sha:
            errors.append(f"assessment {i}: source registry blob SHA mismatch")
        if item.get("source_inventory_sha256") != expected_text_sha:
            errors.append(f"assessment {i}: source inventory SHA-256 reference mismatch")
        if item.get("assessment_status") != "ASSESSED_FIRST_PASS":
            errors.append(f"assessment {i}: invalid assessment_status")
        if item.get("applicability") not in ALLOWED_APPLICABILITY:
            errors.append(f"assessment {i}: invalid applicability")
        if item.get("disposition") not in ALLOWED_DISPOSITIONS:
            errors.append(f"assessment {i}: invalid disposition")
        if item.get("ownership_state") not in ALLOWED_OWNERSHIP:
            errors.append(f"assessment {i}: invalid ownership_state")
        if item.get("relationship_semantics") != RELATIONSHIP_SEMANTICS:
            errors.append(f"assessment {i}: related positions cannot imply execution/scheduling edges")
        if not isinstance(item.get("atomic_ideas"), list) or not item["atomic_ideas"]:
            errors.append(f"assessment {i}: atomic_ideas must be a non-empty list")
        for field in ("assessment_method", "purpose", "applicability_reason", "own_decision", "existing_mechanism_mapping",
                      "evidence_basis", "uncertainty", "reopening_condition", "source_text_locator"):
            if not isinstance(item.get(field), str) or not item[field].strip():
                errors.append(f"assessment {i}: {field} must be non-empty")
        if not isinstance(item.get("related_position_ids"), list):
            errors.append(f"assessment {i}: related_position_ids must be a list")
        else:
            for related in item["related_position_ids"]:
                if related not in source_map or related == pid:
                    errors.append(f"assessment {i}: invalid related position {related}")
        if not isinstance(item.get("evidence_refs"), list) or not item["evidence_refs"]:
            errors.append(f"assessment {i}: evidence_refs must be non-empty")
        else:
            for j, ev in enumerate(item["evidence_refs"], 1):
                if not isinstance(ev, dict):
                    errors.append(f"assessment {i}: evidence ref {j} must be an object")
                    continue
                if not all(isinstance(ev.get(k), str) and ev[k].strip() for k in ("path", "ref", "blob_sha", "claim")):
                    errors.append(f"assessment {i}: evidence ref {j} is incomplete")
                if ev.get("evidence_kind") not in ALLOWED_EVIDENCE_KINDS:
                    errors.append(f"assessment {i}: evidence ref {j} has invalid evidence_kind")
                if len(ev.get("blob_sha", "")) != 40 or any(ch not in "0123456789abcdef" for ch in ev.get("blob_sha", "")):
                    errors.append(f"assessment {i}: evidence ref {j} has invalid blob SHA")
        if item.get("implementation_status") != "NOT_IMPLEMENTED_BY_THIS_ASSESSMENT":
            errors.append(f"assessment {i}: assessment cannot claim implementation")
        if item.get("authority") != AUTHORITY:
            errors.append(f"assessment {i}: authority boundary missing or changed")
        if item.get("assessed_at") != "2026-12-18":
            errors.append(f"assessment {i}: assessed_at is invalid for this batch")
        # The source registry remains an immutable capture layer; assessment lives only here.
        if source.get("assessment_status") != "UNASSESSED" or source.get("applicability") != "UNASSESSED" or source.get("ownership") != "UNASSIGNED":
            errors.append(f"source registry row {pid} was mutated by assessment")
    return errors

def main() -> int:
    try:
        source_bytes = SOURCE.read_bytes()
        source_registry_bytes = source_bytes
        source = [json.loads(x) for x in source_bytes.decode("utf-8").splitlines() if x.strip()]
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        source_text = SOURCE_TEXT.read_bytes()
        ledger = [json.loads(x) for x in LEDGER.read_text(encoding="utf-8").splitlines() if x.strip()]
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        print(f"INVALID: {exc}", file=sys.stderr)
        return 2
    errors = validate(source, manifest, source_text, source_registry_bytes, ledger)
    if errors:
        print("\n".join(f"ERROR: {e}" for e in errors[:50]), file=sys.stderr)
        return 1
    print(f"VALID: {len(ledger)} source positions semantically assessed; {len(source) - len(ledger)} remain unassessed; source registry remains unchanged.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
