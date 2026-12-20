#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Experimental GENESIS meta-engine: typed process generation and evidence.

Additive layer only. Does not modify engine_v0_2.py, meta_operator.py,
lattice.py, or witness_v05.py. stdlib only.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
from typing import Any, Callable, Mapping


class MetaEngineError(ValueError):
    """Invalid goal, operation contract, or generated process."""


def canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256(value: Any) -> str:
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def _json_value(value: Any) -> bool:
    try:
        json.dumps(value, allow_nan=False)
        return True
    except (TypeError, ValueError):
        return False


def _supported_type(kind: str) -> bool:
    return kind in {"text", "string", "integer", "number", "boolean",
                    "object", "array", "null", "json"} or kind.startswith("opaque:")


def _matches_type(value: Any, kind: str) -> bool:
    if kind in {"text", "string"}:
        return isinstance(value, str)
    if kind == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if kind == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool) and _json_value(value)
    if kind == "boolean":
        return isinstance(value, bool)
    if kind == "object":
        return isinstance(value, dict)
    if kind == "array":
        return isinstance(value, list)
    if kind == "null":
        return value is None
    if kind == "json" or kind.startswith("opaque:"):
        return _json_value(value)
    return False


@dataclass(frozen=True)
class Operation:
    operation_id: str
    version: str
    inputs: Mapping[str, str]
    outputs: Mapping[str, str]
    provides_capabilities: tuple[str, ...] = ()

    def validate(self) -> None:
        if not self.operation_id or not self.version:
            raise MetaEngineError("operation_id and version are required")
        if not self.outputs and not self.provides_capabilities:
            raise MetaEngineError(f"{self.operation_id}: operation has no declared effect")
        for group_name, group in (("inputs", self.inputs), ("outputs", self.outputs)):
            if not isinstance(group, Mapping):
                raise MetaEngineError(f"{self.operation_id}: {group_name} must be a mapping")
            if any(not isinstance(k, str) or not k or not isinstance(v, str) or not _supported_type(v)
                   for k, v in group.items()):
                raise MetaEngineError(f"{self.operation_id}: invalid {group_name} contract")
        if len(set(self.provides_capabilities)) != len(self.provides_capabilities):
            raise MetaEngineError(f"{self.operation_id}: duplicate capability")


@dataclass(frozen=True)
class Goal:
    required_outputs: Mapping[str, str]
    required_capabilities: tuple[str, ...] = ()

    def validate(self) -> None:
        if not self.required_outputs and not self.required_capabilities:
            raise MetaEngineError("goal must require an output or a capability")
        if any(not k or not isinstance(v, str) or not _supported_type(v)
               for k, v in self.required_outputs.items()):
            raise MetaEngineError("goal contains an invalid output requirement")
        if any(not c for c in self.required_capabilities):
            raise MetaEngineError("goal contains an invalid capability requirement")


@dataclass(frozen=True)
class Step:
    operation_id: str
    dependencies: tuple[str, ...]


@dataclass(frozen=True)
class ProcessPlan:
    schema: str
    goal: Goal
    steps: tuple[Step, ...]
    missing_outputs: tuple[str, ...]
    missing_capabilities: tuple[str, ...]
    plan_sha256: str


@dataclass(frozen=True)
class ExecutionResult:
    status: str
    outputs: Mapping[str, Any]
    evidence: tuple[Mapping[str, Any], ...]
    blocked: tuple[str, ...]


def _plan_payload(plan: ProcessPlan) -> dict:
    return {
        "schema": plan.schema,
        "goal": asdict(plan.goal),
        "steps": [asdict(step) for step in plan.steps],
        "missing_outputs": list(plan.missing_outputs),
        "missing_capabilities": list(plan.missing_capabilities),
    }


