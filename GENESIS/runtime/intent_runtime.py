"""Small durable Intent -> DAG -> Artifact runtime for GENESIS.

The runtime is deliberately capability-bound: a task can execute only when its
named handler is registered by the host. It never evaluates code from an intent.
State and artifacts are persisted locally; accepted outputs are content-addressed.
"""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import time
import uuid
from collections import defaultdict, deque
from pathlib import Path
from typing import Any, Callable

TERMINAL = {"ACCEPTED", "FAILED", "BLOCKED"}
ALLOWED = {"DRAFT", "READY", "RUNNING", "VERIFYING", "ACCEPTED",
           "FAILED", "BLOCKED", "CANCELLED"}


class IntentError(ValueError):
    pass


def _canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def validate_intent(intent: dict[str, Any]) -> list[str]:
    if not isinstance(intent, dict) or intent.get("schema_version") != "genesis.intent.v1":
        raise IntentError("schema_version must be genesis.intent.v1")
    if not isinstance(intent.get("intent_id"), str) or not intent["intent_id"].strip():
        raise IntentError("intent_id is required")
    if not isinstance(intent.get("objective"), str) or not intent["objective"].strip():
        raise IntentError("objective is required")
    tasks = intent.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        raise IntentError("tasks must be a non-empty list")
    ids: set[str] = set()
    for i, task in enumerate(tasks):
        if not isinstance(task, dict):
            raise IntentError(f"tasks[{i}] must be an object")
        tid = task.get("id")
        if not isinstance(tid, str) or not tid.strip() or tid in ids:
            raise IntentError(f"tasks[{i}].id must be unique and non-empty")
        ids.add(tid)
        if not isinstance(task.get("capability"), str) or not task["capability"].strip():
            raise IntentError(f"{tid}.capability is required")
        deps = task.get("depends_on", [])
        if not isinstance(deps, list) or any(not isinstance(x, str) for x in deps):
            raise IntentError(f"{tid}.depends_on must be a list of task ids")
        if not isinstance(task.get("input", {}), dict):
            raise IntentError(f"{tid}.input must be an object")
    for task in tasks:
        missing = set(task.get("depends_on", [])) - ids
        if missing:
            raise IntentError(f"{task['id']} has unknown dependencies: {sorted(missing)}")
        if task["id"] in task.get("depends_on", []):
            raise IntentError(f"{task['id']} cannot depend on itself")
    return topological_order(tasks)


def topological_order(tasks: list[dict[str, Any]]) -> list[str]:
    ids = {t["id"] for t in tasks}
    indegree = {t["id"]: 0 for t in tasks}
    children: dict[str, list[str]] = defaultdict(list)
    for task in tasks:
        for dep in task.get("depends_on", []):
            if dep not in ids:
                raise IntentError(f"unknown dependency: {dep}")
            indegree[task["id"]] += 1
            children[dep].append(task["id"])
    queue = deque(sorted(k for k, v in indegree.items() if v == 0))
    order = []
    while queue:
        node = queue.popleft()
        order.append(node)
        for child in sorted(children[node]):
            indegree[child] -= 1
            if indegree[child] == 0:
                queue.append(child)
    if len(order) != len(tasks):
        raise IntentError("dependency graph contains a cycle")
    return order


