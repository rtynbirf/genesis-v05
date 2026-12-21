"""CORE process registry: hierarchical IDs + gate contracts for Intent plans.

Bridge from the 1585 coverage catalog to executable plans.
Flat 1..1585 numbers are not primary keys.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any
import json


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
) -> dict[str, Any]:
    """Build a gate decision record (formal approval artifact)."""
    if decision not in GATE_DECISIONS:
        raise RegistryError(f"invalid gate decision: {decision}")
    return {
        "kind": "gate.decision",
        "gate_id": str(gate_id),
        "decision": decision,
        "evidence_hashes": dict(evidence_hashes or {}),
        "notes": str(notes),
        "decided_by": str(decided_by),
    }


def assert_evidence_present(decision: dict[str, Any], required_keys: list[str]) -> None:
    """Fail-closed: APPROVED requires listed evidence artifact hashes."""
    if decision.get("decision") != "APPROVED":
        return
    hashes = decision.get("evidence_hashes") or {}
    missing = [k for k in required_keys if k not in hashes or not hashes[k]]
    if missing:
        raise RegistryError(f"APPROVED requires evidence hashes for: {', '.join(missing)}")
