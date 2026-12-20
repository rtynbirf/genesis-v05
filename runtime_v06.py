#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.6 — runtime workers, artifact provenance, retries and recovery.

Workers are registered by capability. A task is accepted only when its worker
returns every declared output; outputs become immutable content-addressed
artifacts. Task fingerprints provide in-process idempotent reuse. This runtime
is currently in-memory and expects JSON-serializable worker outputs.
stdlib only.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from dataclasses import asdict
import json
from threading import Lock
from time import time
from typing import Callable

from engine_v0_2 import canonical, digest
from operator_space_v06 import GoalSpec
from planner_v06 import DAGPlanner, ProcessCatalog, ProcessSpec


class WorkerRegistry:
    def __init__(self):
        self._workers: dict[str, Callable[[dict], dict]] = {}
        self._versions: dict[str, str] = {}

    def register(self, capability: str, worker: Callable[[dict], dict], version: str = "1") -> None:
        if not capability.strip() or not callable(worker) or not version.strip():
            raise ValueError("capability, callable worker and version are required")
        self._workers[capability] = worker
        self._versions[capability] = version

    def get(self, capability: str):
        return self._workers.get(capability)

    def version(self, capability: str) -> str:
        return self._versions.get(capability, "unregistered")

    @property
    def capabilities(self) -> set[str]:
        return set(self._workers)


class ArtifactRegistry:
    """Immutable artifact versions with content hashes and producer provenance."""

    def __init__(self):
        self.artifacts: dict[str, dict] = {}
        self.latest: dict[str, str] = {}
        self.task_cache: dict[str, dict[str, str]] = {}
        self._lock = Lock()

    def publish(self, name: str, value, producer: str,
                task_id: str | None = None,
                parent_artifacts: dict[str, str] | None = None) -> str:
        return self.publish_many(
            {name: value}, producer, task_id, parent_artifacts
        )[name]

    def publish_many(self, outputs: dict[str, object], producer: str,
                     task_id: str | None = None,
                     parent_artifacts: dict[str, str] | None = None) -> dict[str, str]:
        # Serialize every output before mutating the registry: a bad sibling
        # output must not leave a partially published task result.
        staged = {}
        parents = dict(parent_artifacts or {})
        for name, value in outputs.items():
            frozen_value = json.loads(canonical(value))
            value_sha = digest(frozen_value)
            artifact_id = digest({"name": name, "content_sha256": value_sha})
            staged[name] = (artifact_id, {
                "artifact_id": artifact_id, "name": name,
                "content_sha256": value_sha, "value": frozen_value,
                "producer": producer, "task_id": task_id,
                "parent_artifacts": parents, "created_at": time(),
            })
        with self._lock:
            for name, (artifact_id, record) in staged.items():
                self.artifacts.setdefault(artifact_id, record)
                self.latest[name] = artifact_id
        return {name: item[0] for name, item in staged.items()}

    def seed(self, values: dict[str, object]) -> None:
        for name, value in values.items():
            self.publish(name, value, producer="external")

    def get(self, name: str) -> dict | None:
        with self._lock:
            artifact_id = self.latest.get(name)
            record = self.artifacts.get(artifact_id) if artifact_id else None
            return deepcopy(record) if record else None

    def values_for(self, names: tuple[str, ...]) -> tuple[dict, dict]:
        values, ids = {}, {}
        for name in names:
            record = self.get(name)
            if record is None:
                raise KeyError(f"required artifact unavailable: {name}")
            values[name] = deepcopy(record["value"])
            ids[name] = record["artifact_id"]
        return values, ids

    def cache_get(self, fingerprint: str) -> dict[str, str] | None:
        with self._lock:
            outputs = self.task_cache.get(fingerprint)
            if outputs is None or any(aid not in self.artifacts for aid in outputs.values()):
                return None
            return dict(outputs)

    def cache_put(self, fingerprint: str, outputs: dict[str, str]) -> None:
        with self._lock:
            self.task_cache[fingerprint] = dict(outputs)

    def activate_cached(self, outputs: dict[str, str]) -> None:
        with self._lock:
            for name, artifact_id in outputs.items():
                self.latest[name] = artifact_id

    def snapshot(self) -> dict:
        with self._lock:
            return {
                "artifact_count": len(self.artifacts),
                "latest": dict(self.latest),
                "artifacts": deepcopy(list(self.artifacts.values())),
            }