class IntentRuntime:
    """Resumable sequential executor; parallel scheduling is a later adapter."""

    def __init__(self, root: str | Path):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.artifacts = self.root / "artifacts"
        self.artifacts.mkdir(exist_ok=True)
        self.db = self.root / "runtime.sqlite3"
        with self._connect() as con:
            con.execute("""CREATE TABLE IF NOT EXISTS task_runs (
                intent_id TEXT NOT NULL, task_id TEXT NOT NULL,
                status TEXT NOT NULL, artifact_hash TEXT, error TEXT,
                updated REAL NOT NULL, PRIMARY KEY(intent_id, task_id))""")
            con.execute("""CREATE TABLE IF NOT EXISTS events (
                seq INTEGER PRIMARY KEY AUTOINCREMENT, intent_id TEXT NOT NULL,
                task_id TEXT, event TEXT NOT NULL, detail TEXT NOT NULL,
                created REAL NOT NULL)""")

    def _connect(self):
        con = sqlite3.connect(self.db)
        con.row_factory = sqlite3.Row
        return con

    def _event(self, con, intent_id, task_id, event, detail=None):
        con.execute("INSERT INTO events(intent_id,task_id,event,detail,created) VALUES(?,?,?,?,?)",
                    (intent_id, task_id, event, json.dumps(detail or {}, ensure_ascii=False),
                     time.time()))

    def _set(self, con, intent_id, task_id, status, artifact_hash=None, error=None):
        if status not in ALLOWED:
            raise IntentError(f"invalid state: {status}")
        con.execute("""INSERT INTO task_runs(intent_id,task_id,status,artifact_hash,error,updated)
            VALUES(?,?,?,?,?,?) ON CONFLICT(intent_id,task_id) DO UPDATE SET
            status=excluded.status, artifact_hash=excluded.artifact_hash,
            error=excluded.error, updated=excluded.updated""",
            (intent_id, task_id, status, artifact_hash, error, time.time()))
        self._event(con, intent_id, task_id, status,
                    {"artifact_hash": artifact_hash, "error": error})

    def status(self, intent_id: str) -> dict[str, dict[str, Any]]:
        with self._connect() as con:
            rows = con.execute("SELECT * FROM task_runs WHERE intent_id=? ORDER BY task_id",
                               (intent_id,)).fetchall()
        return {r["task_id"]: dict(r) for r in rows}

    def run(self, intent: dict[str, Any],
            handlers: dict[str, Callable[[dict[str, Any]], Any]]) -> dict[str, Any]:
        order = validate_intent(intent)
        iid = intent["intent_id"]
        tasks = {t["id"]: t for t in intent["tasks"]}
        outcomes = self.status(iid)
        for tid in order:
            task = tasks[tid]
            prior = outcomes.get(tid)
            if prior and prior["status"] == "ACCEPTED":
                artifact_path = self.artifacts / prior["artifact_hash"]
                if artifact_path.is_file() and hashlib.sha256(artifact_path.read_bytes()).hexdigest() == prior["artifact_hash"]:
                    continue
                # Missing or corrupted artifact invalidates this task and descendants.
                prior = None
            deps = task.get("depends_on", [])
            current = self.status(iid)
            if any(current.get(d, {}).get("status") != "ACCEPTED" for d in deps):
                with self._connect() as con:
                    self._set(con, iid, tid, "BLOCKED", error="dependency not accepted")
                continue
            capability = task["capability"]
            handler = handlers.get(capability)
            if handler is None:
                with self._connect() as con:
                    self._set(con, iid, tid, "FAILED", error=f"capability unavailable: {capability}")
                continue
            with self._connect() as con:
                self._set(con, iid, tid, "RUNNING")
            try:
                inputs = dict(task.get("input", {}))
                inputs["dependency_artifacts"] = {
                    d: current[d]["artifact_hash"] for d in deps
                }
                with self._connect() as con:
                    self._set(con, iid, tid, "VERIFYING")
                output = handler(inputs)
                if output is None:
                    raise IntentError("handler returned no artifact")
                payload = output if isinstance(output, bytes) else _canonical(output)
                if not payload:
                    raise IntentError("handler returned an empty artifact")
                digest = hashlib.sha256(payload).hexdigest()
                target = self.artifacts / digest
                if not target.exists():
                    tmp = self.artifacts / (digest + ".tmp")
                    tmp.write_bytes(payload)
                    os.replace(tmp, target)
                with self._connect() as con:
                    self._set(con, iid, tid, "ACCEPTED", artifact_hash=digest)
            except Exception as exc:
                with self._connect() as con:
                    self._set(con, iid, tid, "FAILED", error=f"{type(exc).__name__}: {exc}")
        final = self.status(iid)
        required = set(tasks)
        accepted = {k for k, v in final.items() if v["status"] == "ACCEPTED"}
        return {"intent_id": iid, "status": "ACCEPTED" if required <= accepted else "INCOMPLETE",
                "order": order, "tasks": final,
                "artifact_root": str(self.artifacts),
                "event_count": self.event_count(iid)}

    def event_count(self, intent_id: str) -> int:
        with self._connect() as con:
            return con.execute("SELECT COUNT(*) FROM events WHERE intent_id=?",
                               (intent_id,)).fetchone()[0]
