#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.6 — adaptive process ontology and dependency-DAG planner.

The catalog is revisable. For each current goal, the planner selects executable
processes, resolves their required artifacts, builds a dependency DAG, and
schedules resource-compatible parallel batches. Failed capabilities are explicit.
stdlib only.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from math import inf
from typing import Iterable

from engine_v0_2 import digest
from operator_space_v06 import GoalSpec


@dataclass(frozen=True)
class ProcessSpec:
    process_id: str
    requires: tuple[str, ...]
    produces: tuple[str, ...]
    capability: str
    cost: float = 1.0
    risk: float = 0.0
    resources: tuple[str, ...] = ()


class ProcessCatalog:
    """Versioned, replaceable process knowledge; no process definition is sacred."""

    def __init__(self):
        self.processes: dict[str, ProcessSpec] = {}
        self.history: list[dict] = []
        self._record("bootstrap")

    def _record(self, reason: str) -> None:
        body = {
            "version": len(self.history),
            "reason": reason,
            "processes": [asdict(self.processes[k]) for k in sorted(self.processes)],
        }
        self.history.append({**body, "sha256": digest(body)})

    def upsert(self, process: ProcessSpec, reason: str) -> dict:
        if not process.process_id.strip() or not process.capability.strip():
            raise ValueError("process_id and capability are required")
        if not process.produces or any(not x.strip() for x in process.produces):
            raise ValueError("a process must produce at least one named artifact")
        if process.cost < 0 or process.risk < 0:
            raise ValueError("cost and risk must be non-negative")
        if not reason.strip():
            raise ValueError("a reason is required")
        previous = self.processes.get(process.process_id)
        self.processes[process.process_id] = process
        self._record(reason)
        return {
            "accepted": True, "replaced": previous is not None,
            "catalog_version": len(self.history) - 1,
            "process_id": process.process_id,
        }

    def remove(self, process_id: str, reason: str) -> dict:
        if not reason.strip():
            raise ValueError("a reason is required")
        existed = process_id in self.processes
        self.processes.pop(process_id, None)
        if existed:
            self._record(reason)
        return {"accepted": existed, "catalog_version": len(self.history) - 1}

    def snapshot(self) -> dict:
        return {
            "version": len(self.history) - 1,
            "processes": [asdict(self.processes[k]) for k in sorted(self.processes)],
            "history": self.history,
        }


