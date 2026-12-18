#!/usr/bin/env python3
"""Build a provenance-bound, fail-closed production workplan from GENESIS manifests.

This creates an actionable queue proposal. It never edits GENESIS, approves gates,
runs DCC/render/audio jobs, or converts a proposed task into execution authority.
"""
from __future__ import annotations
import argparse, hashlib, json, sys
from pathlib import Path
from typing import Any

GATES = tuple(f"G{i}" for i in range(8))
VALID = {"PASS", "FAIL", "BLOCKED", "NOT_STARTED"}

def load_json(path: Path) -> tuple[dict[str, Any], str]:
    raw = path.read_bytes()
    value = json.loads(raw)
    if not isinstance(value, dict):
        raise ValueError(f"{path}: root must be object")
    return value, hashlib.sha256(raw).hexdigest()

def build_workplan(pipeline_path: Path, release_path: Path, product_id: str) -> dict[str, Any]:
    pipeline, pipeline_sha = load_json(pipeline_path)
    release, release_sha = load_json(release_path)
    if pipeline.get("schema") != "genesis-production-pipeline":
        raise ValueError("unsupported GENESIS production pipeline schema")
    product = pipeline.get("products", {}).get(product_id)
    if not isinstance(product, dict):
        raise ValueError(f"unknown product_id: {product_id}")
    gates = product.get("gates")
    if not isinstance(gates, dict):
        raise ValueError("product gates must be an object")
    gate_rows = []
    for gate_id in GATES:
        gate = gates.get(gate_id)
        if not isinstance(gate, dict) or gate.get("status") not in VALID:
            raise ValueError(f"{product_id}/{gate_id}: missing or invalid gate")
        evidence = gate.get("evidence", [])
        if not isinstance(evidence, list) or not all(isinstance(x, str) and x.strip() for x in evidence):
            raise ValueError(f"{product_id}/{gate_id}: invalid evidence list")
        gate_rows.append({
            "gate_id": gate_id, "source_status": gate["status"],
            "evidence_refs": evidence, "human_signoff": gate.get("signoff"),
            "source_note": gate.get("note")
        })
    approvals = release.get("approvals")
    deliverables = release.get("deliverables")
    if not isinstance(approvals, dict) or not isinstance(deliverables, dict):
        raise ValueError("release manifest requires approvals and deliverables objects")
    pending_approvals = sorted(k for k,v in approvals.items() if v not in ("approved", "PASS", "accepted"))
    unknown_approvals = sorted(k for k,v in approvals.items() if not isinstance(v, str))
    if unknown_approvals:
        raise ValueError(f"approval values must be strings: {unknown_approvals}")
    pending_gates = [g["gate_id"] for g in gate_rows if g["source_status"] != "PASS"]
    next_gate = next((g for g in gate_rows if g["source_status"] != "PASS"), None)
    if next_gate is None:
        next_gate_id = "G7"
        stage_status = "READY_FOR_RELEASE_REVIEW"
    else:
        next_gate_id = next_gate["gate_id"]
        stage_status = "BLOCKED" if next_gate["source_status"] in ("BLOCKED", "NOT_STARTED") else "INVESTIGATE_FAILURE"
    tasks = []
    for approval in pending_approvals:
        tasks.append({
            "task_id": f"approval:{product_id}:{approval}",
            "kind": "human_approval",
            "owner": "human_reviewer",
            "status": "WAITING_FOR_HUMAN",
            "approval_key": approval,
            "automatic_execution": False
        })
    for name, state in sorted(deliverables.items()):
        if state not in ("created", "accepted", "released"):
            tasks.append({
                "task_id": f"deliverable:{product_id}:{name}",
                "kind": "production_deliverable",
                "owner": "GENESIS production owner",
                "status": "NOT_CREATED" if state in ("not_created", None) else "VERIFY_SOURCE_STATE",
                "declared_source_state": state,
                "automatic_execution": False
            })
    blockers = []
    if pending_approvals:
        blockers.append({"type":"human_approvals_pending","items":pending_approvals})
    if pending_gates:
        blockers.append({"type":"source_gates_not_pass","items":pending_gates})
    return {
        "schema":"aaps.genesis-production-workplan",
        "schema_version":"0.1.0",
        "mode":"planning_only",
        "product":{"id":product_id,"title":product.get("title")},
        "source":{
            "pipeline_sha256":pipeline_sha,
            "release_manifest_sha256":release_sha,
            "pipeline_path":pipeline_path.as_posix(),
            "release_manifest_path":release_path.as_posix()
        },
        "source_gate_snapshot":gate_rows,
        "next_stage":{"gate_id":next_gate_id,"status":stage_status},
        "pending_approvals":pending_approvals,
        "pending_gates":pending_gates,
        "tasks":tasks,
        "blockers":blockers,
        "authority":{
            "source_gate_verdicts_unchanged":True,
            "human_approval_not_inferred":True,
            "no_execution_authority":True,
            "no_source_mutation":True
        }
    }

def main() -> int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pipeline",type=Path,required=True)
    p.add_argument("--release-manifest",type=Path,required=True)
    p.add_argument("--product-id",required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    try: result=build_workplan(a.pipeline,a.release_manifest,a.product_id)
    except (OSError,json.JSONDecodeError,ValueError) as e:
        print(f"ERROR: {e}",file=sys.stderr); return 2
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"product":result["product"],"next_stage":result["next_stage"],
      "pending_approvals":result["pending_approvals"],"pending_gates":result["pending_gates"],
      "task_count":len(result["tasks"])},ensure_ascii=False,sort_keys=True))
    return 0

if __name__=="__main__": raise SystemExit(main())
