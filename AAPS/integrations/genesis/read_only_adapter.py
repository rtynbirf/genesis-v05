"""Read-only adapter from the GENESIS production pipeline to AAPS.

This module deliberately does not modify GENESIS files, evaluate approvals,
or trigger production actions. It normalizes the existing pipeline manifest
into a versioned AAPS observation document.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

SCHEMA = "aaps.genesis-observation"
SCHEMA_VERSION = "0.1.0"
GATES = ("G0", "G1", "G2", "G3", "G4", "G5", "G6", "G7")
VALID_STATUSES = {"PASS", "FAIL", "BLOCKED", "NOT_STARTED"}


class AdapterError(ValueError):
    """Raised when the source manifest violates the adapter contract."""


def normalize_pipeline(data: dict[str, Any], *, source_ref: str) -> dict[str, Any]:
    """Convert GENESIS products/gates into an immutable observation snapshot."""
    if not isinstance(data, dict):
        raise AdapterError("pipeline root must be an object")
    if data.get("schema") != "genesis-production-pipeline":
        raise AdapterError("unsupported source schema")
    products = data.get("products")
    if not isinstance(products, dict) or not products:
        raise AdapterError("products must be a non-empty object")

    normalized_products: list[dict[str, Any]] = []
    for product_id in sorted(products):
        product = products[product_id]
        if not isinstance(product, dict):
            raise AdapterError(f"{product_id}: product must be an object")
        gates = product.get("gates")
        if not isinstance(gates, dict):
            raise AdapterError(f"{product_id}: gates must be an object")

        normalized_gates = []
        for gate_id in GATES:
            gate = gates.get(gate_id)
            if not isinstance(gate, dict):
                raise AdapterError(f"{product_id}/{gate_id}: missing gate object")
            status = gate.get("status")
            if status not in VALID_STATUSES:
                raise AdapterError(f"{product_id}/{gate_id}: invalid status {status!r}")
            evidence = gate.get("evidence", [])
            if not isinstance(evidence, list) or not all(
                isinstance(item, str) and item.strip() for item in evidence
            ):
                raise AdapterError(f"{product_id}/{gate_id}: evidence must be string paths")
            signoff = gate.get("signoff")
            if signoff is not None and not isinstance(signoff, str):
                raise AdapterError(f"{product_id}/{gate_id}: signoff must be string or null")

            normalized_gates.append({
                "gate_id": gate_id,
                "status": status,
                "date": gate.get("date"),
                "reported_by": gate.get("who"),
                "evidence_refs": list(evidence),
                "human_signoff": signoff,
                "note": gate.get("note"),
            })

        normalized_products.append({
            "product_id": product_id,
            "title": product.get("title"),
            "tz_code": product.get("tz_code"),
            "gates": normalized_gates,
        })

    return {
        "schema": SCHEMA,
        "schema_version": SCHEMA_VERSION,
        "observation_mode": "read_only",
        "source": {
            "schema": data["schema"],
            "version": data.get("version"),
            "updated": data.get("updated"),
            "channel": data.get("channel"),
            "source_artifacts": {
                "tz": data.get("tz"),
                "roadmap": data.get("roadmap"),
                "gates_doc": data.get("gates_doc"),
                "validator": data.get("validator"),
                "rules": list(data.get("rules", [])),
            },
            "ref": source_ref,
        },
        "products": normalized_products,
        "policy": {
            "source_status_is_not_aaps_approval": True,
            "pass_does_not_imply_human_signoff": True,
            "evidence_paths_are_references_not_verified_files": True,
            "no_source_mutations_performed": True,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pipeline", type=Path, help="Path to GENESIS PRODUCTION_PIPELINE.json")
    parser.add_argument("--source-ref", default="working-tree", help="Commit SHA or source locator")
    parser.add_argument("--output", type=Path, help="Output JSON path; stdout if omitted")
    args = parser.parse_args()

    try:
        data = json.loads(args.pipeline.read_text(encoding="utf-8"))
        result = normalize_pipeline(data, source_ref=args.source_ref)
    except (OSError, json.JSONDecodeError, AdapterError) as exc:
        parser.exit(2, f"adapter error: {exc}\n")

    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
