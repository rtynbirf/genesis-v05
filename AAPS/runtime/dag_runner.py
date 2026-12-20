"""AAPS experimental durable DAG runner.

This is an isolated orchestration prototype. It does not read or mutate GENESIS
production state, render media, publish, or bypass project approvals.
Handlers are explicitly registered Python callables; no shell execution occurs.
"""
from __future__ import annotations

import hashlib
import json
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from pathlib import Path
from typing import Callable, Mapping, Any


class RuntimeErrorContract(ValueError):
    pass


Handler = Callable[[dict[str, Any], Path], Mapping[str, bytes]]


def canonical_hash(value: Any) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


class DurableDagRunner:
    """Execute a validated DAG with append-only journal and content-addressed artifacts."""

    def __init__(self, root: str | Path, handlers: Mapping[str, Handler], max_workers: int = 4):
        if max_workers < 1:
            raise RuntimeErrorContract("max_workers must be >= 1")
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.artifacts = self.root / "artifacts"
        self.artifacts.mkdir(exist_ok=True)
        self.journal = self.root / "events.jsonl"
        self.handlers = dict(handlers)
        self.max_workers = max_workers
        self._lock = threading.Lock()

    def _event(self, event: dict[str, Any]) -> None:
        record = {"at": time.time(), **event}
        line = json.dumps(record, ensure_ascii=False, sort_keys=True)
        with self._lock:
            with self.journal.open("a", encoding="utf-8") as stream:
                stream.write(line + "\n")
                stream.flush()
                os.fsync(stream.fileno())

    def _history(self) -> dict[str, dict[str, Any]]:
        state: dict[str, dict[str, Any]] = {}
        if not self.journal.exists():
            return state
        for line in self.journal.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            event = json.loads(line)
            task_id = event.get("task_id")
            if not task_id:
                continue
            if event["event"] in {"task_succeeded", "task_failed"}:
                state[task_id] = event
        return state

    def _validate(self, spec: dict[str, Any]) -> tuple[dict[str, dict[str, Any]], dict[str, set[str]]]:
        if spec.get("schema_version") != "aaps.run.v1":
            raise RuntimeErrorContract("schema_version must be aaps.run.v1")
        tasks = spec.get("tasks")
        if not isinstance(tasks, list) or not tasks:
            raise RuntimeErrorContract("tasks must be a non-empty list")
        by_id: dict[str, dict[str, Any]] = {}
        deps: dict[str, set[str]] = {}
        for task in tasks:
            if not isinstance(task, dict):
                raise RuntimeErrorContract("each task must be an object")
            task_id, handler = task.get("id"), task.get("handler")
            if not isinstance(task_id, str) or not task_id.strip() or task_id in by_id:
                raise RuntimeErrorContract(f"invalid or duplicate task id: {task_id!r}")
            if handler not in self.handlers:
                raise RuntimeErrorContract(f"handler is not registered: {handler!r}")
            inputs = task.get("inputs", {})
            requires = task.get("depends_on", [])
            if not isinstance(inputs, dict) or not isinstance(requires, list):
                raise RuntimeErrorContract(f"{task_id}: inputs must be object and depends_on list")
            if any(not isinstance(x, str) for x in requires):
                raise RuntimeErrorContract(f"{task_id}: dependency IDs must be strings")
            by_id[task_id] = task
            deps[task_id] = set(requires)
        for task_id, parents in deps.items():
            missing = parents - by_id.keys()
            if missing:
                raise RuntimeErrorContract(f"{task_id}: unknown dependencies {sorted(missing)}")
            if task_id in parents:
                raise RuntimeErrorContract(f"{task_id}: self dependency")
        remaining = {k: set(v) for k, v in deps.items()}
        order = []
        while remaining:
            ready = sorted(k for k, v in remaining.items() if not v)
            if not ready:
                raise RuntimeErrorContract(f"dependency cycle among {sorted(remaining)}")
            order.extend(ready)
            for key in ready:
                remaining.pop(key)
            for value in remaining.values():
                value.difference_update(ready)
        return by_id, deps

    def _valid_success(self, event: dict[str, Any], fingerprint: str) -> bool:
        if event.get("fingerprint") != fingerprint:
            return False
        for item in event.get("artifacts", []):
            path = self.root / item["path"]
            if not path.is_file():
                return False
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if digest != item["sha256"]:
                return False
        return True

    def _run_one(self, task: dict[str, Any]) -> dict[str, Any]:
        task_id = task["id"]
        fingerprint = canonical_hash(task)
        self._event({"event": "task_started", "task_id": task_id, "fingerprint": fingerprint})
        try:
            produced = self.handlers[task["handler"]](dict(task.get("inputs", {})), self.root)
            if not isinstance(produced, Mapping):
                raise RuntimeErrorContract("handler must return a mapping of relative paths to bytes")
            artifacts = []
            for rel, content in sorted(produced.items()):
                rel_path = Path(rel)
                if rel_path.is_absolute() or ".." in rel_path.parts or not rel_path.parts:
                    raise RuntimeErrorContract(f"unsafe artifact path: {rel!r}")
                if not isinstance(content, bytes):
                    raise RuntimeErrorContract(f"artifact {rel!r} must be bytes")
                target = self.artifacts / task_id / rel_path
                target.parent.mkdir(parents=True, exist_ok=True)
                temp = target.with_suffix(target.suffix + ".tmp")
                temp.write_bytes(content)
                os.replace(temp, target)
                digest = hashlib.sha256(content).hexdigest()
                artifacts.append({"path": str(target.relative_to(self.root)), "sha256": digest, "size": len(content)})
            result = {"event": "task_succeeded", "task_id": task_id,
                      "fingerprint": fingerprint, "artifacts": artifacts}
            self._event(result)
            return result
        except Exception as exc:
            result = {"event": "task_failed", "task_id": task_id,
                      "fingerprint": fingerprint, "error": f"{type(exc).__name__}: {exc}"}
            self._event(result)
            return result

    def run(self, spec: dict[str, Any]) -> dict[str, Any]:
        by_id, deps = self._validate(spec)
        history = self._history()
        fingerprints = {k: canonical_hash(v) for k, v in by_id.items()}
        completed = {
            k for k, event in history.items()
            if k in by_id and event["event"] == "task_succeeded"
            and self._valid_success(event, fingerprints[k])
        }
        failed = {k for k, event in history.items()
                  if k in by_id and event["event"] == "task_failed"
                  and k not in completed and event.get("fingerprint") == fingerprints[k]}
        running: dict[Any, str] = {}
        results: dict[str, dict[str, Any]] = {}
        with ThreadPoolExecutor(max_workers=self.max_workers) as pool:
            while len(completed) + len(failed) < len(by_id):
                ready = [k for k in sorted(by_id)
                         if k not in completed and k not in failed and k not in running.values()
                         and deps[k] <= completed]
                while ready and len(running) < self.max_workers:
                    key = ready.pop(0)
                    future = pool.submit(self._run_one, by_id[key])
                    running[future] = key
                if not running:
                    blocked = sorted(set(by_id) - completed - failed)
                    for key in blocked:
                        self._event({"event": "task_blocked", "task_id": key,
                                     "reason": "dependency failed or unavailable"})
                    break
                done, _ = wait(running, return_when=FIRST_COMPLETED)
                for future in done:
                    key = running.pop(future)
                    result = future.result()
                    results[key] = result
                    if result["event"] == "task_succeeded":
                        completed.add(key)
                    else:
                        failed.add(key)
        status = "SUCCEEDED" if len(completed) == len(by_id) else ("FAILED" if failed else "BLOCKED")
        return {"status": status, "completed": sorted(completed), "failed": sorted(failed),
                "blocked": sorted(set(by_id) - completed - failed), "results": results}
