#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.6 — runtime workers, artifact provenance, retries and recovery.

Workers are registered by capability. A task is accepted only when its worker
returns every declared output; outputs become immutable content-addressed
artifacts. Task fingerprints provide in-process idempotent reuse. The registry and event journal can be persisted across process restarts; worker
callables remain explicitly registered and outputs must be JSON-serializable.
stdlib only.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from dataclasses import asdict
import json
import os
from pathlib import Path
from threading import Lock
from time import time
from uuid import uuid4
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
    def versions(self) -> dict[str, str]:
        """Snapshot of capability -> version for reproducible run manifests."""
        return dict(self._versions)

    @property
    def capabilities(self) -> set[str]:
        return set(self._workers)


class ArtifactRegistry:
    """Immutable artifact versions with content hashes and producer provenance."""

    def __init__(self, storage_dir: str | Path | None = None):
        self.artifacts: dict[str, dict] = {}
        self.latest: dict[str, str] = {}
        self.task_cache: dict[str, dict[str, str]] = {}
        self._lock = Lock()
        self.storage_dir = Path(storage_dir) if storage_dir is not None else None
        self.state_path = self.storage_dir / "registry.json" if self.storage_dir else None
        if self.storage_dir:
            self.storage_dir.mkdir(parents=True, exist_ok=True)
            self._load_state()

    def _load_state(self) -> None:
        if not self.state_path or not self.state_path.exists():
            return
        state = json.loads(self.state_path.read_text(encoding="utf-8"))
        if state.get("schema") != "GENESIS-ARTIFACT-REGISTRY-1":
            raise ValueError("unsupported artifact registry schema")
        artifacts = state.get("artifacts", {})
        latest = state.get("latest", {})
        cache = state.get("task_cache", {})
        if not all(isinstance(v, dict) for v in (artifacts, latest, cache)):
            raise ValueError("corrupt artifact registry structure")
        for artifact_id, record in artifacts.items():
            record_body = {key: value for key, value in record.items()
                           if key != "record_sha256"}
            if record.get("record_sha256") != digest(record_body):
                raise ValueError(f"artifact provenance integrity failure: {artifact_id}")
            value_sha = digest(record.get("value"))
            expected_id = digest({"name": record.get("name"), "content_sha256": value_sha})
            if record.get("content_sha256") != value_sha or artifact_id != expected_id:
                raise ValueError(f"artifact content integrity failure: {artifact_id}")
            parents = record.get("parent_artifacts", {})
            if not isinstance(parents, dict) or any(aid not in artifacts for aid in parents.values()):
                raise ValueError(f"artifact lineage references missing parent: {artifact_id}")
        if any(aid not in artifacts or artifacts[aid].get("name") != name
               for name, aid in latest.items()):
            raise ValueError("latest pointer references missing or mismatched artifact")
        if any(aid not in artifacts or artifacts[aid].get("name") != name
               for outputs in cache.values() for name, aid in outputs.items()):
            raise ValueError("task cache references missing or mismatched artifact")
        self.artifacts, self.latest, self.task_cache = artifacts, latest, cache

    def _persist_locked(self) -> None:
        if not self.state_path:
            return
        payload = {
            "schema": "GENESIS-ARTIFACT-REGISTRY-1",
            "artifacts": self.artifacts,
            "latest": self.latest,
            "task_cache": self.task_cache,
        }
        temp = self.state_path.with_suffix(".json.tmp")
        temp.write_text(json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
                        encoding="utf-8")
        os.replace(temp, self.state_path)

    def publish(self, name: str, value, producer: str,
                task_id: str | None = None,
                parent_artifacts: dict[str, str] | None = None) -> str:
        return self.publish_many(
            {name: value}, producer, task_id, parent_artifacts
        )[name]

    def publish_many(self, outputs: dict[str, object], producer: str,
                     task_id: str | None = None,
                     parent_artifacts: dict[str, str] | None = None,
                     expected_latest: dict[str, str] | None = None) -> dict[str, str]:
        # Serialize every output before mutating the registry: a bad sibling
        # output must not leave a partially published task result.
        staged = {}
        parents = dict(parent_artifacts or {})
        for name, value in outputs.items():
            frozen_value = json.loads(canonical(value))
            value_sha = digest(frozen_value)
            artifact_id = digest({"name": name, "content_sha256": value_sha})
            record = {
                "artifact_id": artifact_id, "name": name,
                "content_sha256": value_sha, "value": frozen_value,
                "producer": producer, "task_id": task_id,
                "parent_artifacts": parents, "created_at": time(),
            }
            record["record_sha256"] = digest(record)
            staged[name] = (artifact_id, record)
        with self._lock:
            if expected_latest is not None and any(
                    self.latest.get(name) != artifact_id
                    for name, artifact_id in expected_latest.items()):
                raise RuntimeError(
                    "stale task result: one or more input artifacts changed during execution"
                )
            for name, (artifact_id, record) in staged.items():
                self.artifacts.setdefault(artifact_id, record)
                self.latest[name] = artifact_id
            self._persist_locked()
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

    def inputs_are_current(self, artifact_ids: dict[str, str]) -> bool:
        """Return whether every captured input is still the latest named version."""
        with self._lock:
            return all(self.latest.get(name) == artifact_id
                       for name, artifact_id in artifact_ids.items())

    def cache_get(self, fingerprint: str) -> dict[str, str] | None:
        with self._lock:
            outputs = self.task_cache.get(fingerprint)
            if outputs is None or any(aid not in self.artifacts for aid in outputs.values()):
                return None
            return dict(outputs)

    def cache_put(self, fingerprint: str, outputs: dict[str, str]) -> None:
        with self._lock:
            self.task_cache[fingerprint] = dict(outputs)
            self._persist_locked()

    def activate_cached(self, outputs: dict[str, str]) -> None:
        with self._lock:
            for name, artifact_id in outputs.items():
                self.latest[name] = artifact_id
            self._persist_locked()

    def snapshot(self) -> dict:
        with self._lock:
            return {
                "artifact_count": len(self.artifacts),
                "latest": dict(self.latest),
                "artifacts": deepcopy(list(self.artifacts.values())),
            }