class ProcessGenerator:
    """Deterministic backward-chaining planner over explicit typed contracts."""

    def __init__(self, operations: tuple[Operation, ...]):
        for operation in operations:
            operation.validate()
        ids = [op.operation_id for op in operations]
        if len(ids) != len(set(ids)):
            raise MetaEngineError("duplicate operation_id")
        self.operations = {op.operation_id: op for op in operations}
        self.producers: dict[str, list[Operation]] = {}
        self.capability_providers: dict[str, list[Operation]] = {}
        for op in operations:
            for name in op.outputs:
                self.producers.setdefault(name, []).append(op)
            for capability in op.provides_capabilities:
                self.capability_providers.setdefault(capability, []).append(op)
        for candidates in (*self.producers.values(), *self.capability_providers.values()):
            candidates.sort(key=lambda op: op.operation_id)

    def generate(self, goal: Goal) -> ProcessPlan:
        goal.validate()
        selected: dict[str, Step] = {}
        produced: dict[str, str] = {}
        visiting: list[str] = []
        missing_outputs: set[str] = set()
        missing_capabilities: set[str] = set()

        def include(op: Operation) -> bool:
            if op.operation_id in selected:
                return True
            if op.operation_id in visiting:
                cycle = " -> ".join(visiting + [op.operation_id])
                raise MetaEngineError(f"dependency cycle: {cycle}")
            visiting.append(op.operation_id)
            dependencies: list[str] = []
            for artifact, expected_type in sorted(op.inputs.items()):
                actual = produced.get(artifact)
                if actual is not None:
                    producer = self.operations[actual]
                    if producer.outputs[artifact] != expected_type:
                        visiting.pop()
                        raise MetaEngineError(f"type mismatch for input {artifact}")
                    dependencies.append(actual)
                    continue
                candidates = [p for p in self.producers.get(artifact, [])
                              if p.outputs[artifact] == expected_type and p.operation_id != op.operation_id]
                if not candidates:
                    missing_outputs.add(artifact)
                    visiting.pop()
                    return False
                producer = candidates[0]
                if not include(producer):
                    visiting.pop()
                    return False
                dependencies.append(producer.operation_id)
            visiting.pop()
            selected[op.operation_id] = Step(op.operation_id, tuple(sorted(set(dependencies))))
            for name in op.outputs:
                previous = produced.get(name)
                if previous is not None and previous != op.operation_id:
                    raise MetaEngineError(f"multiple producers selected for artifact {name}")
                produced[name] = op.operation_id
            return True

        for name, expected_type in sorted(goal.required_outputs.items()):
            candidates = [op for op in self.producers.get(name, [])
                          if op.outputs[name] == expected_type]
            if not candidates:
                missing_outputs.add(name)
            elif not include(candidates[0]):
                missing_outputs.add(name)

        for capability in sorted(goal.required_capabilities):
            if any(capability in self.operations[s].provides_capabilities for s in selected):
                continue
            candidates = self.capability_providers.get(capability, [])
            if not candidates:
                missing_capabilities.add(capability)
            elif not include(candidates[0]):
                missing_capabilities.add(capability)

        ordered = self._topological(selected)
        plan = ProcessPlan(
            schema="GENESIS-PROCESS-PLAN-0.1",
            goal=goal,
            steps=tuple(ordered),
            missing_outputs=tuple(sorted(missing_outputs)),
            missing_capabilities=tuple(sorted(missing_capabilities)),
            plan_sha256="",
        )
        return ProcessPlan(
            schema=plan.schema,
            goal=plan.goal,
            steps=plan.steps,
            missing_outputs=plan.missing_outputs,
            missing_capabilities=plan.missing_capabilities,
            plan_sha256=sha256(_plan_payload(plan)),
        )

    @staticmethod
    def _topological(selected: Mapping[str, Step]) -> list[Step]:
        remaining = dict(selected)
        ordered: list[Step] = []
        done: set[str] = set()
        while remaining:
            ready = sorted(
                (step for step in remaining.values()
                 if set(step.dependencies).issubset(done)),
                key=lambda step: step.operation_id,
            )
            if not ready:
                raise MetaEngineError("generated process contains a dependency cycle")
            for step in ready:
                ordered.append(step)
                done.add(step.operation_id)
                del remaining[step.operation_id]
        return ordered


def validate_plan(plan: ProcessPlan, operations: tuple[Operation, ...]) -> None:
    registry = {op.operation_id: op for op in operations}
    if len(registry) != len(operations):
        raise MetaEngineError("operation registry contains duplicate IDs")
    if plan.plan_sha256 != sha256(_plan_payload(plan)):
        raise MetaEngineError("plan fingerprint mismatch")
    seen: set[str] = set()
    produced: dict[str, str] = {}
    for step in plan.steps:
        if step.operation_id not in registry:
            raise MetaEngineError(f"unknown operation: {step.operation_id}")
        if not set(step.dependencies).issubset(seen):
            raise MetaEngineError(f"dependencies not satisfied for {step.operation_id}")
        op = registry[step.operation_id]
        for name, expected_type in op.inputs.items():
            if name not in produced or produced[name] != expected_type:
                raise MetaEngineError(f"unsatisfied typed input {name} for {step.operation_id}")
        for name, kind in op.outputs.items():
            if name in produced:
                raise MetaEngineError(f"duplicate artifact producer: {name}")
            produced[name] = kind
        seen.add(step.operation_id)
    if plan.missing_outputs or plan.missing_capabilities:
        raise MetaEngineError("plan is incomplete; missing capabilities or outputs")
    for name, kind in plan.goal.required_outputs.items():
        if produced.get(name) != kind:
            raise MetaEngineError(f"goal output not produced: {name}")
    capabilities = {cap for step in plan.steps
                    for cap in registry[step.operation_id].provides_capabilities}
    if not set(plan.goal.required_capabilities).issubset(capabilities):
        raise MetaEngineError("goal capabilities not provided")


