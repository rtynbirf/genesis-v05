#!/usr/bin/env python3
"""Build a dependency-aware production readiness plan from GENESIS' source-owned gates.

This is an integration adapter, not a second production state owner. It never
changes PRODUCTION_PIPELINE.json, invents PASS, assigns durations, dispatches
work, or turns a technical PASS into human approval.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

GATES = ("G0", "G1", "G2", "G3", "G4", "G5", "G6", "G7")
VALID = {"PASS", "FAIL", "BLOCKED", "NOT_STARTED"}
SCHEMA = "genesis.production-readiness-plan"
VERSION = "0.1.0"


class ContractError(ValueError):
    pass


def build_plan(manifest: dict[str, Any], *, manifest_sha256: str) -> dict[str, Any]:
    if manifest.get("schema") != "genesis-production-pipeline":
        raise ContractError("unsupported GENESIS pipeline schema")
    products = manifest.get("products")
    if not isinstance(products, dict) or not products:
        raise ContractError("products must be a non-empty object")
    if len(manifest_sha256) != 64:
        raise ContractError("manifest_sha256 must be a SHA-256 hex digest")

    result_products = []
    for product_id, product in sorted(products.items()):
        gates = product.get("gates")
        if not isinstance(gates, dict):
            raise ContractError(f"{product_id}: gates must be an object")
        unknown = set(gates) - set(GATES)
        if unknown:
            raise ContractError(f"{product_id}: unknown gates {sorted(unknown)}")
        rows = []
        upstream_ready = True
        for index, gate_id in enumerate(GATES):
            gate = gates.get(gate_id)
            if not isinstance(gate, dict):
                raise ContractError(f"{product_id}/{gate_id}: missing gate")
            status = gate.get("status")
            if status not in VALID:
                raise ContractError(f"{product_id}/{gate_id}: invalid status {status!r}")
            evidence = gate.get("evidence", [])
            if not isinstance(evidence, list) or not all(isinstance(x, str) and x.strip() for x in evidence):
                raise ContractError(f"{product_id}/{gate_id}: invalid evidence references")
            signoff = gate.get("signoff")
            if signoff is not None and (not isinstance(signoff, str) or not signoff.strip()):
                raise ContractError(f"{product_id}/{gate_id}: signoff must be non-empty text or null")

            if status == "PASS" and not evidence:
                raise ContractError(f"{product_id}/{gate_id}: PASS without evidence reference")
            dependencies = list(GATES[:index])
            prerequisites_pass = all(gates[d]["status"] == "PASS" for d in dependencies)
            if status == "PASS" and not prerequisites_pass:
                raise ContractError(f"{product_id}/{gate_id}: PASS bypasses upstream gate dependency")
            elif status == "PASS":
                readiness = "TECHNICAL_GATE_PASSED"
            elif not prerequisites_pass:
                readiness = "BLOCKED_BY_UPSTREAM_GATES"
            elif status == "BLOCKED":
                readiness = "BLOCKED"
            elif status == "FAIL":
                readiness = "REPAIR_REQUIRED"
            else:
                readiness = "READY_FOR_GATE_WORK"

            rows.append({
                "gate_id": gate_id,
                "source_status": status,
                "readiness": readiness,
                "depends_on": dependencies,
                "evidence_refs": list(evidence),
                "human_signoff_recorded": signoff is not None,
                "stage_handoff_ready": status == "PASS" and signoff is not None,
                "human_signoff_value": signoff,
                "reported_by": gate.get("who"),
                "reported_date": gate.get("date"),
                "note": gate.get("note"),
                "execution_authorized": False,
                "duration": None,
            })
        result_products.append({
            "product_id": product_id,
            "title": product.get("title"),
            "gates": rows,
            "release_eligible": all(g["source_status"] == "PASS" and g["human_signoff_recorded"] for g in rows),
        })

    return {
        "schema": SCHEMA,
        "schema_version": VERSION,
        "mode": "derived_readiness_only",
        "source": {
            "schema": manifest["schema"],
            "version": manifest.get("version"),
            "updated": manifest.get("updated"),
            "manifest_sha256": manifest_sha256,
        },
        "policy": {
            "genesis_remains_source_of_truth": True,
            "source_gate_statuses_are_not_modified": True,
            "technical_pass_is_not_human_signoff": True,
            "release_requires_all_gate_passes_and_recorded_signoffs": True,
            "stage_handoff_requires_pass_and_signoff": True,
            "missing_signoff_is_never_inferred": True,
            "unknown_duration_is_not_estimated": True,
            "no_work_is_dispatched": True,
            "no_production_or_release_authority": True,
        },
        "products": result_products,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw = args.manifest.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    try:
        plan = build_plan(json.loads(raw), manifest_sha256=digest)
    except (json.JSONDecodeError, ContractError) as exc:
        parser.exit(2, f"production readiness error: {exc}\n")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "products": len(plan["products"]),
        "gate_records": sum(len(p["gates"]) for p in plan["products"]),
        "release_eligible": [p["product_id"] for p in plan["products"] if p["release_eligible"]],
        "plan": str(args.output),
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
