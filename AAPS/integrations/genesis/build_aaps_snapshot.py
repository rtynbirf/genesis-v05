"""Build a read-only AAPS evidence bundle from the GENESIS production manifest.

This joins the existing observation adapter and evidence fingerprint audit.
It does not evaluate gate semantics, infer approvals, or mutate GENESIS.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
from typing import Any

from read_only_adapter import normalize_pipeline
from verify_manifest_evidence import audit
from wtie_proposal_adapter import build_wtie_proposal_observation


def build_snapshot(manifest_path: Path, repository_root: Path, *, source_ref: str) -> dict[str, Any]:
    manifest_path = manifest_path.resolve()
    root = repository_root.resolve()
    if not manifest_path.is_relative_to(root):
        raise ValueError("manifest must be inside repository root")

    raw = manifest_path.read_bytes()
    source_sha = hashlib.sha256(raw).hexdigest()
    manifest = json.loads(raw)
    observation = normalize_pipeline(manifest, source_ref=source_ref)
    evidence = audit(manifest_path, root)
    decision_proposals = build_wtie_proposal_observation(root, source_ref=source_ref)

    if evidence["source"]["manifest_sha256"] != source_sha:
        raise ValueError("observation/evidence source manifest fingerprint mismatch")

    observation_products = {p["product_id"]: p for p in observation["products"]}
    evidence_products = {r["product_id"] for r in evidence["references"]}
    if evidence_products - set(observation_products):
        raise ValueError("evidence references contain products absent from observation")

    gate_counts = {}
    for product in observation["products"]:
        gate_counts[product["product_id"]] = {
            status: sum(g["status"] == status for g in product["gates"])
            for status in ("PASS", "FAIL", "BLOCKED", "NOT_STARTED")
        }

    return {
        "schema": "aaps.genesis-integration-snapshot",
        "schema_version": "0.2.0",
        "mode": "read_only",
        "source": {
            "repository": "rtynbirf/genesis-v05",
            "ref": source_ref,
            "manifest_path": manifest_path.relative_to(root).as_posix(),
            "manifest_sha256": source_sha,
        },
        "observation": observation,
        "evidence_audit": evidence,
        "decision_proposals": decision_proposals,
        "derived_summary": {
            "products": len(observation["products"]),
            "gate_records": sum(len(p["gates"]) for p in observation["products"]),
            "gate_status_counts_by_product": gate_counts,
            "evidence_references": evidence["summary"]["references_checked"],
            "unique_evidence_files": evidence["summary"]["unique_files_present"],
            "missing_or_empty_evidence": evidence["summary"]["missing_or_empty"],
            "decision_proposals_status": decision_proposals["overall_validation_status"],
        },
        "authority": {
            "genesis_remains_gate_and_project_state_owner": True,
            "aaps_is_observation_and_aggregation_only": True,
            "source_gate_verdicts_unchanged": True,
            "human_signoff_not_inferred": True,
            "no_execution_or_source_mutation": True,
            "decision_proposals_are_observations_only": True,
            "aaps_does_not_approve_genesis_decisions": True,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--repository-root", type=Path, default=Path.cwd())
    parser.add_argument("--source-ref", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = build_snapshot(args.manifest, args.repository_root, source_ref=args.source_ref)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["derived_summary"], ensure_ascii=False, sort_keys=True))
    return 1 if result["derived_summary"]["missing_or_empty_evidence"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
