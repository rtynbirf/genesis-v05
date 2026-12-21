"""CORE process registry: hierarchical IDs + gate contracts for Intent plans.

Bridge from the 1585 coverage catalog to executable plans.
Flat 1..1585 numbers are not primary keys.
Phase B: gate decision records gain a full fail-closed schema (B1) and plans
can wire explicit gate tasks into the CORE contour (intent_skeleton_with_gates).
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import json
import re


HEX64 = re.compile(r"^[0-9a-f]{64}$")


class RegistryError(ValueError):
    pass


@dataclass(frozen=True)
class Gate:
    id: str
    name: str
    requires: tuple[str, ...]
    evidence: tuple[str, ...]
    decision: tuple[str, ...]


@dataclass(frozen=True)
class Process:
    id: str
    stage: str
    name: str
    depends_on: tuple[str, ...]
    outputs: tuple[str, ...]
    gate: str | None
    profile: str


class ProcessRegistry:
    def __init__(self, data: dict[str, Any]):
        if data.get("schema") != "genesis.process_registry.v1":
            raise RegistryError(f"unsupported registry schema: {data.get('schema')}")
        gates: dict[str, Gate] = {}
        for gid, raw in data.get("gates", {}).items():
            gates[gid] = Gate(
                id=str(raw["id"]),
                name=str(raw["name"]),
                requires=tuple(raw.get("requires", [])),
                evidence=tuple(raw.get("evidence", [])),
                decision=tuple(raw.get("decision", ("APPROVED", "REJECTED", "NEEDS_REVISION"))),
            )
        processes: dict[str, Process] = {}
        for pid, raw in data.get("processes", {}).items():
            processes[pid] = Process(
                id=str(raw["id"]),
                stage=str(raw.get("stage", "")),
                name=str(raw.get("name", "")),
                depends_on=tuple(raw.get("depends_on", [])),
                outputs=tuple(raw.get("outputs", [])),
                gate=raw.get("gate"),
                profile=str(raw.get("profile", "CORE")),
            )
        self.profile = str(data.get("profile", "CORE"))
        self.gates = gates
        self.processes = processes
        self._validate_integrity()

    @classmethod
    def load(cls, path: str | Path) -> "ProcessRegistry":
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(payload)

    def _validate_integrity(self) -> None:
        for proc in self.processes.values():
            for dep in proc.depends_on:
                if dep not in self.processes:
                    raise RegistryError(f"{proc.id} depends on unknown process {dep}")
            if proc.gate and proc.gate not in self.gates:
                raise RegistryError(f"{proc.id} references unknown gate {proc.gate}")
        for gate in self.gates.values():
            for req in gate.requires:
                if req not in self.gates:
                    raise RegistryError(f"gate {gate.id} requires unknown gate {req}")

    def validate_plan(self, process_ids: list[str]) -> dict[str, Any]:
        if not process_ids:
            raise RegistryError("plan is empty")
        unknown = sorted(set(process_ids) - set(self.processes))
        if unknown:
            raise RegistryError(f"unknown processes: {', '.join(unknown)}")
        selected = {pid: self.processes[pid] for pid in process_ids}
        missing_deps: list[str] = []
        for pid, proc in selected.items():
            for dep in proc.depends_on:
                if dep not in selected:
                    missing_deps.append(f"{pid}->{dep}")
        if missing_deps:
            raise RegistryError(f"plan missing dependencies: {', '.join(missing_deps)}")
        gates_needed: list[str] = []
        for proc in selected.values():
            if proc.gate and proc.gate not in gates_needed:
                gates_needed.append(proc.gate)
        for gid in list(gates_needed):
            for req in self.gates[gid].requires:
                if req not in gates_needed:
                    gates_needed.append(req)
        return {
            "ok": True,
            "profile": self.profile,
            "processes": sorted(selected),
            "gates": sorted(gates_needed),
            "outputs": sorted({o for p in selected.values() for o in p.outputs}),
        }

    def intent_skeleton(self, process_ids: list[str], intent_id: str = "plan-1") -> dict[str, Any]:
        self.validate_plan(process_ids)
        tasks = []
        for pid in process_ids:
            proc = self.processes[pid]
            if pid == "DEV.charter":
                tasks.append(
                    {
                        "task_id": pid,
                        "capability": "core.charter",
                        "depends_on": list(proc.depends_on),
                        "inputs": {
                            "title": "CORE charter",
                            "objective": "executable CORE plan",
                            "audience": "internal",
                            "format": "pipeline",
                        },
                        "acceptance": {"type": "object", "required_keys": ["kind", "title"]},
                    }
                )
            elif pid == "DEV.story":
                tasks.append(
                    {
                        "task_id": pid,
                        "capability": "core.story",
                        "depends_on": list(proc.depends_on),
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
                )
            elif pid == "PRE.storyboard":
                tasks.append(
                    {
                        "task_id": pid,
                        "capability": "core.storyboard",
                        "depends_on": list(proc.depends_on),
                        "inputs": {},
                        "acceptance": {
                            "type": "object",
                            "required_keys": ["kind", "panels", "panel_count"],
                        },
                    }
                )
            elif pid == "PRE.animatic":
                tasks.append(
                    {
                        "task_id": pid,
                        "capability": "core.animatic",
                        "depends_on": list(proc.depends_on),
                        "inputs": {"seconds_per_panel": 2.0},
                        "acceptance": {
                            "type": "object",
                            "required_keys": ["kind", "frames", "duration_s"],
                        },
                    }
                )
            elif pid == "POST.master":
                tasks.append(
                    {
                        "task_id": pid,
                        "capability": "core.master",
                        "depends_on": list(proc.depends_on),
                        "inputs": {"title": "CORE master"},
                        "acceptance": {
                            "type": "object",
                            "required_keys": ["kind", "upstream"],
                        },
                    }
                )
            elif pid == "QC.report":
                tasks.append(
                    {
                        "task_id": pid,
                        "capability": "core.qc_report",
                        "depends_on": list(proc.depends_on),
                        "inputs": {},
                        "acceptance": {
                            "type": "object",
                            "required_keys": ["kind", "overall", "results"],
                        },
                    }
                )
            else:
                tasks.append(
                    {
                        "task_id": pid,
                        "capability": "core.emit",
                        "depends_on": list(proc.depends_on),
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
                )
        return {
            "schema": "genesis.intent.v1",
            "intent_id": intent_id,
            "objective": f"CORE plan: {', '.join(process_ids)}",
            "required_outputs": [process_ids[-1]],
            "tasks": tasks,
        }

    def intent_skeleton_with_gates(
        self,
        process_ids: list[str],
        intent_id: str = "plan-gated-1",
        *,
        decisions: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """Phase B: full CORE contour with explicit gate decision tasks.

        Gates are placed after their evidence producers, chained by gate
        `requires`, and every downstream process waits for the gates whose
        evidence producers are entirely inside its transitive upstream. The
        final gate becomes the required output: no acceptance without an
        explicit, evidenced decision.
        """
        self.validate_plan(process_ids)
        base = self.intent_skeleton(process_ids, intent_id)
        decisions_map = dict(decisions or {})
        tasks = {task["task_id"]: dict(task) for task in base["tasks"]}

        producer: dict[str, str] = {}
        for pid in process_ids:
            for output in self.processes[pid].outputs:
                producer[output] = pid
        gate_producers: dict[str, set[str]] = {}
        for gate_id, gate in self.gates.items():
            sources = {producer[name] for name in gate.evidence if name in producer}
            if sources:
                gate_producers[gate_id] = sources

        ordered_gates: list[str] = []
        for pid in process_ids:
            gate_id = self.processes[pid].gate
            if gate_id and gate_id not in ordered_gates:
                ordered_gates.append(gate_id)

        def ancestors(target: str) -> set[str]:
            seen: set[str] = set()
            stack = [target]
            while stack:
                current = stack.pop()
                for dep in self.processes[current].depends_on:
                    if dep not in seen:
                        seen.add(dep)
                        stack.append(dep)
            return seen

        for gate_id in ordered_gates:
            gate = self.gates[gate_id]
            evidence_map: dict[str, str] = {}
            missing: list[str] = []
            for logical in gate.evidence:
                source = producer.get(logical)
                if source is None:
                    missing.append(logical)
                else:
                    evidence_map[logical] = source
            if missing:
                raise RegistryError(
                    f"gate {gate_id} evidence has no producer in plan: {', '.join(missing)}"
                )
            deps = set(evidence_map.values())
            for required_gate in gate.requires:
                if required_gate in ordered_gates:
                    deps.add(f"GATE.{required_gate}")
            tasks[f"GATE.{gate_id}"] = {
                "task_id": f"GATE.{gate_id}",
                "capability": "core.gate_decide",
                "depends_on": sorted(deps),
                "inputs": {
                    "gate_id": gate_id,
                    "decision": decisions_map.get(gate_id, "APPROVED"),
                    "evidence_map": evidence_map,
                    "required_evidence": list(gate.evidence),
                    "decided_by": "intent-profile",
                },
                "output_type": "gate.decision",
                "acceptance": {
                    "type": "object",
                    "required_keys": [
                        "kind", "gate_id", "decision", "evidence_hashes", "at",
                    ],
                },
            }

        for pid in process_ids:
            upstream = ancestors(pid)
            for gate_id in ordered_gates:
                sources = gate_producers.get(gate_id, set())
                if sources and sources <= upstream:
                    tasks[pid]["depends_on"] = sorted(
                        set(tasks[pid]["depends_on"]) | {f"GATE.{gate_id}"}
                    )

        final_output = (
            [f"GATE.{ordered_gates[-1]}"] if ordered_gates else list(base["required_outputs"])
        )
        return {
            "schema": "genesis.intent.v1",
            "intent_id": intent_id,
            "objective": f"CORE plan with gates: {', '.join(process_ids)}",
            "required_outputs": final_output,
            "tasks": [tasks[key] for key in sorted(tasks)],
        }


def default_core_path() -> Path:
    return Path(__file__).resolve().parent / "genesis" / "production" / "process_registry_core.json"


GATE_DECISIONS = frozenset({"APPROVED", "REJECTED", "NEEDS_REVISION"})


def make_gate_decision(
    gate_id: str,
    decision: str,
    *,
    evidence_hashes: dict[str, str] | None = None,
    notes: str = "",
    decided_by: str = "runtime",
    at: str | None = None,
) -> dict[str, Any]:
    """Build a gate decision record (formal approval artifact, Phase B1 schema).

    The record carries an ISO-8601 `at` timestamp so decisions are auditable;
    evidence hashes must be 64-hex sha256 (validated by validate_gate_decision).
    """
    if decision not in GATE_DECISIONS:
        raise RegistryError(f"invalid gate decision: {decision}")
    return {
        "kind": "gate.decision",
        "gate_id": str(gate_id),
        "decision": decision,
        "evidence_hashes": dict(evidence_hashes or {}),
        "notes": str(notes),
        "decided_by": str(decided_by),
        "at": str(at) if at else _utc_iso(),
    }


def _utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def validate_gate_decision(record: Any, registry: "ProcessRegistry | None" = None) -> dict[str, Any]:
    """Phase B1: fail-closed validation of a gate decision record.

    Structural rules always apply. When a registry is supplied, the gate must
    exist, the decision must be allowed for that gate, and APPROVED requires
    evidence hashes for every evidence name the gate declares.
    """
    if not isinstance(record, dict):
        raise RegistryError("gate decision must be an object")
    errors: list[str] = []
    if record.get("kind") != "gate.decision":
        errors.append("kind must be 'gate.decision'")
    gate_id = record.get("gate_id")
    if not isinstance(gate_id, str) or not gate_id.strip():
        errors.append("gate_id must be a non-empty string")
    decision = record.get("decision")
    if decision not in GATE_DECISIONS:
        errors.append(f"invalid decision: {decision}")
    hashes = record.get("evidence_hashes")
    if not isinstance(hashes, dict):
        errors.append("evidence_hashes must be an object")
        hashes = {}
    for logical, digest in hashes.items():
        if not isinstance(logical, str) or not logical.strip():
            errors.append(f"evidence key invalid: {logical!r}")
        if not isinstance(digest, str) or not HEX64.match(digest):
            errors.append(f"evidence hash for {logical!r} is not 64-hex sha256")
    at = record.get("at")
    if not isinstance(at, str) or not at.strip():
        errors.append("at must be an ISO-8601 timestamp string")
    else:
        try:
            datetime.fromisoformat(at)
        except ValueError:
            errors.append("at is not a parseable ISO-8601 timestamp")
    decided_by = record.get("decided_by")
    if not isinstance(decided_by, str) or not decided_by.strip():
        errors.append("decided_by must be a non-empty string")
    if not isinstance(record.get("notes", ""), str):
        errors.append("notes must be a string")
    if registry is not None and isinstance(gate_id, str) and gate_id:
        gate = registry.gates.get(gate_id)
        if gate is None:
            errors.append(f"unknown gate: {gate_id}")
        else:
            if decision is not None and decision not in gate.decision:
                errors.append(f"decision {decision} not allowed for gate {gate_id}")
            if decision == "APPROVED":
                missing = [k for k in gate.evidence if k not in hashes or not hashes[k]]
                if missing:
                    errors.append(f"APPROVED requires evidence for: {', '.join(missing)}")
    if errors:
        raise RegistryError("invalid gate decision: " + "; ".join(errors))
    return record


def assert_evidence_present(decision: dict[str, Any], required_keys: list[str]) -> None:
    """Fail-closed: APPROVED requires listed evidence artifact hashes."""
    if decision.get("decision") != "APPROVED":
        return
    hashes = decision.get("evidence_hashes") or {}
    missing = [k for k in required_keys if k not in hashes or not hashes[k]]
    if missing:
        raise RegistryError(f"APPROVED requires evidence hashes for: {', '.join(missing)}")
