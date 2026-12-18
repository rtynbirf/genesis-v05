"""Read-only GENESIS snapshot -> COMMONS planning bridge.

The planner accepts only an explicit AAPS planning envelope. It never infers
production dependencies from gate order/status and never executes a task.
"""
from __future__ import annotations
import argparse, hashlib, json, sys
from pathlib import Path
from typing import Any
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from commons_taskgraph_adapter import build_task_graph


def build_plan(snapshot_path: Path, input_path: Path, *, taskgraph_module=None) -> dict[str, Any]:
    snapshot_path, input_path = snapshot_path.resolve(), input_path.resolve()
    snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    payload = json.loads(input_path.read_text(encoding="utf-8"))
    if snapshot.get("schema") != "aaps.genesis-integration-snapshot" or snapshot.get("mode") != "read_only":
        raise ValueError("unsupported or non-read-only GENESIS snapshot")
    if payload.get("schema") != "aaps.genesis-planning-input" or payload.get("schema_version") != "0.1.0":
        raise ValueError("unsupported planning input schema")
    snapshot_sha = hashlib.sha256(snapshot_path.read_bytes()).hexdigest()
    if payload.get("source", {}).get("snapshot_sha256") != snapshot_sha:
        raise ValueError("planning input does not reference this exact snapshot")
    if payload.get("source", {}).get("manifest_sha256") != snapshot.get("source", {}).get("manifest_sha256"):
        raise ValueError("planning input manifest fingerprint mismatch")
    graph, order = build_task_graph(payload.get("graph"), taskgraph_module=taskgraph_module)
    return {
        "schema": "aaps.commons-impact-dry-run",
        "schema_version": "0.1.0",
        "mode": "read_only_proposal",
        "source": {
            "snapshot_sha256": snapshot_sha,
            "manifest_sha256": snapshot["source"]["manifest_sha256"],
            "planning_input_sha256": hashlib.sha256(input_path.read_bytes()).hexdigest(),
            "genesis_source_ref": snapshot["source"]["ref"],
        },
        "planning": {
            "task_count": len(payload["graph"]["tasks"]),
            "dependency_count": len(payload["graph"]["dependencies"]),
            "topological_order": order,
            "critical_path": graph.makespan()[1] if hasattr(graph, "makespan") else None,
        },
        "authority": {
            "genesis_gate_verdicts_unchanged": True,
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
