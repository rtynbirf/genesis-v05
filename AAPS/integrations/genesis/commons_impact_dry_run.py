"""Read-only GENESIS snapshot -> COMMONS planning bridge.

The bridge independently checks planning-input state and edges against the
GENESIS snapshot and gate contract before asking COMMONS for dependency order.
It never schedules durations or executes production.
"""
from __future__ import annotations
import argparse, hashlib, json, sys
from pathlib import Path
from typing import Any
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from commons_taskgraph_adapter import build_task_graph

GATES = tuple(f"G{i}" for i in range(8))
VALID_STATUSES = {"PASS", "FAIL", "BLOCKED", "NOT_STARTED"}


def build_plan(
    snapshot_path: Path,
    input_path: Path,
    gate_contract_path: Path,
    *,
    gate_contract_ref: str,
    taskgraph_module=None,
) -> dict[str, Any]:
    snapshot_path, input_path = snapshot_path.resolve(), input_path.resolve()
    gate_contract_path = gate_contract_path.resolve()
    snapshot_raw = snapshot_path.read_bytes()
    input_raw = input_path.read_bytes()
    contract_raw = gate_contract_path.read_bytes()
    snapshot = json.loads(snapshot_raw)
    payload = json.loads(input_raw)
    contract = contract_raw.decode("utf-8")

    if snapshot.get("schema") != "aaps.genesis-integration-snapshot" or snapshot.get("mode") != "read_only":
        raise ValueError("unsupported or non-read-only GENESIS snapshot")
    if payload.get("schema") != "aaps.genesis-planning-input" or payload.get("schema_version") != "0.1.0":
        raise ValueError("unsupported planning input schema")
    if payload.get("mode") != "read_only_proposal":
        raise ValueError("planning input must be a read-only proposal")
    snapshot_sha = hashlib.sha256(snapshot_raw).hexdigest()
    source = payload.get("source")
    if not isinstance(source, dict) or source.get("snapshot_sha256") != snapshot_sha:
        raise ValueError("planning input does not reference this exact snapshot")
    manifest_sha = snapshot.get("source", {}).get("manifest_sha256")
    if source.get("manifest_sha256") != manifest_sha:
        raise ValueError("planning input manifest fingerprint mismatch")
    if source.get("gate_contract_path") != gate_contract_ref:
        raise ValueError("planning input gate contract path does not match the supplied source")
    if source.get("manifest_path") != snapshot.get("source", {}).get("manifest_path"):
        raise ValueError("planning input manifest path differs from the snapshot")
    if source.get("genesis_source_ref") != snapshot.get("source", {}).get("ref"):
        raise ValueError("planning input GENESIS source ref differs from the snapshot")
    if source.get("gate_contract_sha256") != hashlib.sha256(contract_raw).hexdigest():
        raise ValueError("planning input does not reference this exact gate contract")
    if "Порядок ворот последовательный" not in contract:
        raise ValueError("gate contract does not establish sequential G0-G7 order")

    product_id = payload.get("product_id")
    if not isinstance(product_id, str) or not product_id.strip():
        raise ValueError("product_id must be a non-empty string")
    products = snapshot.get("observation", {}).get("products")
    if not isinstance(products, list):
        raise ValueError("snapshot observation products are missing")
    product_matches = [p for p in products if isinstance(p, dict) and p.get("product_id") == product_id]
    if len(product_matches) != 1:
        raise ValueError(f"snapshot must contain exactly one product {product_id!r}")
    gates = product_matches[0].get("gates")
    if not isinstance(gates, list) or [g.get("gate_id") for g in gates if isinstance(g, dict)] != list(GATES):
        raise ValueError(f"snapshot product {product_id}: expected ordered G0-G7 gate records")

    expected_ids = [f"{product_id}/{gate_id}" for gate_id in GATES]
    expected_states = {
        f"{product_id}/{gate['gate_id']}": gate.get("status")
        for gate in gates
    }
    if any(not isinstance(status, str) or status not in VALID_STATUSES for status in expected_states.values()):
        raise ValueError("snapshot contains unsupported source gate status")

    graph_payload = payload.get("graph")
    if not isinstance(graph_payload, dict):
        raise ValueError("graph must be an object")
    tasks = graph_payload.get("tasks")
    dependencies = graph_payload.get("dependencies")
    if not isinstance(tasks, list) or [t.get("id") for t in tasks if isinstance(t, dict)] != expected_ids:
        raise ValueError("planning graph tasks do not match the exact snapshot product gates")
    expected_edges = [
        {"from": expected_ids[i], "to": expected_ids[i + 1]}
        for i in range(len(expected_ids) - 1)
    ]
    if dependencies != expected_edges:
        raise ValueError("planning graph dependencies do not match sequential GENESIS gate contract")

    states = payload.get("task_states")
    if not isinstance(states, list):
        raise ValueError("task_states must be a list")
    supplied_states = {}
    for item in states:
        if not isinstance(item, dict):
            raise ValueError("task_states entries must be objects")
        task_id, status = item.get("task_id"), item.get("source_status")
        if not isinstance(task_id, str) or task_id not in expected_states or task_id in supplied_states:
            raise ValueError("task_states must map each snapshot gate exactly once")
        if not isinstance(status, str) or status not in VALID_STATUSES:
            raise ValueError(f"{task_id}: unsupported source status {status!r}")
        supplied_states[task_id] = status
    if supplied_states != expected_states:
        raise ValueError("planning input gate states differ from the source GENESIS snapshot")

    graph, order = build_task_graph(graph_payload, taskgraph_module=taskgraph_module)
    if order != expected_ids:
        raise ValueError("COMMONS topological order differs from the canonical GENESIS gate sequence")

    return {
        "schema": "aaps.commons-impact-dry-run",
        "schema_version": "0.2.0",
        "mode": "read_only_proposal",
        "source": {
            "snapshot_sha256": snapshot_sha,
            "manifest_sha256": manifest_sha,
            "planning_input_sha256": hashlib.sha256(input_raw).hexdigest(),
            "gate_contract_sha256": hashlib.sha256(contract_raw).hexdigest(),
            "gate_contract_path": source.get("gate_contract_path"),
            "genesis_source_ref": snapshot["source"]["ref"],
        },
        "planning": {
            "product_id": product_id,
            "task_count": len(expected_ids),
            "dependency_count": len(expected_edges),
            "topological_order": order,
            "source_task_states": [
                {"task_id": task_id, "source_status": expected_states[task_id]}
                for task_id in order
            ],
            "scheduling_enabled": False,
            "critical_path": None,
            "duration_policy": "unknown; no durations supplied or inferred",
        },
        "authority": {
            "genesis_gate_verdicts_unchanged": True,
            "source_statuses_verified_against_snapshot": True,
            "dependencies_verified_against_gate_contract": True,
            "no_task_execution": True,
            "no_source_mutation": True,
            "human_approval_not_inferred": True,
        },
    }


def main() -> int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("snapshot",type=Path); p.add_argument("planning_input",type=Path)
    p.add_argument("gate_contract",type=Path)
    p.add_argument("--gate-contract-ref",required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    try: result=build_plan(a.snapshot,a.planning_input,a.gate_contract,gate_contract_ref=a.gate_contract_ref)
    except (OSError,UnicodeDecodeError,json.JSONDecodeError,ValueError) as e:
        print(f"ERROR: {e}",file=sys.stderr); return 2
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result["planning"],ensure_ascii=False,sort_keys=True))
    return 0

if __name__=="__main__": raise SystemExit(main())
