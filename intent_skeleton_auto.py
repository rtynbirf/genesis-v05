"""Auto-gate intent skeleton builder for CORE e2e (G01–G14)."""
from __future__ import annotations
from typing import Any

from process_registry import GATE_DECISIONS, RegistryError


def build_intent_skeleton(
    registry,
    process_ids: list[str],
    intent_id: str = "plan-1",
    *,
    auto_gates: bool = True,
    gate_decision: str = "APPROVED",
) -> dict[str, Any]:
    """When auto_gates=True, insert GATE.* after the last owner of each gate."""
    registry.validate_plan(process_ids)
    if gate_decision not in GATE_DECISIONS:
        raise RegistryError(f"invalid gate_decision: {gate_decision}")

    last_for: dict[str, str] = {}
    tasks: list[dict[str, Any]] = []
    emitted_gates: set[str] = set()

    gate_owners: dict[str, list[str]] = {}
    for pid in process_ids:
        g = registry.processes[pid].gate
        if g:
            gate_owners.setdefault(g, []).append(pid)

    def _proc_depends(proc) -> list[str]:
        deps: list[str] = []
        for d in proc.depends_on:
            gate_or_self = last_for.get(d, d)
            deps.append(gate_or_self)
            if gate_or_self != d:
                deps.append(d)
        seen: set[str] = set()
        out: list[str] = []
        for x in deps:
            if x not in seen:
                seen.add(x)
                out.append(x)
        return out

    def _make_process_task(pid: str, proc, depends: list[str]) -> dict[str, Any]:
        if pid == "DEV.charter":
            return {
                "task_id": pid,
                "capability": "core.charter",
                "depends_on": depends,
                "inputs": {
                    "title": "CORE charter",
                    "objective": "executable CORE plan",
                    "audience": "internal",
                    "format": "pipeline",
                },
                "acceptance": {"type": "object", "required_keys": ["kind", "title"]},
            }
        if pid == "DEV.story":
            return {
                "task_id": pid,
                "capability": "core.story",
                "depends_on": depends,
                "inputs": {
                    "logline": "CORE vertical slice demonstrates Intent to Artifact",
                    "theme": "provable production",
                    "audience": "internal",
                    "beats": [
                        "Charter defines scope",
                        "Story defines narrative spine",
                        "Gates bind evidence",
                    ],
                },
                "acceptance": {
                    "type": "object",
                    "required_keys": ["kind", "logline", "beats"],
                },
            }
        if pid == "PRE.storyboard":
            return {
                "task_id": pid,
                "capability": "core.storyboard",
                "depends_on": depends,
                "inputs": {},
                "acceptance": {
                    "type": "object",
                    "required_keys": ["kind", "panels", "panel_count"],
                },
            }
        if pid == "PRE.animatic":
            return {
                "task_id": pid,
                "capability": "core.animatic",
                "depends_on": depends,
                "inputs": {"seconds_per_panel": 2.0},
                "acceptance": {
                    "type": "object",
                    "required_keys": ["kind", "frames", "duration_s"],
                },
            }
        if pid == "POST.master":
            return {
                "task_id": pid,
                "capability": "core.master",
                "depends_on": depends,
                "inputs": {"title": "CORE master"},
                "acceptance": {
                    "type": "object",
                    "required_keys": ["kind", "upstream"],
                },
            }
        if pid == "QC.report":
            return {
                "task_id": pid,
                "capability": "core.qc_report",
                "depends_on": depends,
                "inputs": {},
                "acceptance": {
                    "type": "object",
                    "required_keys": ["kind", "overall", "results"],
                },
            }
        return {
            "task_id": pid,
            "capability": "core.emit",
            "depends_on": depends,
            "inputs": {
                "value": {
                    "process_id": pid,
                    "stage": proc.stage,
                    "name": proc.name,
                    "outputs": list(proc.outputs),
                    "gate": proc.gate,
                    "status": "PLACEHOLDER",
                }
            },
            "acceptance": {
                "type": "object",
                "required_keys": ["process_id", "outputs"],
            },
        }

    for pid in process_ids:
        proc = registry.processes[pid]
        depends = _proc_depends(proc)
        task = _make_process_task(pid, proc, depends)
        tasks.append(task)
        last_for[pid] = pid

        if (
            auto_gates
            and proc.gate
            and proc.gate not in emitted_gates
            and gate_owners.get(proc.gate, [])[-1] == pid
        ):
            gate = registry.gates[proc.gate]
            owners = gate_owners[proc.gate]
            evidence_map: dict[str, str] = {}
            for owner_pid in owners:
                oproc = registry.processes[owner_pid]
                for out in oproc.outputs:
                    evidence_map[out] = last_for.get(owner_pid, owner_pid)
            for ev in gate.evidence:
                if ev not in evidence_map:
                    evidence_map[ev] = last_for.get(owners[-1], owners[-1])

            gate_task_id = f"GATE.{proc.gate}"
            required_evidence = (
                list(evidence_map.keys()) if gate_decision == "APPROVED" else []
            )
            gate_task = {
                "task_id": gate_task_id,
                "capability": "core.gate_decide",
                "depends_on": [last_for.get(o, o) for o in owners],
                "inputs": {
                    "gate_id": proc.gate,
                    "decision": gate_decision,
                    "evidence_map": evidence_map,
                    "required_evidence": required_evidence,
                    "notes": f"auto gate for {', '.join(owners)}",
                    "decided_by": "intent_skeleton",
                },
                "acceptance": {
                    "type": "object",
                    "required_keys": ["kind", "gate_id", "decision"],
                },
            }
            tasks.append(gate_task)
            emitted_gates.add(proc.gate)
            for o in owners:
                last_for[o] = gate_task_id

    final_pid = process_ids[-1]
    required = [last_for.get(final_pid, final_pid)]

    return {
        "schema": "genesis.intent.v1",
        "intent_id": intent_id,
        "objective": f"CORE plan: {', '.join(process_ids)}",
        "required_outputs": required,
        "tasks": tasks,
    }
