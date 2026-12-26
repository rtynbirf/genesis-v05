#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.9 — distributed queues, shared-storage leases and release gate.

Additive layer over GENESIS v0.6/v0.7 contracts. The planning and artifact
semantics of runtime_v06 are preserved; this module coordinates several OS
processes that share one storage root:

- A durable queue in SQLite (WAL): tasks of a READY plan become rows.
- Atomic claim: exactly one claimant wins a task; RUNNING tasks carry a
  lease with TTL. A dead worker's lease expires and another worker takes
  the task over (attempt counter grows).
- Fenced completion: only the live lease owner with the exact monotonic claim
  generation can publish; stale or foreign generations are rejected and journalled.
  External side effects still require provider-side idempotency/fencing.
- Failures are bounded: requeue up to max_attempts, then FAILED.
- Content-addressed JSON artifacts (same id formula as runtime_v06) and an
  append-only event journal live in the same store.
- A fail-closed release gate re-verifies record integrity and QA verdicts
  before a goal is declared released.

Scope is honest: this coordinates processes on one shared filesystem. A
networked multi-host store is a later task. stdlib only.
"""
from __future__ import annotations

from contextlib import closing
import hashlib
import json
import sqlite3
import sys
from pathlib import Path
from time import monotonic, sleep, time
from typing import Callable

from engine_v0_2 import canonical, digest
from runtime_v06 import ExecutionEngine, WorkerRegistry

STORE_SCHEMA = "GENESIS-DISTRIBUTED-STORE-3"
RUN_SCHEMA = "GENESIS-RUNTIME-RUN-0.9.1"
RELEASE_SCHEMA = "GENESIS-RELEASE-MANIFEST-2"
DERIVATION_SCHEMA = "GENESIS-DERIVATION-1"
EXECUTION_DESCRIPTOR_SCHEMA = "GENESIS-EXECUTION-DESCRIPTOR-1"
INVALIDATION_SCHEMA = "GENESIS-DERIVATION-INVALIDATION-1"

BUSY_TIMEOUT_MS = 20000

_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS tasks (
  process_id   TEXT PRIMARY KEY,
  capability   TEXT NOT NULL,
  requires     TEXT NOT NULL,
  produces     TEXT NOT NULL,
  resources    TEXT NOT NULL,
  acceptance   TEXT NOT NULL,
  status       TEXT NOT NULL,
  attempt      INTEGER NOT NULL DEFAULT 0,
  max_attempts INTEGER NOT NULL,
  claim_owner  TEXT,
  claim_expires REAL,
  claim_inputs TEXT,
  claim_generation INTEGER NOT NULL DEFAULT 0,
  execution_descriptor TEXT NOT NULL DEFAULT '{}',
  last_error   TEXT,
  spawned_by   TEXT,
  created_at   REAL NOT NULL,
  updated_at   REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS artifacts (
  name             TEXT NOT NULL,
  artifact_id      TEXT NOT NULL,
  content_sha256   TEXT NOT NULL,
  producer         TEXT NOT NULL,
  task_id          TEXT,
  parent_artifacts TEXT NOT NULL,
  value            TEXT NOT NULL,
  record_sha256    TEXT NOT NULL,
  created_at       REAL NOT NULL,
  PRIMARY KEY (name, artifact_id)
);
CREATE TABLE IF NOT EXISTS derivations (
  name TEXT NOT NULL,
  derivation_id TEXT NOT NULL,
  artifact_id TEXT NOT NULL,
  producer TEXT NOT NULL,
  task_id TEXT,
  parent_revisions TEXT NOT NULL,
  execution_descriptor TEXT NOT NULL,
  derivation_sha256 TEXT NOT NULL,
  created_at REAL NOT NULL,
  PRIMARY KEY (name, derivation_id)
);
CREATE INDEX IF NOT EXISTS idx_derivations_artifact
  ON derivations(name, artifact_id);
CREATE TABLE IF NOT EXISTS derivation_invalidations (
  invalidation_id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  derivation_id TEXT NOT NULL,
  cause_name TEXT NOT NULL,
  cause_derivation_id TEXT NOT NULL,
  created_at REAL NOT NULL,
  record_sha256 TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS latest (
  name        TEXT PRIMARY KEY,
  artifact_id TEXT NOT NULL,
  derivation_id TEXT
);
CREATE TABLE IF NOT EXISTS events (
  seq    INTEGER PRIMARY KEY AUTOINCREMENT,
  at     REAL NOT NULL,
  event  TEXT NOT NULL,
  fields TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status, created_at);
"""


def _connect(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path), timeout=BUSY_TIMEOUT_MS / 1000.0)
    conn.execute(f"PRAGMA busy_timeout={BUSY_TIMEOUT_MS}")
    conn.execute("PRAGMA synchronous=FULL")
    return conn