class ExecutionEngine:
    def __init__(self, catalog: ProcessCatalog, workers: WorkerRegistry,
                 artifacts: ArtifactRegistry | None = None):
        self.catalog = catalog
        self.workers = workers
        self.artifacts = artifacts or ArtifactRegistry()

    def execute(self, plan: dict, initial_artifacts: dict[str, object] | None = None,
                max_retries: int = 1, cancelled_tasks: set[str] | None = None) -> dict:
        if max_retries < 0:
            raise ValueError("max_retries must be non-negative")
        if plan.get("status") != "READY":
            return {"status": "BLOCKED", "reason": "plan is not READY", "tasks": {}}
        if initial_artifacts:
            self.artifacts.seed(initial_artifacts)

        nodes = {node["process_id"]: node for node in plan["nodes"]}
        tasks: dict[str, dict] = {
            pid: {"status": "PENDING", "attempts": 0, "outputs": {}, "errors": []}
            for pid in nodes
        }
        cancelled = set(cancelled_tasks or ())
        dependencies = {
            pid: set(node.get("depends_on", ())) for pid, node in nodes.items()
        }

        for batch in plan["batches"]:
            runnable = []
            for pid in batch:
                if pid in cancelled:
                    tasks[pid]["status"] = "CANCELLED"
                    continue
                failed_deps = [
                    dep for dep in dependencies[pid]
                    if tasks.get(dep, {}).get("status") not in {"ACCEPTED", "REUSED"}
                ]
                if failed_deps:
                    tasks[pid].update({
                        "status": "BLOCKED",
                        "reason": "dependencies not accepted: " + ", ".join(sorted(failed_deps)),
                    })
                    continue
                process = self.catalog.processes.get(pid)
                if process is None:
                    tasks[pid].update({"status": "BLOCKED", "reason": "process removed from catalog"})
                    continue
                if (tuple(nodes[pid].get("requires", ())) != process.requires
                        or tuple(nodes[pid].get("produces", ())) != process.produces
                        or tuple(nodes[pid].get("resources", ())) != process.resources
                        or nodes[pid].get("capability") != process.capability):
                    tasks[pid].update({"status": "BLOCKED", "reason": "stale plan: process contract changed"})
                    continue
                worker = self.workers.get(process.capability)
                if worker is None:
                    tasks[pid].update({"status": "BLOCKED", "reason": f"worker missing: {process.capability}"})
                    continue
                try:
                    inputs, input_ids = self.artifacts.values_for(process.requires)
                except KeyError as exc:
                    tasks[pid].update({"status": "BLOCKED", "reason": str(exc)})
                    continue
                runnable.append((pid, process, worker, inputs, input_ids))

            if not runnable:
                continue
            with ThreadPoolExecutor(max_workers=len(runnable)) as pool:
                futures = {
                    pid: pool.submit(self._run_task, pid, process, worker, inputs,
                                     input_ids, max_retries)
                    for pid, process, worker, inputs, input_ids in runnable
                }
                for pid, future in futures.items():
                    tasks[pid] = future.result()

        accepted = all(t["status"] in {"ACCEPTED", "REUSED"} for t in tasks.values())
        failed = any(t["status"] == "FAILED" for t in tasks.values())
        status = "ACCEPTED" if accepted else ("FAILED" if failed else "PARTIAL")
        return {
            "schema": "GENESIS-RUNTIME-RUN-0.6",
            "status": status, "goal_id": plan.get("goal_id"),
            "tasks": tasks, "artifacts": self.artifacts.snapshot(),
        }

    def _run_task(self, task_id: str, process: ProcessSpec, worker,
                  inputs: dict, input_ids: dict, max_retries: int) -> dict:
        fingerprint = digest({
            "process": asdict(process),
            "worker_version": self.workers.version(process.capability),
            "inputs": input_ids,
        })
        cached = self.artifacts.cache_get(fingerprint)
        if cached is not None:
            self.artifacts.activate_cached(cached)
            return {
                "status": "REUSED", "attempts": 0, "outputs": cached,
                "fingerprint": fingerprint, "cache_hit": True, "errors": [],
            }

        errors = []
        started = time()
        for attempt in range(1, max_retries + 2):
            try:
                result = worker(dict(inputs))
                if not isinstance(result, dict):
                    raise TypeError("worker must return a dict of named outputs")
                expected, actual = set(process.produces), set(result)
                if expected != actual:
                    raise ValueError(
                        f"output contract mismatch: expected={sorted(expected)}, actual={sorted(actual)}"
                    )
                output_ids = self.artifacts.publish_many(
                    result, producer=process.process_id,
                    task_id=task_id, parent_artifacts=input_ids,
                )
                self.artifacts.cache_put(fingerprint, output_ids)
                return {
                    "status": "ACCEPTED", "attempts": attempt, "outputs": output_ids,
                    "fingerprint": fingerprint, "cache_hit": False,
                    "errors": errors, "duration_seconds": round(time() - started, 6),
                }
            except Exception as exc:
                errors.append(f"{type(exc).__name__}: {exc}")
        return {
            "status": "FAILED", "attempts": max_retries + 1, "outputs": {},
            "fingerprint": fingerprint, "cache_hit": False,
            "errors": errors, "duration_seconds": round(time() - started, 6),
        }

    def execute_with_recovery(self, planner: DAGPlanner, goal: GoalSpec,
                              max_replans: int = 1, max_retries: int = 1,
                              max_cost: float = float("inf"),
                              max_parallel: int = 4,
                              initial_artifacts: dict[str, object] | None = None) -> dict:
        """Execute, then exclude failed implementations and replan within a bounded loop."""
        if max_replans < 0:
            raise ValueError("max_replans must be non-negative")
        seed = dict(initial_artifacts or {})
        self.artifacts.seed(seed)
        excluded: set[str] = set()
        attempts = []
        for revision in range(max_replans + 1):
            available = set(self.workers.capabilities)
            plan = planner.plan(
                goal, available_capabilities=available,
                initial_artifacts=set(seed) | set(self.artifacts.snapshot()["latest"]),
                max_cost=max_cost, max_parallel=max_parallel,
                excluded_processes=excluded,
            )
            run = self.execute(plan, max_retries=max_retries)
            attempts.append({"plan": plan, "run": run, "excluded_processes": sorted(excluded)})
            if run["status"] == "ACCEPTED":
                return {"status": "ACCEPTED", "attempts": attempts}
            failed = {
                pid for pid, task in run.get("tasks", {}).items()
                if task.get("status") == "FAILED"
            }
            if not failed or revision >= max_replans:
                break
            excluded |= failed
        final_status = attempts[-1]["run"]["status"] if attempts else "BLOCKED"
        return {"status": final_status, "attempts": attempts}
