"""Build a provenance-bound, read-only planning envelope from one GENESIS product.

The only dependency edges emitted here are the sequential G0-G7 order stated by
the supplied GENESIS gate contract. No task is executed and no duration is guessed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

GATES = tuple(f"G{i}" for i in range(8))
VALID_STATUSES = {"PASS", "FAIL", "BLOCKED", "NOT_STARTED"}


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build_input(
    snapshot_path: Path,
    manifest_path: Path,
    gate_contract_path: Path,
    *,
    product_id: str,
    gate_contract_ref: str | None = None,
) -> dict[str, Any]:
    snapshot_path = snapshot_path.resolve()
    manifest_path = manifest_path.resolve()
    gate_contract_path = gate_contract_path.resolve()

    snapshot_raw = snapshot_path.read_bytes()
    manifest_raw = manifest_path.read_bytes()
    contract_raw = gate_contract_path.read_bytes()
    snapshot = json.loads(snapshot_raw)
    manifest = json.loads(manifest_raw)
    contract = contract_raw.decode("utf-8")

    if snapshot.get("schema") != "aaps.genesis-integration-snapshot" or snapshot.get("mode") != "read_only":
        raise ValueError("snapshot must be a read-only GENESIS integration snapshot")
    manifest_sha = _sha256(manifest_raw)
    if snapshot.get("source", {}).get("manifest_sha256") != manifest_sha:
        raise ValueError("snapshot does not reference the exact supplied GENESIS manifest")
    if manifest.get("schema") != "genesis-production-pipeline":
        raise ValueError("unsupported GENESIS production manifest")
    if "Порядок ворот последовательный" not in contract:
        raise ValueError("GENESIS gate contract does not explicitly establish sequential G0-G7 order")

    products = manifest.get("products")
    if not isinstance(products, dict) or product_id not in products:
        raise ValueError(f"unknown GENESIS product: {product_id}")
    product = products[product_id]
    gates = product.get("gates") if isinstance(product, dict) else None
    if not isinstance(gates, dict) or set(gates) != set(GATES):
        raise ValueError(f"{product_id}: expected exactly G0-G7")
    states = []
    for gate_id in GATES:
        gate = gates[gate_id]
        status = gate.get("status") if isinstance(gate, dict) else None
        if not isinstance(status, str) or status not in VALID_STATUSES:
            raise ValueError(f"{product_id}/{gate_id}: unsupported source status {status!r}")
        states.append({"task_id": f"{product_id}/{gate_id}", "source_status": status})

    tasks = [{"id": item["task_id"]} for item in states]
    dependencies = [
        {"from": f"{product_id}/{GATES[i]}", "to": f"{product_id}/{GATES[i + 1]}"}
        for i in range(len(GATES) - 1)
    ]
    return {
        "schema": "aaps.genesis-planning-input",
        "schema_version": "0.1.0",
        "mode": "read_only_proposal",
        "source": {
            "snapshot_sha256": _sha256(snapshot_raw),
            "manifest_sha256": manifest_sha,
            "manifest_path": snapshot["source"]["manifest_path"],
            "gate_contract_path": gate_contract_ref or gate_contract_path.name,
            "gate_contract_sha256": _sha256(contract_raw),
            "genesis_source_ref": snapshot["source"]["ref"],
        },
        "product_id": product_id,
        "task_states": states,
        "graph": {
            "schema_version": "aaps.commons-taskgraph.v1",
            "tasks": tasks,
            "dependencies": dependencies,
        },
        "authority": {
            "edges_derived_only_from_explicit_sequential_gate_contract": True,
            "source_gate_statuses_preserved_not_reclassified": True,
            "no_durations_invented": True,
            "no_task_execution": True,
            "no_source_mutation": True,
            "human_signoff_not_inferred": True,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("gate_contract", type=Path)
    parser.add_argument("--product-id", required=True)
    parser.add_argument("--gate-contract-ref")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = build_input(
            args.snapshot, args.manifest, args.gate_contract,
            product_id=args.product_id, gate_contract_ref=args.gate_contract_ref,
        )
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        parser.exit(2, f"planning input error: {exc}\n")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"product_id": result["product_id"], "tasks": len(result["graph"]["tasks"]),
                      "dependencies": len(result["graph"]["dependencies"])}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