class DistributedStore:
    """Durable shared queue, artifact registry and journal on one filesystem."""

    def __init__(self, root: str | Path):
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.db_path = self.root / "state.db"
        with closing(_connect(self.db_path)) as conn:
            conn.execute("PRAGMA journal_mode=WAL")
            conn.executescript(_SCHEMA_SQL)
            # Additive migrations preserve existing content IDs and manifests.
            task_columns = {row[1] for row in conn.execute("PRAGMA table_info(tasks)")}
            for column, declaration in (
                ("claim_inputs", "TEXT"),
                ("claim_generation", "INTEGER NOT NULL DEFAULT 0"),
                ("execution_descriptor", "TEXT NOT NULL DEFAULT '{}'"),
                ("spawned_by", "TEXT"),
            ):
                if column not in task_columns:
                    conn.execute(f"ALTER TABLE tasks ADD COLUMN {column} {declaration}")
            latest_columns = {row[1] for row in conn.execute("PRAGMA table_info(latest)")}
            if "derivation_id" not in latest_columns:
                conn.execute("ALTER TABLE latest ADD COLUMN derivation_id TEXT")
            self._backfill_derivations(conn)
            created = conn.execute(
                "SELECT COUNT(*) FROM events WHERE event='STORE_CREATED'"
            ).fetchone()[0]
            if not created:
                conn.execute(
                    "INSERT INTO events(at, event, fields) VALUES (?,?,?)",
                    (time(), "STORE_CREATED",
                     canonical({"schema": STORE_SCHEMA, "root": str(self.root)})),
                )
            else:
                created_fields = conn.execute(
                    "SELECT fields FROM events WHERE event='STORE_CREATED' ORDER BY seq LIMIT 1"
                ).fetchone()
                initial_schema = (
                    json.loads(created_fields[0]).get("schema", "UNKNOWN_LEGACY_SCHEMA")
                    if created_fields else "UNKNOWN_LEGACY_SCHEMA"
                )
                upgrades = [
                    json.loads(row[0]).get("to_schema")
                    for row in conn.execute(
                        "SELECT fields FROM events WHERE event='STORE_SCHEMA_UPGRADED' ORDER BY seq"
                    )
                ]
                previous_schema = upgrades[-1] if upgrades else initial_schema
                if previous_schema != STORE_SCHEMA:
                    self._event(
                        conn, "STORE_SCHEMA_UPGRADED",
                        from_schema=previous_schema,
                        to_schema=STORE_SCHEMA,
                        migrations=[
                            "tasks.claim_inputs",
                            "tasks.claim_generation",
                            "tasks.execution_descriptor",
                            "latest.derivation_id",
                            "derivations",
                            "derivation_invalidations",
                            "tasks.spawned_by",
                        ],
                    )
            conn.commit()

    @staticmethod
    def _derivation_id(name: str, artifact_id: str, producer: str,
                       task_id: str | None, parent_revisions: dict,
                       execution_descriptor: dict) -> str:
        return digest({
            "schema": DERIVATION_SCHEMA,
            "name": name,
            "artifact_id": artifact_id,
            "producer": producer,
            "task_id": task_id,
            "parent_revisions": parent_revisions,
            "execution_descriptor": execution_descriptor,
        })

    @staticmethod
    def _derivation_record(name: str, derivation_id: str, artifact_id: str,
                           producer: str, task_id: str | None,
                           parent_revisions: dict, execution_descriptor: dict,
                           created_at: float) -> dict:
        return {
            "derivation_id": derivation_id,
            "name": name,
            "artifact_id": artifact_id,
            "producer": producer,
            "task_id": task_id,
            "parent_revisions": parent_revisions,
            "execution_descriptor": execution_descriptor,
            "created_at": created_at,
        }

    @classmethod
    def _backfill_derivations(cls, conn: sqlite3.Connection) -> None:
        """Give each legacy content record an explicit, honestly incomplete witness."""
        rows = conn.execute(
            "SELECT name, artifact_id, producer, task_id, parent_artifacts, created_at "
            "FROM artifacts ORDER BY created_at, name, artifact_id"
        ).fetchall()
        for name, artifact_id, producer, task_id, parents_json, created_at in rows:
            existing = conn.execute(
                "SELECT 1 FROM derivations WHERE name=? AND artifact_id=? LIMIT 1",
                (name, artifact_id),
            ).fetchone()
            if existing is not None:
                continue
            parents = json.loads(parents_json)
            parent_revisions = {
                parent_name: {"artifact_id": parent_id, "derivation_id": None}
                for parent_name, parent_id in parents.items()
            }
            descriptor = {
                "schema": EXECUTION_DESCRIPTOR_SCHEMA,
                "completeness": "LEGACY_UNDECLARED",
                "legacy": True,
            }
            derivation_id = cls._derivation_id(
                name, artifact_id, producer, task_id,
                parent_revisions, descriptor,
            )
            record = cls._derivation_record(
                name, derivation_id, artifact_id, producer, task_id,
                parent_revisions, descriptor, created_at,
            )
            conn.execute(
                "INSERT OR IGNORE INTO derivations "
                "(name, derivation_id, artifact_id, producer, task_id, "
                " parent_revisions, execution_descriptor, derivation_sha256, created_at) "
                "VALUES (?,?,?,?,?,?,?,?,?)",
                (name, derivation_id, artifact_id, producer, task_id,
                 canonical(parent_revisions), canonical(descriptor),
                 digest(record), created_at),
            )

        latest_rows = conn.execute(
            "SELECT name, artifact_id, derivation_id FROM latest"
        ).fetchall()
        for name, artifact_id, derivation_id in latest_rows:
            if derivation_id:
                continue
            invalidated_history = conn.execute(
                "SELECT 1 FROM derivation_invalidations i "
                "JOIN derivations d ON d.name=i.name AND d.derivation_id=i.derivation_id "
                "WHERE d.name=? AND d.artifact_id=? LIMIT 1",
                (name, artifact_id),
            ).fetchone()
            if invalidated_history is not None:
                continue  # null is an intentional unselection, not a migration gap
            witness = conn.execute(
                "SELECT d.derivation_id FROM derivations d "
                "WHERE d.name=? AND d.artifact_id=? "
                "AND NOT EXISTS (SELECT 1 FROM derivation_invalidations i "
                "WHERE i.name=d.name AND i.derivation_id=d.derivation_id) "
                "ORDER BY d.created_at, d.derivation_id LIMIT 1",
                (name, artifact_id),
            ).fetchone()
            if witness is not None:
                conn.execute(
                    "UPDATE latest SET derivation_id=? WHERE name=? AND artifact_id=?",
                    (witness[0], name, artifact_id),
                )

    @staticmethod
    def _normalize_revision(revision: dict) -> dict:
        if not isinstance(revision, dict):
            raise ValueError("artifact revision must be an object")
        artifact_id = revision.get("artifact_id")
        derivation_id = revision.get("derivation_id")
        if not isinstance(artifact_id, str) or not artifact_id:
            raise ValueError("artifact revision requires artifact_id")
        if not isinstance(derivation_id, str) or not derivation_id:
            raise ValueError("artifact revision requires derivation_id")
        return {"artifact_id": artifact_id, "derivation_id": derivation_id}

    @staticmethod
    def _invalidate_descendants_locked(
        conn: sqlite3.Connection, cause_name: str, cause_revision: dict
    ) -> list[dict]:
        """Append invalidations and unselect only derivations descended from a revision."""
        queue = [(cause_name, DistributedStore._normalize_revision(cause_revision))]
        visited: set[tuple[str, str]] = set()
        invalidated: list[dict] = []
        while queue:
            parent_name, parent_revision = queue.pop(0)
            parent_key = (parent_name, parent_revision["derivation_id"])
            if parent_key in visited:
                continue
            visited.add(parent_key)
            rows = conn.execute(
                "SELECT name, derivation_id, artifact_id, producer, task_id, "
                "parent_revisions, execution_descriptor, derivation_sha256, created_at "
                "FROM derivations"
            ).fetchall()
            for (child_name, child_id, child_artifact_id, producer, task_id,
                 parents_json, descriptor_json, record_sha, created_at) in rows:
                parents = json.loads(parents_json)
                if parents.get(parent_name) != parent_revision:
                    continue
                child_key = (child_name, child_id)
                if child_key in visited:
                    continue
                descriptor = json.loads(descriptor_json)
                record = DistributedStore._derivation_record(
                    child_name, child_id, child_artifact_id, producer, task_id,
                    parents, descriptor, created_at,
                )
                if (DistributedStore._derivation_id(
                        child_name, child_artifact_id, producer, task_id,
                        parents, descriptor,
                    ) != child_id or digest(record) != record_sha):
                    raise ValueError(
                        f"cannot invalidate unverifiable derivation: {child_name}/{child_id[:12]}"
                    )
                invalidation_body = {
                    "schema": INVALIDATION_SCHEMA,
                    "name": child_name,
                    "derivation_id": child_id,
                    "cause_name": parent_name,
                    "cause_derivation_id": parent_revision["derivation_id"],
                }
                invalidation_id = digest(invalidation_body)
                now = time()
                invalidation_record = {**invalidation_body, "created_at": now}
                inserted = conn.execute(
                    "INSERT OR IGNORE INTO derivation_invalidations "
                    "(invalidation_id, name, derivation_id, cause_name, "
                    " cause_derivation_id, created_at, record_sha256) "
                    "VALUES (?,?,?,?,?,?,?)",
                    (invalidation_id, child_name, child_id, parent_name,
                     parent_revision["derivation_id"], now, digest(invalidation_record)),
                ).rowcount
                if inserted:
                    DistributedStore._event(
                        conn, "DERIVATION_INVALIDATED",
                        name=child_name, derivation_id=child_id,
                        cause_name=parent_name,
                        cause_derivation_id=parent_revision["derivation_id"],
                    )
                    invalidated.append({
                        "name": child_name,
                        "artifact_id": child_artifact_id,
                        "derivation_id": child_id,
                    })
                selected = conn.execute(
                    "SELECT artifact_id, derivation_id FROM latest WHERE name=?",
                    (child_name,),
                ).fetchone()
                if selected and selected[0] == child_artifact_id and selected[1] == child_id:
                    conn.execute(
                        "UPDATE latest SET derivation_id=NULL "
                        "WHERE name=? AND derivation_id=?",
                        (child_name, child_id),
                    )
                    if task_id:
                        conn.execute(
                            "UPDATE tasks SET status='QUEUED', claim_owner=NULL, "
                            "claim_expires=NULL, claim_inputs=NULL, attempt=0, last_error=?, updated_at=? "
                            "WHERE process_id=? AND status='DONE'",
                            ("selected output derivation invalidated by upstream revision change",
                             now, task_id),
                        )
                queue.append((child_name, {
                    "artifact_id": child_artifact_id,
                    "derivation_id": child_id,
                }))
        return invalidated

    # ---------------------------------------------------------------- journal
    @staticmethod
    def _event(conn: sqlite3.Connection, event: str, **fields) -> None:
        conn.execute(
            "INSERT INTO events(at, event, fields) VALUES (?,?,?)",
            (time(), event, canonical(fields)),
        )

    def journal(self, limit: int | None = None) -> list[dict]:
        with closing(_connect(self.db_path)) as conn:
            rows = conn.execute(
                "SELECT seq, at, event, fields FROM events ORDER BY seq"
            ).fetchall()
        entries = [
            {"seq": seq, "at": at, "event": event, "fields": json.loads(fields)}
            for seq, at, event, fields in rows
        ]
        return entries[-limit:] if limit else entries

    # ------------------------------------------------------------- enqueueing
    def enqueue_plan(self, plan: dict, *, max_attempts: int = 2) -> dict:
        if plan.get("status") != "READY":
            raise ValueError("only a READY plan can be enqueued")
        if max_attempts < 1:
            raise ValueError("max_attempts must be at least 1")
        acceptance = plan.get("acceptance_criteria", {})
        if not isinstance(acceptance, dict):
            raise ValueError("acceptance_criteria must be an object")
        now = time()
        staged = []
        for node in plan["nodes"]:
            rules = {name: acceptance.get(name, {}) for name in node["produces"]}
            declared_descriptor = node.get("execution_descriptor", {})
            if not isinstance(declared_descriptor, dict):
                raise ValueError(f"{node['process_id']}: execution_descriptor must be an object")
            staged.append((
                node["process_id"], node["capability"],
                canonical(list(node["requires"])),
                canonical(list(node["produces"])),
                canonical(list(node.get("resources", ()))),
                canonical(rules), canonical(declared_descriptor),
                max_attempts, now, now,
            ))
        with closing(_connect(self.db_path)) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                for row in staged:
                    conn.execute(
                        "INSERT OR IGNORE INTO tasks"
                        "(process_id, capability, requires, produces, resources,"
                        " acceptance, execution_descriptor, status, max_attempts, created_at, updated_at)"
                        " VALUES (?,?,?,?,?,?,?,'QUEUED',?,?,?)",
                        row,
                    )
                    existing = conn.execute(
                        "SELECT capability, requires, produces, resources, acceptance, "
                        "execution_descriptor, max_attempts FROM tasks WHERE process_id=?",
                        (row[0],),
                    ).fetchone()
                    expected = tuple(row[1:8])
                    if existing != expected:
                        raise ValueError(
                            f"task identity collision with a different execution contract: {row[0]}"
                        )
                    self._event(conn, "TASK_ENQUEUED", task_id=row[0],
                                capability=row[1])
                conn.commit()
            except Exception:
                conn.rollback()
                raise
        return {"enqueued": len(staged), "plan_goal": plan.get("goal_id")}

    def seed_artifacts(self, values: dict) -> dict:
        """Publish externally produced inputs (producer='external')."""
        with closing(_connect(self.db_path)) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                ids = self._publish_locked(
                    conn, values, producer="external", task_id=None,
                    parent_revisions={},
                    execution_descriptor={
                        "schema": EXECUTION_DESCRIPTOR_SCHEMA,
                        "kind": "external_seed",
                        "completeness": "DECLARED_EXTERNAL_INPUT",
                    },
                )
                conn.commit()
            except Exception:
                conn.rollback()
                raise
        return ids

    # ------------------------------------------------------------- artifacts
    @staticmethod
    def _publish_locked(conn: sqlite3.Connection, values: dict, producer: str,
                        task_id: str | None,
                        parent_revisions: dict | None = None,
                        execution_descriptor: dict | None = None) -> dict[str, str]:
        if not isinstance(values, dict) or not values:
            raise ValueError("artifact values must be a non-empty object")
        parent_revisions = dict(parent_revisions or {})
        descriptor = dict(execution_descriptor or {
            "schema": EXECUTION_DESCRIPTOR_SCHEMA,
            "completeness": "UNDECLARED",
        })
        if descriptor.get("schema") != EXECUTION_DESCRIPTOR_SCHEMA:
            raise ValueError("execution descriptor schema mismatch")
        for parent_name, revision in parent_revisions.items():
            parent_revisions[parent_name] = DistributedStore._normalize_revision(revision)

        now = time()
        published = {}
        for name, value in values.items():
            frozen = json.loads(canonical(value))
            value_sha = digest(frozen)
            # Preserve the legacy content identity formula for all consumers.
            artifact_id = digest({"name": name, "content_sha256": value_sha})
            parent_artifacts = {
                parent_name: revision["artifact_id"]
                for parent_name, revision in parent_revisions.items()
            }
            legacy_record = {
                "artifact_id": artifact_id, "name": name,
                "content_sha256": value_sha, "value": frozen,
                "producer": producer, "task_id": task_id,
                "parent_artifacts": parent_artifacts, "created_at": now,
            }
            record_sha = digest(legacy_record)
            conn.execute(
                "INSERT OR IGNORE INTO artifacts"
                "(name, artifact_id, content_sha256, producer, task_id,"
                " parent_artifacts, value, record_sha256, created_at)"
                " VALUES (?,?,?,?,?,?,?,?,?)",
                (name, artifact_id, value_sha, producer, task_id,
                 canonical(parent_artifacts), canonical(frozen), record_sha, now),
            )

            derivation_id = DistributedStore._derivation_id(
                name, artifact_id, producer, task_id,
                parent_revisions, descriptor,
            )
            derivation_record = DistributedStore._derivation_record(
                name, derivation_id, artifact_id, producer, task_id,
                parent_revisions, descriptor, now,
            )
            conn.execute(
                "INSERT OR IGNORE INTO derivations"
                "(name, derivation_id, artifact_id, producer, task_id,"
                " parent_revisions, execution_descriptor, derivation_sha256, created_at)"
                " VALUES (?,?,?,?,?,?,?,?,?)",
                (name, derivation_id, artifact_id, producer, task_id,
                 canonical(parent_revisions), canonical(descriptor),
                 digest(derivation_record), now),
            )

            previous = conn.execute(
                "SELECT artifact_id, derivation_id FROM latest WHERE name=?",
                (name,),
            ).fetchone()
            conn.execute(
                "INSERT INTO latest(name, artifact_id, derivation_id) VALUES (?,?,?)"
                " ON CONFLICT(name) DO UPDATE SET"
                " artifact_id=excluded.artifact_id,"
                " derivation_id=excluded.derivation_id",
                (name, artifact_id, derivation_id),
            )
            published[name] = artifact_id
            if previous and previous[1] and previous != (artifact_id, derivation_id):
                invalidated = DistributedStore._invalidate_descendants_locked(
                    conn, name,
                    {"artifact_id": previous[0], "derivation_id": previous[1]},
                )
                if invalidated:
                    DistributedStore._event(
                        conn, "DESCENDANTS_INVALIDATED",
                        changed_name=name,
                        previous_revision={
                            "artifact_id": previous[0],
                            "derivation_id": previous[1],
                        },
                        new_revision={
                            "artifact_id": artifact_id,
                            "derivation_id": derivation_id,
                        },
                        invalidated=invalidated,
                    )
        DistributedStore._event(
            conn, "ARTIFACTS_PUBLISHED", producer=producer,
            task_id=task_id, artifacts=dict(published),
            derivations={
                name: conn.execute(
                    "SELECT derivation_id FROM latest WHERE name=?", (name,)
                ).fetchone()[0]
                for name in published
            },
        )
        return published

    def latest_artifacts(self) -> dict[str, str]:
        """Legacy content-only view of currently selected, valid revisions."""
        with closing(_connect(self.db_path)) as conn:
            return dict(conn.execute(
                "SELECT l.name, l.artifact_id FROM latest l "
                "JOIN derivations d ON d.name=l.name AND d.artifact_id=l.artifact_id "
                "AND d.derivation_id=l.derivation_id "
                "WHERE l.derivation_id IS NOT NULL "
                "AND NOT EXISTS (SELECT 1 FROM derivation_invalidations i "
                "WHERE i.name=l.name AND i.derivation_id=l.derivation_id)"
            ))

    def latest_revisions(self) -> dict[str, dict]:
        """Authoritative selected revision map: content ID plus derivation ID."""
        with closing(_connect(self.db_path)) as conn:
            rows = conn.execute(
                "SELECT l.name, l.artifact_id, l.derivation_id FROM latest l "
                "JOIN derivations d ON d.name=l.name AND d.artifact_id=l.artifact_id "
                "AND d.derivation_id=l.derivation_id "
                "WHERE l.derivation_id IS NOT NULL "
                "AND NOT EXISTS (SELECT 1 FROM derivation_invalidations i "
                "WHERE i.name=l.name AND i.derivation_id=l.derivation_id)"
            ).fetchall()
            invalid = {
                (name, derivation_id)
                for name, derivation_id in conn.execute(
                    "SELECT name, derivation_id FROM derivation_invalidations"
                )
            }
        result = {}
        for name, artifact_id, derivation_id in rows:
            if (name, derivation_id) in invalid:
                raise ValueError(f"latest pointer selects invalidated derivation: {name}")
            result[name] = {
                "artifact_id": artifact_id,
                "derivation_id": derivation_id,
            }
        return result

    def _verify_lineage_chain(self, name: str, revision: dict) -> None:
        """Iteratively verify every exact ancestor without Python recursion limits."""
        stack = [(name, self._normalize_revision(revision), False)]
        active: set[tuple[str, str]] = set()
        visited: set[tuple[str, str]] = set()
        while stack:
            current_name, current_revision, exiting = stack.pop()
            key = (current_name, current_revision["derivation_id"])
            if exiting:
                active.discard(key)
                visited.add(key)
                continue
            if key in active:
                raise ValueError(f"derivation lineage cycle detected: {current_name}")
            if key in visited:
                continue
            active.add(key)
            record = self.get_value(
                current_name, revision=current_revision, _verify_lineage=False,
            )
            stack.append((current_name, current_revision, True))
            for parent_name, parent_revision in record["parent_revisions"].items():
                if parent_revision.get("derivation_id") is not None:
                    stack.append((parent_name, parent_revision, False))

    def get_value(self, name: str, *, revision: dict | None = None,
                  _verify_lineage: bool = True) -> dict:
        """Read and recursively verify the selected revision's exact provenance chain."""
        if revision is None:
            with closing(_connect(self.db_path)) as conn:
                found = conn.execute(
                    "SELECT artifact_id, derivation_id FROM latest WHERE name=?",
                    (name,),
                ).fetchone()
            if found is None or not found[1]:
                raise KeyError(f"no selected current revision for artifact: {name}")
            selected = {"artifact_id": found[0], "derivation_id": found[1]}
        else:
            selected = self._normalize_revision(revision)

        if _verify_lineage:
            self._verify_lineage_chain(name, selected)

        with closing(_connect(self.db_path)) as conn:
            artifact = conn.execute(
                "SELECT name, artifact_id, content_sha256, producer, task_id, "
                "parent_artifacts, value, record_sha256, created_at "
                "FROM artifacts WHERE name=? AND artifact_id=?",
                (name, selected["artifact_id"]),
            ).fetchone()
            derivation = conn.execute(
                "SELECT producer, task_id, parent_revisions, execution_descriptor, "
                "derivation_sha256, created_at FROM derivations "
                "WHERE name=? AND derivation_id=? AND artifact_id=?",
                (name, selected["derivation_id"], selected["artifact_id"]),
            ).fetchone()
            invalidated = conn.execute(
                "SELECT 1 FROM derivation_invalidations "
                "WHERE name=? AND derivation_id=? LIMIT 1",
                (name, selected["derivation_id"]),
            ).fetchone()
        if artifact is None:
            raise KeyError(f"artifact content not found: {name}")
        if derivation is None:
            raise KeyError(f"artifact derivation not found: {name}")
        if invalidated:
            raise ValueError(f"artifact derivation is invalidated: {name}")
        value = json.loads(artifact[6])
        legacy_record = {
            "artifact_id": artifact[1], "name": artifact[0],
            "content_sha256": artifact[2], "producer": artifact[3],
            "task_id": artifact[4], "parent_artifacts": json.loads(artifact[5]),
            "value": value, "created_at": artifact[8],
        }
        if digest(legacy_record) != artifact[7] or digest(value) != artifact[2]:
            raise ValueError(f"artifact content/provenance integrity failure: {name}")

        parents = json.loads(derivation[2])
        descriptor = json.loads(derivation[3])
        derivation_record = self._derivation_record(
            name, selected["derivation_id"], selected["artifact_id"],
            derivation[0], derivation[1], parents, descriptor, derivation[5],
        )
        if (self._derivation_id(
                name, selected["artifact_id"], derivation[0], derivation[1],
                parents, descriptor,
            ) != selected["derivation_id"]
                or digest(derivation_record) != derivation[4]):
            raise ValueError(f"artifact derivation integrity failure: {name}")
        return {
            "name": name,
            "artifact_id": selected["artifact_id"],
            "derivation_id": selected["derivation_id"],
            "revision": selected,
            "content_sha256": artifact[2],
            "value": value,
            "producer": derivation[0],
            "task_id": derivation[1],
            "parent_revisions": parents,
            "execution_descriptor": descriptor,
            "created_at": derivation[5],
        }

    def get_derivations(self, name: str,
                        artifact_id: str | None = None) -> list[dict]:
        query = (
            "SELECT derivation_id, artifact_id, producer, task_id, "
            "parent_revisions, execution_descriptor, derivation_sha256, created_at "
            "FROM derivations WHERE name=?"
        )
        args: tuple = (name,)
        if artifact_id is not None:
            query += " AND artifact_id=?"
            args = (name, artifact_id)
        query += " ORDER BY created_at, derivation_id"
        with closing(_connect(self.db_path)) as conn:
            rows = conn.execute(query, args).fetchall()
            invalidated = {
                row[0] for row in conn.execute(
                    "SELECT derivation_id FROM derivation_invalidations WHERE name=?",
                    (name,),
                )
            }
        result = []
        for derivation_id, artifact_id_value, producer, task_id, parents_json, descriptor_json, record_sha, created_at in rows:
            parents = json.loads(parents_json)
            descriptor = json.loads(descriptor_json)
            record = self._derivation_record(
                name, derivation_id, artifact_id_value, producer, task_id,
                parents, descriptor, created_at,
            )
            if (self._derivation_id(
                    name, artifact_id_value, producer, task_id, parents, descriptor,
                ) != derivation_id or digest(record) != record_sha):
                raise ValueError(
                    f"derivation provenance integrity failure: {name}/{derivation_id[:12]}"
                )
            result.append({
                **record,
                "invalidated": derivation_id in invalidated,
            })
        return result

    def verify_integrity(self, names: list[str] | None = None) -> list[str]:
        """Verify content, derivation witnesses, invalidations and selected pointers."""
        failures = []
        with closing(_connect(self.db_path)) as conn:
            artifact_rows = conn.execute(
                "SELECT name, artifact_id, content_sha256, producer, task_id, "
                "parent_artifacts, value, record_sha256, created_at FROM artifacts"
            ).fetchall()
            derivation_rows = conn.execute(
                "SELECT name, derivation_id, artifact_id, producer, task_id, "
                "parent_revisions, execution_descriptor, derivation_sha256, created_at "
                "FROM derivations"
            ).fetchall()
            invalidation_rows = conn.execute(
                "SELECT invalidation_id, name, derivation_id, cause_name, "
                "cause_derivation_id, created_at, record_sha256 "
                "FROM derivation_invalidations"
            ).fetchall()
            latest_rows = conn.execute(
                "SELECT name, artifact_id, derivation_id FROM latest"
            ).fetchall()

        artifact_keys = set()
        for (name, artifact_id, content_sha, producer, task_id, parents_json,
             value_json, record_sha, created_at) in artifact_rows:
            artifact_keys.add((name, artifact_id))
            if names is not None and name not in names:
                continue
            value = json.loads(value_json)
            record = {
                "artifact_id": artifact_id, "name": name,
                "content_sha256": content_sha, "producer": producer,
                "task_id": task_id, "parent_artifacts": json.loads(parents_json),
                "value": value, "created_at": created_at,
            }
            if digest(record) != record_sha:
                failures.append(f"record hash mismatch: {name}/{artifact_id[:12]}")
            elif digest(value) != content_sha:
                failures.append(f"content hash mismatch: {name}/{artifact_id[:12]}")

        derivation_keys = set()
        witnessed = set()
        for (name, derivation_id, artifact_id, producer, task_id, parents_json,
             descriptor_json, record_sha, created_at) in derivation_rows:
            derivation_keys.add((name, derivation_id))
            if names is not None and name not in names:
                continue
            parents = json.loads(parents_json)
            descriptor = json.loads(descriptor_json)
            record = self._derivation_record(
                name, derivation_id, artifact_id, producer, task_id,
                parents, descriptor, created_at,
            )
            if (name, artifact_id) not in artifact_keys:
                failures.append(f"orphan derivation: {name}/{derivation_id[:12]}")
            elif (self._derivation_id(
                    name, artifact_id, producer, task_id, parents, descriptor,
                ) != derivation_id or digest(record) != record_sha):
                failures.append(f"derivation record hash mismatch: {name}/{derivation_id[:12]}")
            witnessed.add((name, artifact_id))
        for (name, derivation_id, artifact_id, producer, task_id, parents_json,
             descriptor_json, record_sha, created_at) in derivation_rows:
            if names is not None and name not in names:
                continue
            parents = json.loads(parents_json)
            for parent_name, parent_revision in parents.items():
                if parent_revision.get("derivation_id") is None:
                    continue  # explicit legacy content-only ancestry
                if (parent_name, parent_revision["derivation_id"]) not in derivation_keys:
                    failures.append(
                        f"missing parent derivation: {name}/{derivation_id[:12]} -> {parent_name}"
                    )

        for key in artifact_keys:
            if (names is None or key[0] in names) and key not in witnessed:
                failures.append(f"missing derivation witness: {key[0]}/{key[1][:12]}")

        invalidated_keys = set()
        for (invalidation_id, name, derivation_id, cause_name,
             cause_derivation_id, created_at, record_sha) in invalidation_rows:
            # Scope limits which records are fully audited, not the ancestry
            # context needed to verify selected derivations.
            invalidated_keys.add((name, derivation_id))
            if names is not None and name not in names:
                continue
            body = {
                "schema": INVALIDATION_SCHEMA,
                "name": name,
                "derivation_id": derivation_id,
                "cause_name": cause_name,
                "cause_derivation_id": cause_derivation_id,
            }
            record = {**body, "created_at": created_at}
            if digest(body) != invalidation_id or digest(record) != record_sha:
                failures.append(f"invalidation record hash mismatch: {name}/{derivation_id[:12]}")
            if (name, derivation_id) not in derivation_keys:
                failures.append(f"invalidation references missing derivation: {name}/{derivation_id[:12]}")
            if (cause_name, cause_derivation_id) not in derivation_keys:
                failures.append(f"invalidation cause missing: {cause_name}/{cause_derivation_id[:12]}")

        for name, derivation_id, artifact_id, producer, task_id, parents_json, descriptor_json, record_sha, created_at in derivation_rows:
            if names is not None and name not in names:
                continue
            for parent_name, parent_revision in json.loads(parents_json).items():
                parent_id = parent_revision.get("derivation_id")
                if parent_id and (parent_name, parent_id) in invalidated_keys:
                    if (name, derivation_id) not in invalidated_keys:
                        failures.append(
                            f"derivation depends on invalidated parent: {name}/{derivation_id[:12]}"
                        )

        invalidated_artifacts = {
            (name, artifact_id)
            for (name, derivation_id, artifact_id, *_rest) in derivation_rows
            if (name, derivation_id) in invalidated_keys
        }
        for name, artifact_id, derivation_id in latest_rows:
            if names is not None and name not in names:
                continue
            if derivation_id is None:
                if (name, artifact_id) not in invalidated_artifacts:
                    failures.append(f"latest pointer has no selected derivation: {name}")
                continue  # intentionally unselected while descendants are being recomputed
            if (name, derivation_id) not in derivation_keys:
                failures.append(f"latest pointer references missing derivation: {name}/{derivation_id[:12]}")
            elif (name, derivation_id) in invalidated_keys:
                failures.append(f"latest pointer selects invalidated derivation: {name}/{derivation_id[:12]}")
            else:
                found = next((row for row in derivation_rows
                              if row[0] == name and row[1] == derivation_id), None)
                if found and found[2] != artifact_id:
                    failures.append(f"latest pointer content/derivation mismatch: {name}")

        return failures

    # ------------------------------------------------------------- claiming
    def claim(self, owner: str, ttl_seconds: float = 60.0) -> dict | None:
        """Atomically claim a task with exact input revisions and a fencing generation."""
        if not isinstance(owner, str) or not owner.strip() or ttl_seconds <= 0:
            raise ValueError("owner and positive ttl_seconds are required")
        now = time()
        chosen = None
        with closing(_connect(self.db_path)) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                latest = {
                    name: {"artifact_id": artifact_id, "derivation_id": derivation_id}
                    for name, artifact_id, derivation_id in conn.execute(
                        "SELECT l.name, l.artifact_id, l.derivation_id FROM latest l "
                        "JOIN derivations d ON d.name=l.name "
                        "AND d.artifact_id=l.artifact_id AND d.derivation_id=l.derivation_id "
                        "WHERE l.derivation_id IS NOT NULL "
                        "AND NOT EXISTS (SELECT 1 FROM derivation_invalidations i "
                        "WHERE i.name=l.name AND i.derivation_id=l.derivation_id)"
                    )
                }
                rows = conn.execute(
                    "SELECT process_id, capability, requires, produces, resources, status, "
                    "claim_owner, claim_expires, acceptance, execution_descriptor, "
                    "attempt, max_attempts, claim_generation "
                    "FROM tasks ORDER BY created_at, process_id"
                ).fetchall()
                for (pid, cap, req_json, prod_json, resources_json, status, lease_owner,
                     claim_expires, acceptance_json, descriptor_json,
                     attempt, max_attempts, generation) in rows:
                    if status in {"DONE", "FAILED", "SUPERSEDED"}:
                        continue
                    candidate_takeover = False
                    if status == "RUNNING":
                        if claim_expires is not None and float(claim_expires) >= now:
                            continue
                        candidate_takeover = True
                    requires = json.loads(req_json)
                    if any(name not in latest for name in requires):
                        continue
                    if attempt >= max_attempts:
                        conn.execute(
                            "UPDATE tasks SET status='FAILED', claim_owner=NULL, "
                            "claim_expires=NULL, claim_inputs=NULL, last_error=?, updated_at=? "
                            "WHERE process_id=? AND status IN ('QUEUED','RUNNING') "
                            "AND claim_generation=?",
                            ("maximum claim attempts exhausted", now, pid, generation),
                        )
                        self._event(conn, "TASK_FAILED_MAX_ATTEMPTS",
                                    task_id=pid, attempt=attempt, generation=generation)
                        continue
                    chosen = {
                        "task_id": pid,
                        "capability": cap,
                        "requires": requires,
                        "produces": json.loads(prod_json),
                        "resources": json.loads(resources_json),
                        "acceptance": json.loads(acceptance_json),
                        "declared_execution_descriptor": json.loads(descriptor_json),
                        "input_revisions": {
                            name: latest[name] for name in requires
                        },
                        "previous_generation": generation,
                        "attempt": attempt,
                        "takeover": candidate_takeover,
                    }
                    break
                if chosen is None:
                    conn.commit()
                    return None

                next_generation = chosen["previous_generation"] + 1
                updated = conn.execute(
                    "UPDATE tasks SET status='RUNNING', claim_owner=?, "
                    "claim_expires=?, claim_inputs=?, claim_generation=?, "
                    "attempt=attempt+1, updated_at=? "
                    "WHERE process_id=? AND claim_generation=? "
                    "AND (status='QUEUED' OR status='RUNNING') "
                    "AND (claim_owner IS ? OR claim_expires IS NULL OR claim_expires < ?)",
                    (owner, now + ttl_seconds, canonical(chosen["input_revisions"]),
                     next_generation, now, chosen["task_id"],
                     chosen["previous_generation"], owner, now),
                ).rowcount
                if updated != 1:
                    conn.rollback()
                    return None
                attempt = conn.execute(
                    "SELECT attempt FROM tasks WHERE process_id=?",
                    (chosen["task_id"],),
                ).fetchone()[0]
                self._event(
                    conn, "TASK_CLAIMED",
                    task_id=chosen["task_id"], owner=owner,
                    takeover=chosen["takeover"], attempt=attempt,
                    claim_generation=next_generation,
                    input_revisions=chosen["input_revisions"],
                    ttl_seconds=ttl_seconds,
                )
                conn.commit()
            except Exception:
                conn.rollback()
                raise
        chosen.pop("previous_generation", None)
        chosen["attempt"] = attempt
        chosen["claim_generation"] = next_generation
        chosen["lease_expires_at"] = now + ttl_seconds
        return chosen

    def heartbeat(self, task_id: str, owner: str, ttl_seconds: float,
                  claim_generation: int) -> bool:
        if ttl_seconds <= 0 or not isinstance(claim_generation, int) or claim_generation < 1:
            raise ValueError("positive ttl_seconds and claim_generation are required")
        now = time()
        with closing(_connect(self.db_path)) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                updated = conn.execute(
                    "UPDATE tasks SET claim_expires=?, updated_at=? "
                    "WHERE process_id=? AND claim_owner=? AND status='RUNNING' "
                    "AND claim_generation=? AND claim_expires>=?",
                    (now + ttl_seconds, now, task_id, owner, claim_generation, now),
                ).rowcount
                conn.commit()
            except Exception:
                conn.rollback()
                raise
        return updated == 1

    def complete(self, task_id: str, owner: str, outputs: dict, *,
                 claim_generation: int, claimed_inputs: dict,
                 execution_descriptor: dict) -> bool:
        """Publish only if the exact claim generation and input revisions remain current."""
        if not isinstance(claim_generation, int) or claim_generation < 1:
            raise ValueError("claim_generation must be a positive integer")
        if not isinstance(claimed_inputs, dict):
            raise ValueError("claimed_inputs must be an object")
        if (not isinstance(execution_descriptor, dict)
                or execution_descriptor.get("schema") != EXECUTION_DESCRIPTOR_SCHEMA):
            raise ValueError("a versioned execution descriptor is required")
        runtime = execution_descriptor.get("runtime")
        worker = execution_descriptor.get("worker")
        task_contract = execution_descriptor.get("task_contract")
        if not isinstance(runtime, dict) or runtime.get("schema") != RUN_SCHEMA:
            raise ValueError("execution descriptor runtime identity is missing or incompatible")
        if not isinstance(worker, dict) or not isinstance(worker.get("version"), str) or not worker["version"]:
            raise ValueError("execution descriptor worker version is required")
        if not isinstance(task_contract, dict):
            raise ValueError("execution descriptor task contract is required")
        normalized_inputs = {
            name: self._normalize_revision(revision)
            for name, revision in claimed_inputs.items()
        }
        now = time()
        with closing(_connect(self.db_path)) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                row = conn.execute(
                    "SELECT status, claim_owner, claim_expires, requires, "
                    "produces, acceptance, claim_inputs, claim_generation, "
                    "attempt, max_attempts, capability, resources, execution_descriptor "
                    "FROM tasks WHERE process_id=?",
                    (task_id,),
                ).fetchone()
                if row is None:
                    conn.rollback()
                    return False
                status, lease_owner, claim_expires = row[0], row[1], row[2]
                if (status != "RUNNING" or lease_owner != owner
                        or claim_expires is None or float(claim_expires) < now
                        or row[7] != claim_generation):
                    self._event(
                        conn, "TASK_COMPLETION_REJECTED",
                        task_id=task_id, owner=owner,
                        claim_generation=claim_generation,
                        current_generation=row[7],
                        reason="stale_or_foreign_claim_generation",
                    )
                    conn.commit()
                    return False

                expected_contract = {
                    "process_id": task_id,
                    "requires": json.loads(row[3]),
                    "produces": json.loads(row[4]),
                    "resources": json.loads(row[11]),
                    "acceptance": json.loads(row[5]),
                }
                if (task_contract != expected_contract
                        or execution_descriptor.get("declared") != json.loads(row[12])
                        or worker.get("capability") != row[10]):
                    raise ValueError("execution descriptor does not match the claimed task contract")
                current_runtime_sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
                if (
                    runtime.get("module") != "distributed_v09"
                    or runtime.get("source_sha256") != current_runtime_sha
                    or runtime.get("python_implementation") != sys.implementation.name
                    or runtime.get("python_version") != ".".join(str(part) for part in sys.version_info[:3])
                ):
                    raise ValueError("execution descriptor runtime identity does not match this executor")

                stored_inputs = json.loads(row[6]) if row[6] else None
                if stored_inputs != normalized_inputs:
                    self._event(
                        conn, "TASK_COMPLETION_REJECTED",
                        task_id=task_id, owner=owner,
                        claim_generation=claim_generation,
                        reason="claimed_input_snapshot_mismatch",
                    )
                    conn.commit()
                    return False

                requires = json.loads(row[3])
                current_inputs = {}
                for name in requires:
                    found = conn.execute(
                        "SELECT l.artifact_id, l.derivation_id FROM latest l "
                        "JOIN derivations d ON d.name=l.name AND d.artifact_id=l.artifact_id "
                        "AND d.derivation_id=l.derivation_id "
                        "WHERE l.name=? AND l.derivation_id IS NOT NULL "
                        "AND NOT EXISTS (SELECT 1 FROM derivation_invalidations i "
                        "WHERE i.name=l.name AND i.derivation_id=l.derivation_id)",
                        (name,),
                    ).fetchone()
                    if found is None or not found[1]:
                        current_inputs = None
                        break
                    current_inputs[name] = {
                        "artifact_id": found[0],
                        "derivation_id": found[1],
                    }
                if current_inputs != normalized_inputs:
                    attempt = row[8]
                    next_status = "QUEUED"
                    reason = "stale input revision pair at completion"
                    conn.execute(
                        "UPDATE tasks SET status=?, claim_owner=NULL, "
                        "claim_expires=NULL, claim_inputs=NULL, attempt=0, last_error=?, updated_at=? "
                        "WHERE process_id=? AND status='RUNNING' AND claim_generation=?",
                        (next_status, reason, now, task_id, claim_generation),
                    )
                    self._event(
                        conn,
                        "TASK_REQUEUED_STALE_INPUTS",
                        task_id=task_id, owner=owner,
                        claim_generation=claim_generation,
                        claimed_inputs=normalized_inputs,
                        current_inputs=current_inputs,
                        attempt=attempt,
                    )
                    conn.commit()
                    return False

                produces = json.loads(row[4])
                if not isinstance(outputs, dict) or set(outputs) != set(produces):
                    raise ValueError(
                        "output contract mismatch: expected="
                        f"{sorted(produces)}, actual={sorted(outputs or ())}"
                    )
                acceptance = json.loads(row[5])
                rules = {name: acceptance.get(name, {}) for name in produces}
                ExecutionEngine._verify_output_contract(outputs, rules)
                self._publish_locked(
                    conn, outputs, producer=task_id, task_id=task_id,
                    parent_revisions=normalized_inputs,
                    execution_descriptor=execution_descriptor,
                )
                updated = conn.execute(
                    "UPDATE tasks SET status='DONE', claim_owner=NULL, "
                    "claim_expires=NULL, claim_inputs=NULL, last_error=NULL, updated_at=? "
                    "WHERE process_id=? AND claim_owner=? AND status='RUNNING' "
                    "AND claim_generation=?",
                    (now, task_id, owner, claim_generation),
                ).rowcount
                if updated != 1:
                    conn.rollback()
                    return False
                self._event(
                    conn, "TASK_COMPLETED", task_id=task_id, owner=owner,
                    claim_generation=claim_generation,
                    input_revisions=normalized_inputs,
                )
                conn.commit()
            except Exception:
                conn.rollback()
                raise
        return True

    def fail(self, task_id: str, owner: str, claim_generation: int,
             error: BaseException) -> bool:
        """Record only an exception class, never its message or payload."""
        now = time()
        error_code = type(error).__name__ if isinstance(error, BaseException) else "WORKER_FAILURE"
        with closing(_connect(self.db_path)) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                row = conn.execute(
                    "SELECT status, claim_owner, claim_expires, attempt, "
                    "max_attempts, claim_generation, requires, claim_inputs "
                    "FROM tasks WHERE process_id=?",
                    (task_id,),
                ).fetchone()
                if row is None:
                    conn.rollback()
                    return False
                (status, lease_owner, claim_expires, attempt, max_attempts,
                 generation, requires_json, claim_inputs_json) = row
                if (status != "RUNNING" or lease_owner != owner
                        or claim_expires is None or float(claim_expires) < now
                        or generation != claim_generation):
                    self._event(
                        conn, "TASK_FAILURE_REJECTED", task_id=task_id,
                        owner=owner, claim_generation=claim_generation,
                        current_generation=generation,
                        reason="stale_or_foreign_claim_generation",
                    )
                    conn.commit()
                    return False

                claimed_inputs = json.loads(claim_inputs_json) if claim_inputs_json else None
                requires = json.loads(requires_json)
                current_inputs = {}
                for name in requires:
                    found = conn.execute(
                        "SELECT l.artifact_id, l.derivation_id FROM latest l "
                        "JOIN derivations d ON d.name=l.name AND d.artifact_id=l.artifact_id "
                        "AND d.derivation_id=l.derivation_id "
                        "WHERE l.name=? AND l.derivation_id IS NOT NULL "
                        "AND NOT EXISTS (SELECT 1 FROM derivation_invalidations i "
                        "WHERE i.name=l.name AND i.derivation_id=l.derivation_id)",
                        (name,),
                    ).fetchone()
                    if found is None:
                        current_inputs = None
                        break
                    current_inputs[name] = {
                        "artifact_id": found[0],
                        "derivation_id": found[1],
                    }
                if current_inputs != claimed_inputs:
                    conn.execute(
                        "UPDATE tasks SET status='QUEUED', claim_owner=NULL, "
                        "claim_expires=NULL, claim_inputs=NULL, attempt=0, "
                        "last_error='STALE_INPUT_REVISION', updated_at=? "
                        "WHERE process_id=? AND status='RUNNING' AND claim_generation=?",
                        (now, task_id, claim_generation),
                    )
                    self._event(
                        conn, "TASK_REQUEUED_STALE_INPUTS_AFTER_FAILURE",
                        task_id=task_id, owner=owner,
                        claim_generation=claim_generation,
                        claimed_inputs=claimed_inputs,
                        current_inputs=current_inputs,
                        error_code=error_code,
                    )
                    conn.commit()
                    return True

                if attempt >= max_attempts:
                    next_status, event_name = "FAILED", "TASK_FAILED_FINAL"
                else:
                    next_status, event_name = "QUEUED", "TASK_REQUEUED"
                conn.execute(
                    "UPDATE tasks SET status=?, claim_owner=NULL, "
                    "claim_expires=NULL, claim_inputs=NULL, last_error=?, updated_at=? "
                    "WHERE process_id=? AND claim_owner=? AND status='RUNNING' "
                    "AND claim_generation=?",
                    (next_status, error_code, now, task_id, owner, claim_generation),
                )
                self._event(
                    conn, event_name, task_id=task_id, owner=owner,
                    attempt=attempt, claim_generation=claim_generation,
                    error_code=error_code,
                )
                conn.commit()
            except Exception:
                conn.rollback()
                raise
        return True

    def abandon(self, task_id: str, owner: str, claim_generation: int,
                reason: str) -> bool:
        """Release a live claim without consuming a worker-failure attempt."""
        now = time()
        reason_code = (
            "CAPABILITY_NOT_REGISTERED"
            if reason == "CAPABILITY_NOT_REGISTERED"
            else "WORKER_UNAVAILABLE"
        )
        with closing(_connect(self.db_path)) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                updated = conn.execute(
                    "UPDATE tasks SET status='QUEUED', claim_owner=NULL, "
                    "claim_expires=NULL, claim_inputs=NULL, "
                    "attempt=CASE WHEN attempt>0 THEN attempt-1 ELSE 0 END, updated_at=? "
                    "WHERE process_id=? AND claim_owner=? AND status='RUNNING' "
                    "AND claim_generation=? AND claim_expires>=?",
                    (now, task_id, owner, claim_generation, now),
                ).rowcount
                if updated:
                    self._event(
                        conn, "TASK_ABANDONED", task_id=task_id,
                        owner=owner, claim_generation=claim_generation,
                        reason_code=reason_code,
                    )
                conn.commit()
            except Exception:
                conn.rollback()
                raise
        return updated == 1

    # --------------------------------------------------- replacement recovery
    def failed_tasks(self) -> list[dict]:
        """Return finally failed implementations eligible for replacement."""
        with closing(_connect(self.db_path)) as conn:
            rows = conn.execute(
                "SELECT process_id, capability, requires, produces, last_error "
                "FROM tasks WHERE status='FAILED' ORDER BY created_at, process_id"
            ).fetchall()
        return [
            {"task_id": pid, "capability": capability,
             "requires": json.loads(requires), "produces": json.loads(produces),
             "last_error": error}
            for pid, capability, requires, produces, error in rows
        ]

    def spawn_replacement(self, task_id: str, process: dict, *, spawned_by: str) -> dict:
        """Replace a FAILED task without weakening its acceptance contract."""
        if not isinstance(spawned_by, str) or not spawned_by.strip():
            raise ValueError("spawned_by must be a non-empty string")
        if not isinstance(process, dict):
            return {"accepted": False, "reason": "process must be an object"}
        pid, capability = process.get("process_id"), process.get("capability")
        requires, produces = process.get("requires"), process.get("produces")
        resources = process.get("resources", [])
        requested_acceptance = process.get("acceptance", {})
        descriptor = process.get("execution_descriptor", {})
        if not isinstance(pid, str) or not pid.strip():
            return {"accepted": False, "reason": "process_id must be a non-empty string"}
        if not isinstance(capability, str) or not capability.strip():
            return {"accepted": False, "reason": "capability must be a non-empty string"}
        for field, value in (("requires", requires), ("produces", produces),
                             ("resources", resources)):
            if (not isinstance(value, list)
                    or any(not isinstance(item, str) or not item.strip() for item in value)
                    or len(value) != len(set(value))):
                return {"accepted": False, "reason": f"{field} must be a unique list of non-empty strings"}
        if not produces:
            return {"accepted": False, "reason": "replacement must produce at least one output"}
        if not isinstance(requested_acceptance, dict) or not isinstance(descriptor, dict):
            return {"accepted": False, "reason": "acceptance and execution_descriptor must be objects"}

        now = time()
        with closing(_connect(self.db_path)) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                failed = conn.execute(
                    "SELECT status, produces, max_attempts, acceptance FROM tasks "
                    "WHERE process_id=?", (task_id,)
                ).fetchone()
                if failed is None:
                    conn.rollback()
                    return {"accepted": False, "reason": f"unknown task: {task_id}"}
                status, failed_outputs_json, max_attempts, failed_acceptance_json = failed
                if status != "FAILED":
                    conn.rollback()
                    return {"accepted": False,
                            "reason": f"replacement applies to FAILED tasks only, got {status}"}
                failed_outputs = set(json.loads(failed_outputs_json))
                uncovered = sorted(failed_outputs - set(produces))
                if uncovered:
                    conn.rollback()
                    return {"accepted": False, "reason": f"replacement must cover failed outputs: {uncovered}"}
                if conn.execute(
                    "SELECT 1 FROM tasks WHERE process_id=?", (pid,)
                ).fetchone():
                    conn.rollback()
                    return {"accepted": False, "reason": f"process already enqueued: {pid}"}

                original_acceptance = json.loads(failed_acceptance_json)
                for name, rule in original_acceptance.items():
                    if name in requested_acceptance and requested_acceptance[name] != rule:
                        conn.rollback()
                        return {"accepted": False,
                                "reason": f"replacement cannot weaken or change acceptance for {name}"}
                acceptance = dict(original_acceptance)
                for name in produces:
                    if name not in acceptance:
                        acceptance[name] = requested_acceptance.get(name, {})

                # Only selected, valid revisions and outputs of non-dead tasks
                # can satisfy a replacement's inputs.
                producible = {
                    row[0] for row in conn.execute(
                        "SELECT l.name FROM latest l "
                        "JOIN derivations d ON d.name=l.name AND d.artifact_id=l.artifact_id "
                        "AND d.derivation_id=l.derivation_id "
                        "WHERE l.derivation_id IS NOT NULL "
                        "AND NOT EXISTS (SELECT 1 FROM derivation_invalidations i "
                        "WHERE i.name=l.name AND i.derivation_id=l.derivation_id)"
                    ).fetchall()
                }
                for (produces_json,) in conn.execute(
                    "SELECT produces FROM tasks WHERE status NOT IN ('FAILED','SUPERSEDED')"
                ).fetchall():
                    producible.update(json.loads(produces_json))
                unmet = sorted(name for name in requires if name not in producible)
                if unmet:
                    conn.rollback()
                    return {"accepted": False, "reason": f"unsatisfiable requirements: {unmet}"}

                conn.execute(
                    "INSERT INTO tasks(process_id, capability, requires, produces, resources, "
                    "acceptance, execution_descriptor, status, attempt, max_attempts, "
                    "claim_owner, claim_expires, claim_inputs, claim_generation, last_error, "
                    "spawned_by, created_at, updated_at) "
                    "VALUES (?,?,?,?,?,?,?,'QUEUED',0,?,NULL,NULL,NULL,0,NULL,?,?,?)",
                    (pid, capability, canonical(requires), canonical(produces),
                     canonical(resources), canonical(acceptance), canonical(descriptor),
                     int(max_attempts), task_id, now, now),
                )
                conn.execute(
                    "UPDATE tasks SET status='SUPERSEDED', claim_owner=NULL, "
                    "claim_expires=NULL, claim_inputs=NULL, updated_at=? "
                    "WHERE process_id=? AND status='FAILED'",
                    (now, task_id),
                )
                self._event(conn, "REPLACEMENT_SPAWNED", task_id=pid,
                            spawned_by=task_id, authority=spawned_by,
                            capability=capability, outputs=produces)
                self._event(conn, "TASK_SUPERSEDED", task_id=task_id,
                            replacement=pid, authority=spawned_by)
                conn.commit()
            except Exception:
                conn.rollback()
                raise
        return {"accepted": True, "task_id": pid, "spawned_by": task_id,
                "authority": spawned_by}

    # ------------------------------------------------------------- run state
    def run_state(self) -> dict:
        now = time()
        with closing(_connect(self.db_path)) as conn:
            rows = conn.execute(
                "SELECT process_id, status, requires, claim_expires, last_error"
                " FROM tasks ORDER BY created_at, process_id"
            ).fetchall()
            latest = {
                name: artifact_id for name, artifact_id in conn.execute(
                    "SELECT l.name, l.artifact_id FROM latest l "
                    "JOIN derivations d ON d.name=l.name AND d.artifact_id=l.artifact_id "
                    "AND d.derivation_id=l.derivation_id WHERE l.derivation_id IS NOT NULL "
                    "AND NOT EXISTS (SELECT 1 FROM derivation_invalidations i "
                    "WHERE i.name=l.name AND i.derivation_id=l.derivation_id)"
                )
            }
        counts = {"DONE": 0, "FAILED": 0, "QUEUED": 0, "RUNNING": 0,
                  "SUPERSEDED": 0}
        stale_running, runnable, errors = [], [], {}
        for (pid, status, req_json, claim_expires, last_error) in rows:
            counts[status] = counts.get(status, 0) + 1
            if last_error:
                errors[pid] = last_error
            if status == "RUNNING" and (
                    claim_expires is None or float(claim_expires) < now):
                stale_running.append(pid)
            if status == "QUEUED":
                requires = json.loads(req_json)
                if all(name in latest for name in requires):
                    runnable.append(pid)
        total = len(rows)
        active_running = counts["RUNNING"] - len(stale_running)
        nothing_executable = (not active_running and not stale_running
                              and not runnable)
        resolved = counts["DONE"] + counts["SUPERSEDED"]
        if total == 0:
            final, terminal = "EMPTY", True
        elif resolved + counts["FAILED"] == total:
            final, terminal = ("ACCEPTED" if counts["FAILED"] == 0 else "FAILED"), True
        elif counts["FAILED"] and nothing_executable:
            # A terminal failure blocks its dependents: the run failed.
            final, terminal = "FAILED", True
        elif nothing_executable:
            # Nothing failed, yet no task can run (e.g. capability missing).
            final, terminal = "STUCK", True
        else:
            final, terminal = "RUNNING", False
        return {
            "schema": RUN_SCHEMA,
            "final": final,
            "terminal": terminal,
            "total": total,
            "done": counts["DONE"], "failed": counts["FAILED"],
            "queued": counts["QUEUED"], "running": counts["RUNNING"],
            "superseded": counts["SUPERSEDED"],
            "stale_running": stale_running,
            "runnable_now": runnable,
            "errors": errors,
            "published": sorted(latest),
        }

    def await_terminal(self, timeout: float = 120.0, poll: float = 0.05) -> dict:
        deadline = monotonic() + timeout
        state = self.run_state()
        while not state["terminal"] and monotonic() < deadline:
            sleep(poll)
            state = self.run_state()
        return state

    # ---------------------------------------------------------- release gate
    def build_release_manifest(self, goal_id: str, required_outputs: list[str],
                               *, require_qa_pass: bool = True) -> dict:
        """Fail-closed release gate bound to exact selected content and derivation IDs."""
        failures = list(self.verify_integrity())
        outputs, qa = {}, {}
        latest = self.latest_revisions()
        for name in required_outputs:
            if name not in latest:
                failures.append(f"required output has no selected valid revision: {name}")
                continue
            try:
                record = self.get_value(name, revision=latest[name])
            except (KeyError, ValueError) as exc:
                failures.append(f"output unreadable: {name}: {exc}")
                continue
            outputs[name] = {
                "artifact_id": record["artifact_id"],
                "derivation_id": record["derivation_id"],
                "content_sha256": record["content_sha256"],
            }
            value = record["value"]
            if isinstance(value, dict) and "status" in value:
                qa[name] = value.get("status")
                if require_qa_pass and value.get("status") != "PASS":
                    failures.append(f"qa verdict for {name}: {value.get('status')}")
        status = "RELEASED" if not failures else "REJECTED"
        manifest = {
            "schema": RELEASE_SCHEMA,
            "goal_id": goal_id,
            "status": status,
            "outputs": outputs,
            "qa": qa,
            "failures": failures,
            "built_at": time(),
        }
        manifest["manifest_sha256"] = digest(
            {k: v for k, v in manifest.items() if k != "manifest_sha256"}
        )
        with closing(_connect(self.db_path)) as conn:
            conn.execute("BEGIN IMMEDIATE")
            self._event(
                conn, "RELEASE_DECISION", goal_id=goal_id,
                release_status=status, failures=failures,
                accepted_revisions={
                    name: {
                        "artifact_id": item["artifact_id"],
                        "derivation_id": item["derivation_id"],
                    }
                    for name, item in outputs.items()
                },
            )
            conn.commit()
        return manifest



