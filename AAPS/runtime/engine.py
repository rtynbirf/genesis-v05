"""AAPS bounded execution runtime (MVP).

This module executes only explicitly registered capabilities. It does not interpret
natural-language intent, launch shell commands, or grant release authority.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
from typing import Any, Callable


class PlanError(ValueError):
    pass


class ExecutionError(RuntimeError):
    pass


def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(value: Any) -> str:
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class Artifact:
    artifact_id: str
    task_id: str
    media_type: str
    payload: Any
    sha256: str


@dataclass(frozen=True)
class TaskResult:
    task_id: str
    state: str
    artifact: Artifact | None
    error: str | None = None


class AAPSRuntime:
    """Small deterministic DAG executor with an append-only in-memory event trace."""

    TERMINAL = {"ACCEPTED", "FAILED", "BLOCKED"}

    def __init__(
        self,
        capabilities: dict[str, Callable[[dict[str, Any]], Any]],
        verifiers: dict[str, Callable[[Any], bool]] | None = None,
    ):
        self.capabilities = dict(capabilities)
        self.verifiers = dict(verifiers or {})
        self.events: list[dict[str, Any]] = []
        self._results: dict[str, TaskResult] = {}

    def _event(self, event_type: str, **fields: Any) -> None:
        self.events.append({
            "sequence": len(self.events) + 1,
            "at": datetime.now(timezone.utc).isoformat(),
            "type": event_type,
            **fields,
        })

    @staticmethod
    def validate(plan: dict[str, Any]) -> list[str]:
        if not isinstance(plan, dict) or plan.get("schema_version") != "aaps.execution-plan.v1":
            raise PlanError("unsupported or missing plan schema_version")
        tasks = plan.get("tasks")
        if not isinstance(tasks, list) or not tasks:
            raise PlanError("tasks must be a non-empty list")
        ids: set[str] = set()
        by_id: dict[str, dict[str, Any]] = {}
        for task in tasks:
            if not isinstance(task, dict):
                raise PlanError("each task must be an object")
            task_id = task.get("id")
            capability = task.get("capability")
            if not isinstance(task_id, str) or not task_id.strip() or task_id in ids:
                raise PlanError(f"invalid or duplicate task id: {task_id!r}")
            if not isinstance(capability, str) or not capability.strip():
                raise PlanError(f"{task_id}: capability is required")
            deps = task.get("depends_on", [])
            if not isinstance(deps, list) or any(not isinstance(d, str) for d in deps):
                raise PlanError(f"{task_id}: depends_on must be a list of task IDs")
            if task_id in deps:
                raise PlanError(f"{task_id}: self-dependency is forbidden")
            ids.add(task_id)
            by_id[task_id] = task
        for task_id, task in by_id.items():
            missing = set(task.get("depends_on", [])) - ids
            if missing:
                raise PlanError(f"{task_id}: unknown dependencies {sorted(missing)}")
        indegree = {task_id: 0 for task_id in ids}
        outgoing = {task_id: [] for task_id in ids}
        for task_id, task in by_id.items():
            for dep in task.get("depends_on", []):
                indegree[task_id] += 1
                outgoing[dep].append(task_id)
        ready = sorted(k for k, v in indegree.items() if v == 0)
        order: list[str] = []
        while ready:
            current = ready.pop(0)
            order.append(current)
            for child in sorted(outgoing[current]):
                indegree[child] -= 1
                if indegree[child] == 0:
                    ready.append(child)
                    ready.sort()
        if len(order) != len(ids):
            raise PlanError("dependency graph contains a cycle")
        return order

    def run(self, plan: dict[str, Any]) -> dict[str, Any]:
        order = self.validate(plan)
        tasks = {task["id"]: task for task in plan["tasks"]}
        self._event("PLAN_ACCEPTED", plan_digest=digest(plan), task_count=len(tasks))
        for task_id in order:
            task = tasks[task_id]
            capability = task["capability"]
            missing = [d for d in task.get("depends_on", [])
                       if self._results[d].state != "ACCEPTED"]
            if missing:
                result = TaskResult(task_id, "BLOCKED", None, f"dependencies not accepted: {missing}")
                self._results[task_id] = result
                self._event("TASK_BLOCKED", task_id=task_id, reason=result.error)
                continue
            if capability not in self.capabilities:
                result = TaskResult(task_id, "FAILED", None, f"unregistered capability: {capability}")
                self._results[task_id] = result
                self._event("TASK_FAILED", task_id=task_id, reason=result.error)
                continue
            inputs = dict(task.get("inputs", {}))
            inputs["dependency_artifacts"] = {
                dep: self._results[dep].artifact.sha256 for dep in task.get("depends_on", [])
            }
            input_digest = digest(inputs)
            self._event("TASK_STARTED", task_id=task_id, capability=capability,
                        input_digest=input_digest)
            try:
                payload = self.capabilities[capability](inputs)
                verifier_name = task.get("verifier")
                if verifier_name:
                    verifier = self.verifiers.get(verifier_name)
                    if verifier is None:
                        raise ExecutionError(f"unregistered verifier: {verifier_name}")
                    if verifier(payload) is not True:
                        raise ExecutionError(f"verification failed: {verifier_name}")
                artifact = Artifact(
                    artifact_id=f"{task_id}:{digest(payload)[:16]}",
                    task_id=task_id,
                    media_type=task.get("output_media_type", "application/json"),
                    payload=payload,
                    sha256=digest(payload),
                )
                result = TaskResult(task_id, "ACCEPTED", artifact)
                self._results[task_id] = result
                self._event("ARTIFACT_ACCEPTED", task_id=task_id,
                            artifact_id=artifact.artifact_id, sha256=artifact.sha256)
            except Exception as exc:
                result = TaskResult(task_id, "FAILED", None, f"{type(exc).__name__}: {exc}")
                self._results[task_id] = result
                self._event("TASK_FAILED", task_id=task_id, reason=result.error)
        summary = {
            "accepted": sum(r.state == "ACCEPTED" for r in self._results.values()),
            "failed": sum(r.state == "FAILED" for r in self._results.values()),
            "blocked": sum(r.state == "BLOCKED" for r in self._results.values()),
            "results": {
                key: {"state": value.state, "artifact": (
                    {"artifact_id": value.artifact.artifact_id,
                     "media_type": value.artifact.media_type,
                     "sha256": value.artifact.sha256}
                    if value.artifact else None
                ), "error": value.error}
                for key, value in self._results.items()
            },
            "events": list(self.events),
        }
        self._event("RUN_FINISHED", accepted=summary["accepted"],
                    failed=summary["failed"], blocked=summary["blocked"])
        summary["events"] = list(self.events)
        return summary
