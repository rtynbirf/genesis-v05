#!/usr/bin/env python3
"""Compare source-backed cycle candidates with the reconstruction; never mutate it."""
from __future__ import annotations
import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

SHA_RE = re.compile(r"^[0-9a-f]{40}$")
ALLOWED_FIELDS = {"name", "version", "status", "responsibility", "inputs", "outputs"}


def reconcile(registry: dict[str, Any], candidate: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(registry, dict) or not isinstance(candidate, dict):
        raise ValueError("registry and candidate must be JSON objects")
    if registry.get("authority") != "non_canonical_reconstruction":
        raise ValueError("baseline must be a non-canonical reconstruction")
    source = candidate.get("source")
    if not isinstance(source, dict):
        raise ValueError("candidate.source is required")
    for key in ("repository", "ref", "path"):
        if not isinstance(source.get(key), str) or not source[key].strip():
            raise ValueError(f"candidate.source.{key} is required")
    if not isinstance(source.get("blob_sha"), str) or not SHA_RE.fullmatch(source["blob_sha"]):
        raise ValueError("candidate.source.blob_sha must be a 40-character Git SHA")
    cycle_id = candidate.get("cycle_id")
    if not isinstance(cycle_id, str) or not re.fullmatch(r"[A-Z][0-9]{2}", cycle_id):
        raise ValueError("candidate.cycle_id is invalid")
    fields = candidate.get("fields")
    if not isinstance(fields, dict) or not fields:
        raise ValueError("candidate.fields must be a non-empty object")
    uncertainty = candidate.get("uncertainty")
    if uncertainty is None:
        uncertainty = {"status": "UNKNOWN", "reason": "source supplied no uncertainty assessment"}
    if not isinstance(uncertainty, dict):
        raise ValueError("candidate.uncertainty must be an object when supplied")
    unknown = sorted(set(fields) - ALLOWED_FIELDS)
    if unknown:
        raise ValueError("unsupported candidate fields: " + ", ".join(unknown))

    baseline = next((c for c in registry.get("cycles", []) if c.get("id") == cycle_id), None)
    comparisons = []
    for field, candidate_value in sorted(fields.items()):
        baseline_value = baseline.get(field) if baseline else None
        if not baseline or field not in baseline or baseline_value is None:
            result = "NEW_EVIDENCE"
        elif baseline_value == candidate_value:
            result = "MATCH"
        else:
            result = "CONFLICT"
        comparisons.append({
            "field": field,
            "baseline_value": baseline_value,
            "candidate_value": candidate_value,
            "result": result,
        })
    return {
        "schema": "aaps.cycle-source-candidate-reconciliation",
        "schema_version": "0.1.0",
        "cycle_id": cycle_id,
        "baseline_registry_id": registry.get("registry_id"),
        "baseline_authority": "non_canonical_reconstruction",
        "candidate_source": dict(source),
        "uncertainty": uncertainty,
        "comparisons": comparisons,
        "summary": {
            "match": sum(x["result"] == "MATCH" for x in comparisons),
            "conflict": sum(x["result"] == "CONFLICT" for x in comparisons),
            "new_evidence": sum(x["result"] == "NEW_EVIDENCE" for x in comparisons),
        },
        "promotion": {
            "automatic": False,
            "canonical": False,
            "status_changed": False,
            "baseline_mutated": False,
            "requires_human_reconciliation": True,
        },
    }


def reconcile_sources(registry: dict[str, Any], candidates: list[dict[str, Any]]) -> dict[str, Any]:
    """Compare >=2 independently located candidates without choosing a winner.

    This composes the existing single-candidate reconciler. It adds no ledger,
    authority, source fetching, ranking, or automatic promotion.
    """
    if not isinstance(candidates, list) or len(candidates) < 2:
        raise ValueError("at least two source candidates are required")
    reconciled = [reconcile(registry, item) for item in candidates]
    cycle_ids = {item["cycle_id"] for item in reconciled}
    if len(cycle_ids) != 1:
        raise ValueError("all source candidates must target the same cycle")
    source_keys = [
        (
            item["candidate_source"]["repository"],
            item["candidate_source"]["ref"],
            item["candidate_source"]["path"],
            item["candidate_source"]["blob_sha"],
        )
        for item in reconciled
    ]
    if len(set(source_keys)) != len(source_keys):
        raise ValueError("source candidates must have distinct provenance locators")

    observations: dict[str, list[dict[str, Any]]] = {}
    for candidate_index, candidate in enumerate(candidates):
        for field, value in sorted(candidate["fields"].items()):
            observations.setdefault(field, []).append({
                "candidate_index": candidate_index,
                "source": dict(candidate["source"]),
                "value": value,
                "uncertainty": candidate.get(
                    "uncertainty",
                    {"status": "UNKNOWN", "reason": "source supplied no uncertainty assessment"},
                ),
            })

    comparisons = []
    for field, items in sorted(observations.items()):
        if len(items) < 2:
            continue
        distinct_values = []
        for item in items:
            if item["value"] not in distinct_values:
                distinct_values.append(item["value"])
        comparisons.append({
            "field": field,
            "result": "CROSS_SOURCE_CONFLICT" if len(distinct_values) > 1 else "CROSS_SOURCE_AGREEMENT",
            "observations": items,
            "distinct_value_count": len(distinct_values),
        })

    conflicts = [item for item in comparisons if item["result"] == "CROSS_SOURCE_CONFLICT"]
    return {
        "schema": "aaps.multi-source-candidate-reconciliation",
        "schema_version": "0.1.0",
        "cycle_id": reconciled[0]["cycle_id"],
        "candidate_count": len(reconciled),
        "source_reconciliations": reconciled,
        "cross_source_comparisons": comparisons,
        "summary": {
            "cross_source_conflicts": len(conflicts),
            "cross_source_agreements": sum(
                item["result"] == "CROSS_SOURCE_AGREEMENT" for item in comparisons
            ),
        },
        "epistemic_status": "CONFLICTS_PRESERVED" if conflicts else "NO_CROSS_SOURCE_CONFLICT_OBSERVED",
        "decision": {
            "winner": None,
            "source_precedence_applied": False,
            "values_collapsed": False,
            "automatic_promotion": False,
            "canonical": False,
            "baseline_mutated": False,
            "requires_human_reconciliation": True,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, required=True)
    parser.add_argument(
        "--candidate", type=Path, nargs="+", required=True,
        help="One candidate, or 2+ candidates for conflict-preserving comparison",
    )
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        registry = json.loads(args.registry.read_text(encoding="utf-8"))
        candidates = [
            json.loads(path.read_text(encoding="utf-8"))
            for path in args.candidate
        ]
        if len(candidates) == 1:
            result = reconcile(registry, candidates[0])
        else:
            result = reconcile_sources(registry, candidates)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"INVALID: {exc}", file=sys.stderr)
        return 2
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