def execute_plan(
    plan: ProcessPlan,
    operations: tuple[Operation, ...],
    implementations: Mapping[str, Callable[[Mapping[str, Any]], Mapping[str, Any]]],
    initial_artifacts: Mapping[str, Any] | None = None,
) -> ExecutionResult:
    """Execute only verified, explicitly implemented steps; never fabricate a result."""
    validate_plan(plan, operations)
    registry = {op.operation_id: op for op in operations}
    artifacts: dict[str, Any] = dict(initial_artifacts or {})
    if not all(_json_value(v) for v in artifacts.values()):
        raise MetaEngineError("initial artifacts must be finite JSON values")
    evidence: list[Mapping[str, Any]] = []
    for step in plan.steps:
        op = registry[step.operation_id]
        implementation = implementations.get(op.operation_id)
        if implementation is None:
            return ExecutionResult("BLOCKED", artifacts, tuple(evidence),
                                   (f"implementation missing: {op.operation_id}",))
        inputs = {}
        for name, kind in op.inputs.items():
            if name not in artifacts or not _matches_type(artifacts[name], kind):
                return ExecutionResult("BLOCKED", artifacts, tuple(evidence),
                                       (f"input unavailable or wrong type: {name}",))
            inputs[name] = artifacts[name]
        outputs = implementation(inputs)
        if not isinstance(outputs, Mapping) or set(outputs) != set(op.outputs):
            raise MetaEngineError(f"{op.operation_id}: implementation output keys violate contract")
        if not all(_matches_type(outputs[name], kind) for name, kind in op.outputs.items()):
            raise MetaEngineError(f"{op.operation_id}: output values violate declared types")
        for name, value in outputs.items():
            artifacts[name] = value
        evidence.append({
            "operation_id": op.operation_id,
            "operation_version": op.version,
            "contract_sha256": sha256(asdict(op)),
            "input_sha256": {name: sha256(value) for name, value in inputs.items()},
            "output_sha256": {name: sha256(value) for name, value in outputs.items()},
        })
    return ExecutionResult("COMPLETED", artifacts, tuple(evidence), ())


def verify_evidence(
    plan: ProcessPlan, result: ExecutionResult, operations: tuple[Operation, ...]
) -> bool:
    """Require one ordered, complete evidence record per planned operation."""
    if result.status != "COMPLETED" or result.blocked:
        return False
    registry = {op.operation_id: op for op in operations}
    expected_ids = [step.operation_id for step in plan.steps]
    actual_ids = [record.get("operation_id") for record in result.evidence]
    if actual_ids != expected_ids:
        return False
    for record in result.evidence:
        op = registry.get(record.get("operation_id"))
        if op is None or record.get("operation_version") != op.version:
            return False
        if record.get("contract_sha256") != sha256(asdict(op)):
            return False
        expected_inputs = {name: sha256(result.outputs[name]) for name in op.inputs
                           if name in result.outputs}
        if set(expected_inputs) != set(op.inputs):
            return False
        if record.get("input_sha256") != expected_inputs:
            return False
        expected_outputs = {name: sha256(result.outputs[name]) for name in op.outputs
                            if name in result.outputs}
        if set(expected_outputs) != set(op.outputs):
            return False
        if record.get("output_sha256") != expected_outputs:
            return False
    return all(name in result.outputs for name in plan.goal.required_outputs)


def accept(plan: ProcessPlan, result: ExecutionResult, operations: tuple[Operation, ...]) -> str:
    """Independent acceptance over plan integrity, goal outputs, and complete evidence."""
    try:
        validate_plan(plan, operations)
    except MetaEngineError:
        return "FAIL"
    if result.status != "COMPLETED" or result.blocked:
        return "BLOCKED"
    return "PASS" if verify_evidence(plan, result, operations) else "FAIL"
