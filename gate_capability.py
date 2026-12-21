"""Capability: formal production gate decision with evidence hashes."""
from __future__ import annotations

from typing import Any

from process_registry import (
    GATE_DECISIONS,
    RegistryError,
    assert_evidence_present,
    make_gate_decision,
)


def gate_decide(inputs: dict[str, Any], parents: dict[str, Any]) -> Any:
    """Record a formal gate decision with optional evidence from parent artifacts."""
    from intent_runtime import ContractError

    gate_id = inputs.get("gate_id")
    decision = inputs.get("decision")
    if not gate_id or not decision:
        raise ContractError("gate_decide requires inputs.gate_id and inputs.decision")
    if decision not in GATE_DECISIONS:
        raise ContractError(f"invalid gate decision: {decision}")
    evidence: dict[str, str] = {}
    for logical, task_id in dict(inputs.get("evidence_map", {})).items():
        if task_id not in parents:
            raise ContractError(f"evidence parent missing: {task_id}")
        evidence[str(logical)] = parents[task_id].content_hash
    for logical, digest in dict(inputs.get("evidence_hashes", {})).items():
        evidence[str(logical)] = str(digest)
    # Optional fail-closed consistency contract: the intent may require that
    # listed qc_report parents actually carry overall=PASS before this gate
    # decision is recordable. A contradictory intent fails closed here.
    for task_id in list(inputs.get("require_qc_pass", [])):
        art = parents.get(str(task_id))
        if art is None:
            raise ContractError(f"require_qc_pass parent missing: {task_id}")
        content = art.content
        if not isinstance(content, dict) or content.get("kind") != "qc_report":
            raise ContractError(f"require_qc_pass parent is not a qc_report: {task_id}")
        if content.get("overall") != "PASS":
            raise ContractError(
                f"gate {gate_id} blocked: qc_report {task_id} overall={content.get('overall')!r}"
            )
    record = make_gate_decision(
        str(gate_id),
        str(decision),
        evidence_hashes=evidence,
        notes=str(inputs.get("notes", "")),
        decided_by=str(inputs.get("decided_by", "runtime")),
    )
    required = list(inputs.get("required_evidence", []))
    try:
        assert_evidence_present(record, required)
    except RegistryError as exc:
        raise ContractError(str(exc)) from exc
    return record
