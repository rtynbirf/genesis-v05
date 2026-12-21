#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Deterministic DAG dispatcher for GENESIS production.

The dispatcher is deliberately separate from media executors. It validates a
plan, schedules ready nodes, records artifact hashes, and can spawn a recovery
node with a different command. It never overrides project freeze or human gates.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

SCHEMA = "genesis-production-plan"
TERMINAL = {"SUCCEEDED", "FAILED", "BLOCKED"}
ALLOWED_STATUSES = {"PENDING", "RUNNING", "SUCCEEDED", "FAILED", "BLOCKED"}


class PlanError(ValueError):
    pass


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
    if plan.get("schema") != SCHEMA:
        raise PlanError(f"schema must be {SCHEMA!r}")
    tasks = plan.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        raise PlanError("tasks must be a non-empty array")
    by_id: dict[str, dict[str, Any]] = {}
    for task in tasks:
        if not isinstance(task, dict):
            raise PlanError("every task must be an object")
        task_id = task.get("id")
        if not isinstance(task_id, str) or not task_id or task_id in by_id:
            raise PlanError(f"invalid or duplicate task id: {task_id!r}")
        if not isinstance(task.get("command"), list) or not task["command"]:
            raise PlanError(f"{task_id}: command must be a non-empty argv array")
        if not all(isinstance(part, str) and part for part in task["command"]):
            raise PlanError(f"{task_id}: command arguments must be non-empty strings")
        deps = task.get("depends_on", [])
        outputs = task.get("outputs", [])
        if not isinstance(deps, list) or not all(isinstance(x, str) for x in deps):
            raise PlanError(f"{task_id}: depends_on must be a string array")
        if not isinstance(outputs, list) or not all(isinstance(x, str) for x in outputs):
            raise PlanError(f"{task_id}: outputs must be a string array")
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
    pipeline = load_json(pipeline_path)
    paused = pipeline.get("project_status") == "PAUSED"
    if paused:
        return True, "project_status=PAUSED"
    products = pipeline.get("products", {})
    suspended = [
        product_id for product_id, product in products.items()
        if product.get("release_authorization") == "SUSPENDED"
    ]
    if suspended:
        return True, "release_authorization=SUSPENDED for " + ", ".join(sorted(suspended))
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
        self.state = load_json(state_path) if state_path.exists() else {
            "schema": "genesis-production-run",
            "plan_id": plan.get("plan_id", "unnamed"),
            "nodes": {},
            "events": [],
        }

    def event(self, kind: str, task_id: str, **details: Any) -> None:
        self.state.setdefault("events", []).append({
            "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "event": kind, "task_id": task_id, **details,
        })

    def persist(self) -> None:
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.state_path.with_suffix(self.state_path.suffix + ".tmp")
        tmp.write_text(json.dumps(self.state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        tmp.replace(self.state_path)

    def _safe_path(self, relative: str) -> Path:
        candidate = (self.workspace / relative).resolve()
        if candidate != self.workspace and self.workspace not in candidate.parents:
            raise PlanError(f"path escapes workspace: {relative}")
        return candidate

    def _outputs(self, task: dict[str, Any]) -> list[dict[str, str]]:
        found = []
        for relative in task.get("outputs", []):
            path = self._safe_path(relative)
            if not path.is_file() or path.stat().st_size == 0:
                raise RuntimeError(f"required output missing or empty: {relative}")
            found.append({"path": relative, "sha256": sha256_file(path), "bytes": str(path.stat().st_size)})
        return found

    def _run_command(self, task: dict[str, Any]) -> tuple[int, str]:
        command = task["command"]
        timeout = int(task.get("timeout_sec", 3600))
        result = subprocess.run(
            command, cwd=self.workspace, capture_output=True, text=True,
            timeout=timeout, shell=False, env=os.environ.copy(),
        )
        return result.returncode, (result.stdout + "\n" + result.stderr)[-12000:]

    def run(self) -> RunResult:
        for task_id in self.order:
            task = self.tasks[task_id]
            node = self.state["nodes"].setdefault(task_id, {"status": "PENDING", "attempts": 0})
            if node.get("status") == "SUCCEEDED":
                continue
            failed_deps = [
                dep for dep in task.get("depends_on", [])
                if self.state["nodes"].get(dep, {}).get("status") != "SUCCEEDED"
            ]
            if failed_deps:
                node.update(status="BLOCKED", reason="dependencies not successful: " + ", ".join(failed_deps))
                self.event("BLOCKED", task_id, reason=node["reason"])
                self.persist()
                continue
            node.update(status="RUNNING", started_at=time.time())
            node["attempts"] = int(node.get("attempts", 0)) + 1
            self.event("STARTED", task_id, attempt=node["attempts"])
            self.persist()
            try:
                code, log = self._run_command(task)
                node["log_tail"] = log
                if code != 0:
                    raise RuntimeError(f"command exited {code}")
                node["artifacts"] = self._outputs(task)
                node.update(status="SUCCEEDED", finished_at=time.time(), exit_code=0)
                self.event("SUCCEEDED", task_id, artifacts=node["artifacts"])
            except Exception as exc:
                node.update(status="FAILED", finished_at=time.time(), reason=str(exc))
                self.event("FAILED", task_id, reason=str(exc))
            self.persist()
        statuses = [self.state["nodes"].get(task_id, {}).get("status") for task_id in self.order]
        return RunResult(self.state, 0 if all(x == "SUCCEEDED" for x in statuses) else 1)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--workspace", type=Path, default=Path.cwd())
    parser.add_argument("--pipeline", type=Path, default=Path(__file__).with_name("PRODUCTION_PIPELINE.json"))
    parser.add_argument("--state", type=Path, default=Path(".genesis/run.json"))
    parser.add_argument("--plan-only", action="store_true", help="validate and print execution order; do not execute")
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
        result = Dispatcher(plan, args.workspace, args.state).run()
        print(json.dumps(result.state, ensure_ascii=False, indent=2))
        return result.exit_code
    except (PlanError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