class DAGPlanner:
    def __init__(self, catalog: ProcessCatalog, risk_weight: float = 1.0):
        if risk_weight < 0:
            raise ValueError("risk_weight must be non-negative")
        self.catalog = catalog
        self.risk_weight = risk_weight

    def _resolve(self, artifact: str, selected: dict[str, ProcessSpec],
                 resolving: frozenset[str], capabilities: set[str],
                 initial: set[str], excluded: set[str]) -> dict[str, ProcessSpec]:
        if artifact in initial:
            return selected
        for process in selected.values():
            if artifact in process.produces:
                return selected
        if artifact in resolving:
            raise ValueError(f"dependency cycle at artifact: {artifact}")

        candidates = [
            p for p in self.catalog.processes.values()
            if artifact in p.produces and p.process_id not in excluded
            and p.capability in capabilities
        ]
        candidates.sort(key=lambda p: (p.cost + self.risk_weight * p.risk, p.process_id))
        if not candidates:
            all_candidates = [
                p for p in self.catalog.processes.values()
                if artifact in p.produces and p.process_id not in excluded
            ]
            if all_candidates:
                needed = sorted({p.capability for p in all_candidates})
                raise LookupError(f"missing capability for {artifact}: {', '.join(needed)}")
            raise LookupError(f"no registered process produces: {artifact}")

        failures = []
        for process in candidates:
            trial = dict(selected)
            try:
                for required in process.requires:
                    trial = self._resolve(
                        required, trial, resolving | {artifact},
                        capabilities, initial, excluded,
                    )
                trial[process.process_id] = process
                return trial
            except (ValueError, LookupError) as exc:
                failures.append(str(exc))
        raise LookupError(
            f"no viable producer for {artifact}; " + " | ".join(failures)
        )

    def plan(self, goal: GoalSpec, available_capabilities: Iterable[str],
             initial_artifacts: Iterable[str] = (), max_cost: float = inf,
             max_parallel: int = 4, excluded_processes: Iterable[str] = ()) -> dict:
        goal.validate()
        if max_cost < 0 or max_parallel < 1:
            raise ValueError("max_cost must be non-negative and max_parallel >= 1")

        capabilities = set(available_capabilities)
        initial = set(initial_artifacts)
        excluded = set(excluded_processes)
        selected: dict[str, ProcessSpec] = {}
        gaps = []
        for output in goal.required_outputs:
            try:
                selected = self._resolve(
                    output, selected, frozenset(), capabilities, initial, excluded
                )
            except (ValueError, LookupError) as exc:
                gaps.append({"output": output, "reason": str(exc)})

        if gaps:
            return self._blocked(goal, selected, gaps, "capability_or_dependency_gap")

        total_cost = sum(p.cost for p in selected.values())
        if total_cost > max_cost:
            return self._blocked(
                goal, selected,
                [{"output": None, "reason": f"budget exceeded: {total_cost}>{max_cost}"}],
                "budget_exceeded",
            )

        producer = {}
        for pid, process in selected.items():
            for output in process.produces:
                producer[output] = pid
        dependencies: dict[str, set[str]] = {pid: set() for pid in selected}
        for pid, process in selected.items():
            for required in process.requires:
                parent = producer.get(required)
                if parent and parent != pid:
                    dependencies[pid].add(parent)

        batches = self._schedule(selected, dependencies, max_parallel)
        if batches is None:
            return self._blocked(
                goal, selected,
                [{"output": None, "reason": "dependency graph contains a cycle"}],
                "cycle_detected",
            )

        return {
            "schema": "GENESIS-EXECUTION-DAG-0.6",
            "status": "READY",
            "goal_id": goal.goal_id,
            "catalog_version": len(self.catalog.history) - 1,
            "nodes": [
                {"process_id": pid, **asdict(selected[pid]),
                 "depends_on": sorted(dependencies[pid])}
                for pid in sorted(selected)
            ],
            "edges": [
                {"from": parent, "to": child}
                for child in sorted(dependencies)
                for parent in sorted(dependencies[child])
            ],
            "batches": batches,
            "total_cost": total_cost,
            "capability_gaps": [],
            "planner": "deterministic greedy by cost+risk; not a global optimum proof",
        }

    def replan(self, goal: GoalSpec, available_capabilities: Iterable[str],
               failed_processes: Iterable[str], **kwargs) -> dict:
        """Rebuild the plan while excluding failed process implementations."""
        return self.plan(
            goal, available_capabilities,
            excluded_processes=set(kwargs.pop("excluded_processes", ())) | set(failed_processes),
            **kwargs,
        )

    @staticmethod
    def _schedule(selected: dict[str, ProcessSpec],
                  dependencies: dict[str, set[str]], max_parallel: int) -> list[list[str]] | None:
        pending = set(selected)
        completed: set[str] = set()
        batches = []
        while pending:
            ready = sorted(pid for pid in pending if dependencies[pid] <= completed)
            if not ready:
                return None
            batch: list[str] = []
            locked: set[str] = set()
            for pid in ready:
                resources = set(selected[pid].resources)
                if len(batch) < max_parallel and not (locked & resources):
                    batch.append(pid)
                    locked |= resources
            if not batch:
                return None
            batches.append(batch)
            pending.difference_update(batch)
            completed.update(batch)
        return batches

    def _blocked(self, goal: GoalSpec, selected: dict[str, ProcessSpec],
                 gaps: list[dict], reason: str) -> dict:
        return {
            "schema": "GENESIS-EXECUTION-DAG-0.6",
            "status": "BLOCKED",
            "goal_id": goal.goal_id,
            "catalog_version": len(self.catalog.history) - 1,
            "partial_processes": sorted(selected),
            "total_cost": sum(p.cost for p in selected.values()),
            "capability_gaps": gaps,
            "reason": reason,
        }