class DistributedWorker:
    """One executor process: claim → execute locally → publish → release lease."""

    def __init__(self, owner_id: str, store: DistributedStore,
                 registry: WorkerRegistry, *, ttl_seconds: float = 60.0,
                 poll_interval: float = 0.05):
        if ttl_seconds <= 0 or poll_interval <= 0:
            raise ValueError("ttl_seconds and poll_interval must be positive")
        self.owner = owner_id
        self.store = store
        self.registry = registry
        self.ttl = ttl_seconds
        self.poll = poll_interval

    def run_once(self) -> dict | None:
        task = self.store.claim(self.owner, ttl_seconds=self.ttl)
        if task is None:
            return None
        task_id, capability = task["task_id"], task["capability"]
        generation = task["claim_generation"]
        worker = self.registry.get(capability)
        if worker is None:
            self.store.abandon(
                task_id, self.owner, generation,
                reason="CAPABILITY_NOT_REGISTERED",
            )
            return dict(task, result="ABANDONED")

        try:
            inputs = {
                name: self.store.get_value(
                    name, revision=task["input_revisions"][name]
                )["value"]
                for name in task["requires"]
            }
            descriptor = {
                "schema": EXECUTION_DESCRIPTOR_SCHEMA,
                "runtime": {
                    "module": "distributed_v09",
                    "schema": RUN_SCHEMA,
                    "python_implementation": sys.implementation.name,
                    "python_version": ".".join(str(part) for part in sys.version_info[:3]),
                    "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                },
                "worker": {
                    "capability": capability,
                    "version": self.registry.version(capability),
                },
                "task_contract": {
                    "process_id": task_id,
                    "requires": task["requires"],
                    "produces": task["produces"],
                    "resources": task["resources"],
                    "acceptance": task["acceptance"],
                },
                "declared": task["declared_execution_descriptor"],
            }
            outputs = worker(dict(inputs))
            if not isinstance(outputs, dict):
                raise TypeError("worker must return a dict of named outputs")
            accepted = self.store.complete(
                task_id, self.owner, outputs,
                claim_generation=generation,
                claimed_inputs=task["input_revisions"],
                execution_descriptor=descriptor,
            )
            return dict(task, result="COMPLETED" if accepted else "REJECTED")
        except Exception as exc:
            self.store.fail(task_id, self.owner, generation, exc)
            return dict(task, result="FAILED")

    def run_until_terminal(self, timeout: float = 120.0) -> dict:
        deadline = monotonic() + timeout
        while monotonic() < deadline:
            self.run_once()
            state = self.store.run_state()
            if state["terminal"]:
                return state
            sleep(self.poll)
        return self.store.run_state()


def _load_registry_from_module(module_name: str, store_root: str) -> WorkerRegistry:
    module = __import__(module_name)
    builder: Callable[[str], WorkerRegistry] = module.build_registry
    return builder(store_root)


def main(argv: list[str] | None = None) -> int:
    import argparse
    parser = argparse.ArgumentParser(
        description="GENESIS v0.9 distributed worker process",
    )
    parser.add_argument("--store", required=True, help="shared storage root")
    parser.add_argument("--owner", required=True, help="unique worker id")
    parser.add_argument("--module", required=True,
                        help="module exposing build_registry(store_root)")
    parser.add_argument("--ttl", type=float, default=60.0)
    parser.add_argument("--timeout", type=float, default=180.0)
    args = parser.parse_args(argv)
    registry = _load_registry_from_module(args.module, args.store)
    store = DistributedStore(args.store)
    worker = DistributedWorker(args.owner, store, registry, ttl_seconds=args.ttl)
    state = worker.run_until_terminal(timeout=args.timeout)
    print(json.dumps(state, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