class ExecutionEngine:
    def __init__(self, catalog: ProcessCatalog, workers: WorkerRegistry,
                 artifacts: ArtifactRegistry | None = None,
                 journal_path: str | Path | None = None):
        self.catalog = catalog
        self.workers = workers
        self.artifacts = artifacts or ArtifactRegistry()
        self.journal_path = Path(journal_path) if journal_path else None
        self._journal_lock = Lock()

    def _event(self, run_id: str, event: str, **fields) -> None:
        if not self.journal_path:
            return
        self.journal_path.parent.mkdir(parents=True, exist_ok=True)
        record = {"at": time(), "run_id": run_id, "event": event, **fields}
        line = json.dumps(record, ensure_ascii=False, sort_keys=True)
        with self._journal_lock:
            with self.journal_path.open("a", encoding="utf-8") as stream:
                stream.write(line + "\n")
                stream.flush()
                os.fsync(stream.fileno())

    def execute(self, plan: dict, initial_artifacts: dict[str, object] | None = None,
                max_retries: int = 1, cancelled_tasks: set[str] | None = None,
                approval_evidence: set[str] | None = None) -> dict:
        if max_retries < 0:
            raise ValueError("max_retries must be non-negative")
        if plan.get("status") != "READY":
            return {"status": "BLOCKED", "reason": "plan is not READY", "tasks": {}}
        required_approvals = sorted(set(plan.get("required_approvals", ())))
        if required_approvals:
            # This runtime has no authenticated approval verifier or trusted identity
            # root. A caller-supplied set of labels is only a declaration and must
            # never authorize execution, even when its strings match the plan.
            return {
                "status": "BLOCKED",
                "reason": (
                    "required approvals cannot be authenticated by this runtime; "
                    "caller-supplied approval labels are not evidence"
                ),
                "missing_approvals": required_approvals,
                "approval_evidence_status": "UNAUTHENTICATED_CALLER_DECLARATIONS",
                "tasks": {},
            }
        run_id = str(uuid4())
        self._event(run_id, "RUN_STARTED", goal_id=plan.get("goal_id"))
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
                acceptance = plan.get("acceptance_criteria", {})
                if not isinstance(acceptance, dict):
                    tasks[pid].update({"status": "BLOCKED", "reason": "acceptance_criteria must be an object"})
                    continue
                output_rules = {
                    name: acceptance.get(name, {})
                    for name in process.produces
                }
                runnable.append((pid, process, worker, inputs, input_ids, output_rules))
                self._event(run_id, "TASK_QUEUED", task_id=pid, capability=process.capability)

            if not runnable:
                continue
            with ThreadPoolExecutor(max_workers=len(runnable)) as pool:
                futures = {
                    pid: pool.submit(self._run_task, pid, process, worker, inputs,
                                     input_ids, output_rules, max_retries)
                    for pid, process, worker, inputs, input_ids, output_rules in runnable
                }
                for pid, future in futures.items():
                    tasks[pid] = future.result()
                    self._event(run_id, "TASK_" + tasks[pid]["status"],
                                task_id=pid, attempts=tasks[pid].get("attempts", 0),
                                outputs=tasks[pid].get("outputs", {}),
                                errors=tasks[pid].get("errors", []))

        accepted = all(t["status"] in {"ACCEPTED", "REUSED"} for t in tasks.values())
        failed = any(t["status"] == "FAILED" for t in tasks.values())
        status = "ACCEPTED" if accepted else ("FAILED" if failed else "PARTIAL")
        result = {
            "schema": "GENESIS-RUNTIME-RUN-0.7",
            "run_id": run_id,
            "status": status, "goal_id": plan.get("goal_id"),
            "tasks": tasks, "artifacts": self.artifacts.snapshot(),
        }
        self._event(run_id, "RUN_FINISHED", status=status,
                    accepted=sum(t["status"] in {"ACCEPTED", "REUSED"} for t in tasks.values()),
                    total=len(tasks))
        return result

    @staticmethod
    def _verify_output_contract(outputs: dict, rules_by_name: dict) -> None:
        for name, rules in rules_by_name.items():
            if not isinstance(rules, dict):
                raise ValueError(f"acceptance rules for {name} must be an object")
            allowed = {"type", "required_keys", "equals", "field_equals", "non_empty"}
            unknown = set(rules) - allowed
            if unknown:
                raise ValueError(f"unsupported acceptance rules for {name}: {', '.join(sorted(unknown))}")
            value = outputs[name]
            expected_type = rules.get("type")
            if expected_type == "object" and not isinstance(value, dict):
                raise ValueError(f"{name} must be an object")
            if expected_type == "string" and not isinstance(value, str):
                raise ValueError(f"{name} must be a string")
            if expected_type == "list" and not isinstance(value, list):
                raise ValueError(f"{name} must be a list")
            if "required_keys" in rules:
                if (not isinstance(rules["required_keys"], list)
                        or any(not isinstance(key, str) for key in rules["required_keys"])):
                    raise ValueError(f"{name} required_keys must be a list of strings")
                if not isinstance(value, dict):
                    raise ValueError(f"{name} required_keys needs an object")
                missing = set(rules["required_keys"]) - set(value)
                if missing:
                    raise ValueError(f"{name} missing keys: {', '.join(sorted(missing))}")
            if "equals" in rules and value != rules["equals"]:
                raise ValueError(f"{name} does not match required value")
            if "field_equals" in rules:
                field_equals = rules["field_equals"]
                if not isinstance(field_equals, dict) or not all(
                        isinstance(key, str) for key in field_equals):
                    raise ValueError(f"{name} field_equals must be an object with string keys")
                if not isinstance(value, dict):
                    raise ValueError(f"{name} field_equals needs an object")
                mismatches = {
                    key: expected for key, expected in field_equals.items()
                    if value.get(key) != expected
                }
                if mismatches:
                    raise ValueError(
                        f"{name} field verdict mismatch: {mismatches!r}"
                    )
            if rules.get("non_empty") and not value:
                raise ValueError(f"{name} must not be empty")

    def _run_task(self, task_id: str, process: ProcessSpec, worker,
                  inputs: dict, input_ids: dict, acceptance_criteria: dict,
                  max_retries: int) -> dict:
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
                self._verify_output_contract(result, acceptance_criteria)
                # A worker may run while another task/run publishes a newer input.
                # Fence the result before publication so stale work cannot overwrite
                # the latest output based on an obsolete snapshot.
                if not self.artifacts.inputs_are_current(input_ids):
                    raise RuntimeError("stale task result: one or more input artifacts changed during execution")
                output_ids = self.artifacts.publish_many(
                    result, producer=process.process_id,
                    task_id=task_id, parent_artifacts=input_ids,
                    expected_latest=input_ids,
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
                              initial_artifacts: dict[str, object] | None = None,
                              approval_evidence: set[str] | None = None) -> dict:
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
            run = self.execute(plan, max_retries=max_retries,
                               approval_evidence=approval_evidence)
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
