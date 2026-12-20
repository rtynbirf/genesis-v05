"""Read-only GENESIS snapshot -> COMMONS planning bridge.

The bridge consumes only a provenance-bound explicit planning envelope. It
computes dependency order, never schedules durations or executes production.
"""
from __future__ import annotations
import argparse, hashlib, json, sys
from pathlib import Path
from typing import Any
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from commons_taskgraph_adapter import build_task_graph

VALID_STATUSES = {"PASS", "FAIL", "BLOCKED", "NOT_STARTED"}


def build_plan(snapshot_path: Path, input_path: Path, *, taskgraph_module=None) -> dict[str, Any]:
    snapshot_path, input_path = snapshot_path.resolve(), input_path.resolve()
    snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    payload = json.loads(input_path.read_text(encoding="utf-8"))
    if snapshot.get("schema") != "aaps.genesis-integration-snapshot" or snapshot.get("mode") != "read_only":
        raise ValueError("unsupported or non-read-only GENESIS snapshot")
    if payload.get("schema") != "aaps.genesis-planning-input" or payload.get("schema_version") != "0.1.0":
        raise ValueError("unsupported planning input schema")
    if payload.get("mode") != "read_only_proposal":
        raise ValueError("planning input must be a read-only proposal")
    snapshot_sha = hashlib.sha256(snapshot_path.read_bytes()).hexdigest()
    if payload.get("source", {}).get("snapshot_sha256") != snapshot_sha:
        raise ValueError("planning input does not reference this exact snapshot")
    if payload.get("source", {}).get("manifest_sha256") != snapshot.get("source", {}).get("manifest_sha256"):
        raise ValueError("planning input manifest fingerprint mismatch")

    graph_payload = payload.get("graph")
    graph, order = build_task_graph(graph_payload, taskgraph_module=taskgraph_module)
    task_ids = [task.get("id") for task in graph_payload["tasks"]]
    if len(task_ids) != len(set(task_ids)):
        raise ValueError("planning task IDs must be unique")
    states = payload.get("task_states")
    if not isinstance(states, list):
        raise ValueError("task_states must be a list")
    state_by_id = {}
    for item in states:
        if not isinstance(item, dict):
            raise ValueError("task_states entries must be objects")
        task_id, status = item.get("task_id"), item.get("source_status")
        if not isinstance(task_id, str) or task_id not in task_ids or task_id in state_by_id:
            raise ValueError("task_states must map each graph task exactly once")
        if not isinstance(status, str) or status not in VALID_STATUSES:
            raise ValueError(f"{task_id}: unsupported source status {status!r}")
        state_by_id[task_id] = status
    if set(state_by_id) != set(task_ids):
        raise ValueError("task_states must cover every graph task exactly once")

    return {
        "schema": "aaps.commons-impact-dry-run",
        "schema_version": "0.2.0",
        "mode": "read_only_proposal",
        "source": {
            "snapshot_sha256": snapshot_sha,
            "manifest_sha256": snapshot["source"]["manifest_sha256"],
            "planning_input_sha256": hashlib.sha256(input_path.read_bytes()).hexdigest(),
            "genesis_source_ref": snapshot["source"]["ref"],
            "gate_contract_path": payload.get("source", {}).get("gate_contract_path"),
            "gate_contract_sha256": payload.get("source", {}).get("gate_contract_sha256"),
        },
        "planning": {
            "product_id": payload.get("product_id"),
            "task_count": len(task_ids),
            "dependency_count": len(graph_payload["dependencies"]),
            "topological_order": order,
            "source_task_states": [
                {"task_id": task_id, "source_status": state_by_id[task_id]}
                for task_id in order
            ],
            "scheduling_enabled": False,
            "critical_path": None,
            "duration_policy": "unknown; no durations supplied or inferred",
        },
        "authority": {
            "genesis_gate_verdicts_unchanged": True,
            "source_statuses_preserved_not_reclassified": True,
            "dependencies_are_explicit_input_not_inferred": True,
            "no_task_execution": True,
            "no_source_mutation": True,
            "human_approval_not_inferred": True,
        },
    }


def main() -> int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("snapshot",type=Path); p.add_argument("planning_input",type=Path)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    try: result=build_plan(a.snapshot,a.planning_input)
    except (OSError,json.JSONDecodeError,ValueError) as e:
        print(f"ERROR: {e}",file=sys.stderr); return 2
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result["planning"],ensure_ascii=False,sort_keys=True))
    return 0

if __name__=="__main__": raise SystemExit(main())
