#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fail-closed deterministic DAG dispatcher for GENESIS production.

A persisted RUNNING task after controller restart is UNKNOWN, never retried
automatically. FAILED, BLOCKED and UNKNOWN are terminal in a run ledger.
The exact canonical plan fingerprint is bound to the state file.
"""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA = "genesis-production-plan"
RUN_SCHEMA = "genesis-production-run-v1"
TERMINAL = {"SUCCEEDED", "FAILED", "BLOCKED", "UNKNOWN"}
ALLOWED_STATUSES = {"PENDING", "RUNNING", *TERMINAL}


class PlanError(ValueError):
    """The plan or its persisted execution state is invalid."""


def canonical_bytes(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def plan_fingerprint(plan: dict[str, Any]) -> str:
    return hashlib.sha256(canonical_bytes(plan)).hexdigest()


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise PlanError(f"cannot read JSON {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise PlanError(f"{path}: root must be an object")
    return value


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_plan(plan: dict[str, Any]) -> list[str]:
    if not isinstance(plan, dict) or plan.get("schema") != SCHEMA:
        raise PlanError(f"schema must be {SCHEMA!r}")
    plan_id = plan.get("plan_id")
    if not isinstance(plan_id, str) or not plan_id.strip():
        raise PlanError("plan_id must be a non-empty string")
    tasks = plan.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        raise PlanError("tasks must be a non-empty array")

    by_id: dict[str, dict[str, Any]] = {}
    for task in tasks:
        if not isinstance(task, dict):
            raise PlanError("every task must be an object")
        task_id = task.get("id")
        if not isinstance(task_id, str) or not task_id.strip() or task_id in by_id:
            raise PlanError(f"invalid or duplicate task id: {task_id!r}")
        command = task.get("command")
        if not isinstance(command, list) or not command:
            raise PlanError(f"{task_id}: command must be a non-empty argv array")
        if not all(isinstance(part, str) and part for part in command):
            raise PlanError(f"{task_id}: command arguments must be non-empty strings")
        deps = task.get("depends_on", [])
        outputs = task.get("outputs", [])
        if not isinstance(deps, list) or not all(isinstance(x, str) and x for x in deps):
            raise PlanError(f"{task_id}: depends_on must be a string array")
        if len(deps) != len(set(deps)):
            raise PlanError(f"{task_id}: duplicate dependencies are not allowed")
        if not isinstance(outputs, list) or not all(isinstance(x, str) and x for x in outputs):
            raise PlanError(f"{task_id}: outputs must be a string array")
        if len(outputs) != len(set(outputs)):
            raise PlanError(f"{task_id}: duplicate output paths are not allowed")
        timeout = task.get("timeout_sec", 3600)
        if not isinstance(timeout, int) or isinstance(timeout, bool) or timeout < 1:
            raise PlanError(f"{task_id}: timeout_sec must be a positive integer")
        by_id[task_id] = task

    for task_id, task in by_id.items():
        missing = set(task.get("depends_on", [])) - by_id.keys()
        if missing:
            raise PlanError(f"{task_id}: unknown dependencies: {sorted(missing)}")
        if task_id in task.get("depends_on", []):
            raise PlanError(f"{task_id}: task cannot depend on itself")
    return topological_order(by_id)


def topological_order(by_id: dict[str, dict[str, Any]]) -> list[str]:
    remaining = {key: set(value.get("depends_on", [])) for key, value in by_id.items()}
    ordered: list[str] = []
    while remaining:
        ready = sorted(key for key, deps in remaining.items() if not deps)
        if not ready:
            raise PlanError(f"dependency cycle among: {sorted(remaining)}")
        for key in ready:
            ordered.append(key)
            remaining.pop(key)
        for deps in remaining.values():
            deps.difference_update(ready)
    return ordered


def pipeline_is_paused(pipeline_path: Path) -> tuple[bool, str]:
    """Fail closed unless the pipeline explicitly authorizes ACTIVE execution."""
    pipeline = load_json(pipeline_path)
    status = pipeline.get("project_status")
    if status != "ACTIVE":
        return True, f"project_status={status!r}; ACTIVE required"
    freeze = pipeline.get("operational_freeze")
    if not isinstance(freeze, dict) or freeze.get("status") != "INACTIVE":
        return True, "operational_freeze is not explicitly INACTIVE"
    products = pipeline.get("products")
    if not isinstance(products, dict) or not products:
        return True, "products registry missing or empty"
    unauthorized = [
        product_id for product_id, product in products.items()
        if not isinstance(product, dict) or product.get("release_authorization") != "AUTHORIZED"
    ]
    if unauthorized:
        return True, "release authorization not explicitly AUTHORIZED for " + ", ".join(sorted(unauthorized))
    return False, "active"


@dataclass
class RunResult:
    state: dict[str, Any]
    exit_code: int


class Dispatcher:
    def __init__(self, plan: dict[str, Any], workspace: Path, state_path: Path):
        self.plan = plan
        self.workspace = workspace.resolve()
        self.state_path = state_path
        self.tasks = {task["id"]: task for task in plan["tasks"]}
        self.order = validate_plan(plan)
        self.fingerprint = plan_fingerprint(plan)
        self.state = self._load_or_initialize_state()

    def _load_or_initialize_state(self) -> dict[str, Any]:
        if not self.state_path.exists():
            return {
                "schema": RUN_SCHEMA,
                "plan_id": self.plan["plan_id"],
                "plan_sha256": self.fingerprint,
                "nodes": {},
                "events": [],
            }
        state = load_json(self.state_path)
        if state.get("schema") != RUN_SCHEMA:
            raise PlanError("run state schema mismatch; refusing to reuse state")
        if state.get("plan_id") != self.plan["plan_id"]:
            raise PlanError("run state plan_id mismatch; refusing to reuse state")
        if state.get("plan_sha256") != self.fingerprint:
            raise PlanError("run state plan fingerprint mismatch; refusing stale resume")
        if not isinstance(state.get("nodes"), dict) or not isinstance(state.get("events"), list):
            raise PlanError("run state nodes/events structure is invalid")
        for task_id, node in state["nodes"].items():
            if task_id not in self.tasks or not isinstance(node, dict):
                raise PlanError(f"run state contains unknown or invalid node: {task_id!r}")
            if node.get("status") not in ALLOWED_STATUSES:
                raise PlanError(f"run state has invalid status for {task_id}: {node.get('status')!r}")
        return state

    def event(self, kind: str, task_id: str, **details: Any) -> None:
        self.state["events"].append({
            "sequence": len(self.state["events"]) + 1,
            "at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "event": kind,
            "task_id": task_id,
            **details,
        })

    def persist(self) -> None:
        """Atomically replace state and fsync both the file and parent directory."""
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(self.state, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"
        fd, temporary_name = tempfile.mkstemp(
            prefix=self.state_path.name + ".", suffix=".tmp", dir=str(self.state_path.parent)
        )
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(payload)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary_name, self.state_path)
            directory_fd = os.open(self.state_path.parent, os.O_RDONLY)
            try:
                os.fsync(directory_fd)
            finally:
                os.close(directory_fd)
        finally:
            try:
                os.unlink(temporary_name)
            except FileNotFoundError:
                pass

    def _safe_path(self, relative: str) -> Path:
        candidate = (self.workspace / relative).resolve()
        if candidate == self.workspace or self.workspace not in candidate.parents:
            raise PlanError(f"path escapes workspace or names workspace itself: {relative}")
        return candidate

    def _outputs(self, task: dict[str, Any]) -> list[dict[str, Any]]:
        found = []
        for relative in task.get("outputs", []):
            path = self._safe_path(relative)
            if not path.is_file() or path.stat().st_size == 0:
                raise RuntimeError(f"required output missing or empty: {relative}")
            found.append({"path": relative, "sha256": sha256_file(path), "bytes": path.stat().st_size})
        return found

    def _run_command(self, task: dict[str, Any]) -> tuple[int, str]:
        result = subprocess.run(
            task["command"], cwd=self.workspace, capture_output=True, text=True,
            timeout=task.get("timeout_sec", 3600), shell=False, env=os.environ.copy(),
        )
        return result.returncode, (result.stdout + "\n" + result.stderr)[-12000:]

    def _recover_interrupted_nodes(self) -> None:
        changed = False
        for task_id, node in self.state["nodes"].items():
            if node.get("status") == "RUNNING":
                node.update(
                    status="UNKNOWN",
                    reason="controller restarted while task was RUNNING; side-effect outcome is unknown",
                )
                self.event("UNKNOWN_AFTER_RESTART", task_id, reason=node["reason"])
                changed = True
        if changed:
            self.persist()

    def _reconcile_succeeded_artifacts(self) -> None:
        """Recheck persisted output evidence before trusting a prior success."""
        changed = False
        for task_id, node in self.state["nodes"].items():
            if node.get("status") != "SUCCEEDED":
                continue
            declared = self.tasks[task_id].get("outputs", [])
            artifacts = node.get("artifacts")
            reason = None
            if not isinstance(artifacts, list):
                reason = "persisted success has no valid artifact evidence list"
            elif [item.get("path") for item in artifacts if isinstance(item, dict)] != declared:
                reason = "persisted artifact paths do not match the plan outputs"
            else:
                for artifact in artifacts:
                    if not isinstance(artifact, dict):
                        reason = "persisted artifact evidence entry is malformed"
                        break
                    relative = artifact.get("path")
                    digest = artifact.get("sha256")
                    size = artifact.get("bytes")
                    if (
                        not isinstance(relative, str)
                        or not isinstance(digest, str)
                        or len(digest) != 64
                        or any(char not in "0123456789abcdef" for char in digest)
                        or not isinstance(size, int)
                        or isinstance(size, bool)
                        or size <= 0
                    ):
                        reason = "persisted artifact evidence fields are malformed"
                        break
                    try:
                        path = self._safe_path(relative)
                        if not path.is_file() or path.stat().st_size != size:
                            reason = f"artifact missing or size changed: {relative}"
                            break
                        if sha256_file(path) != digest:
                            reason = f"artifact hash changed: {relative}"
                            break
                    except (OSError, PlanError) as exc:
                        reason = f"artifact path cannot be verified: {relative}: {exc}"
                        break
            if reason:
                node.update(status="UNKNOWN", reason=reason)
                self.event("UNKNOWN_ARTIFACT_RECONCILIATION", task_id, reason=reason)
                changed = True
        if changed:
            self.persist()

    def _reconcile_succeeded_nodes(self) -> None:
        """Re-hash accepted outputs before reuse; invalidate dependants on drift."""
        changed = False
        for task_id in self.order:
            node = self.state["nodes"].get(task_id)
            if not isinstance(node, dict) or node.get("status") != "SUCCEEDED":
                continue

            failed_dependencies = [
                dep for dep in self.tasks[task_id].get("depends_on", [])
                if self.state["nodes"].get(dep, {}).get("status") != "SUCCEEDED"
            ]
            reason = None
            event_name = "UNKNOWN_DEPENDENCY_RECONCILIATION"
            if failed_dependencies:
                reason = "upstream task result is not verified: " + ", ".join(failed_dependencies)
            else:
                event_name = "UNKNOWN_ARTIFACT_RECONCILIATION"
                try:
                    expected = node.get("artifacts")
                    observed = self._outputs(self.tasks[task_id])
                    if not isinstance(expected, list):
                        reason = "artifact evidence missing or size changed"
                    else:
                        expected_by_path = {
                            item.get("path"): item for item in expected if isinstance(item, dict)
                        }
                        observed_by_path = {item["path"]: item for item in observed}
                        if set(expected_by_path) != set(observed_by_path):
                            reason = "artifact missing or size changed"
                        else:
                            for path, current in observed_by_path.items():
                                prior = expected_by_path[path]
                                if prior.get("bytes") != current["bytes"]:
                                    reason = f"artifact missing or size changed: {path}"
                                    break
                                if prior.get("sha256") != current["sha256"]:
                                    reason = f"artifact hash changed: {path}"
                                    break
                except Exception as exc:
                    reason = f"artifact missing or size changed: {exc}"

            if reason:
                node.update(status="UNKNOWN", reason=reason)
                self.event(event_name, task_id, reason=reason)
                changed = True

        if changed:
            self.persist()

    def run(self) -> RunResult:
        """Serialize controllers and reload state only after acquiring the lock."""
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        lock_path = self.state_path.with_name(self.state_path.name + ".lock")
        lock_fd = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o600)
        try:
            fcntl.flock(lock_fd, fcntl.LOCK_EX)
            # Another controller may have completed while this instance waited.
            self.state = self._load_or_initialize_state()
            return self._run_locked()
        finally:
            fcntl.flock(lock_fd, fcntl.LOCK_UN)
            os.close(lock_fd)

    def _run_locked(self) -> RunResult:
        self._recover_interrupted_nodes()
        self._reconcile_succeeded_nodes()
        for task_id in self.order:
            task = self.tasks[task_id]
            node = self.state["nodes"].setdefault(task_id, {"status": "PENDING", "attempts": 0})
            status = node.get("status")
            if status in TERMINAL:
                continue
            if status != "PENDING":
                raise PlanError(f"{task_id}: unexpected resumable status {status!r}")

            failed_deps = [
                dep for dep in task.get("depends_on", [])
                if self.state["nodes"].get(dep, {}).get("status") != "SUCCEEDED"
            ]
            if failed_deps:
                node.update(status="BLOCKED", reason="dependencies not successful: " + ", ".join(failed_deps))
                self.event("BLOCKED", task_id, reason=node["reason"])
                self.persist()
                continue

            node.update(status="RUNNING", started_at_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
            node["attempts"] = int(node.get("attempts", 0)) + 1
            self.event("STARTED", task_id, attempt=node["attempts"])
            self.persist()

            try:
                code, log = self._run_command(task)
                node["log_tail"] = log
                if code != 0:
                    node.update(status="FAILED", reason=f"command exited {code}", exit_code=code)
                    self.event("FAILED", task_id, exit_code=code)
                else:
                    node["artifacts"] = self._outputs(task)
                    node.update(
                        status="SUCCEEDED",
                        finished_at_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                        exit_code=0,
                    )
                    self.event("SUCCEEDED", task_id, artifacts=node["artifacts"])
            except subprocess.TimeoutExpired as exc:
                node.update(
                    status="UNKNOWN",
                    reason=f"command timed out after {task.get('timeout_sec', 3600)}s; side effects may have occurred",
                    log_tail=str(exc)[-12000:],
                )
                self.event("UNKNOWN_TIMEOUT", task_id, reason=node["reason"])
            except Exception as exc:
                node.update(status="FAILED", reason=f"{type(exc).__name__}: {exc}")
                self.event("FAILED", task_id, reason=node["reason"])
            self.persist()

        statuses = [self.state["nodes"].get(task_id, {}).get("status") for task_id in self.order]
        return RunResult(self.state, 0 if all(status == "SUCCEEDED" for status in statuses) else 1)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--workspace", type=Path, default=Path.cwd())
    parser.add_argument("--pipeline", type=Path, default=Path(__file__).with_name("PRODUCTION_PIPELINE.json"))
    parser.add_argument("--state", type=Path, default=Path(".genesis/run.json"))
    parser.add_argument("--plan-only", action="store_true", help="validate and print order; never execute")
    args = parser.parse_args(argv)
    try:
        plan = load_json(args.plan)
        order = validate_plan(plan)
        print("EXECUTION ORDER:", " -> ".join(order))
        if args.plan_only:
            return 0
        paused, reason = pipeline_is_paused(args.pipeline)
        if paused:
            print(f"EXECUTION REFUSED: production freeze active ({reason}). Plan validation is allowed; execution is not.")
            return 3
        state_path = args.state if args.state.is_absolute() else args.workspace / args.state
        result = Dispatcher(plan, args.workspace, state_path).run()
        print(json.dumps(result.state, ensure_ascii=False, indent=2))
        return result.exit_code
    except (PlanError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
