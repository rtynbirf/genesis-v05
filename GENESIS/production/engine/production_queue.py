"""GENESIS production kernel: deterministic DAG scheduling and evidence-gated state.

This is the first executable INT slice. It deliberately does not mark source
items complete: only a worker result with validated evidence can advance them.
The kernel uses only the Python standard library.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
import hashlib
import json
import threading
import time
from typing import Any, Iterable, Mapping


class Status(str, Enum):
    NOT_STARTED = "NOT_STARTED"
    READY = "READY"
    IN_PROGRESS = "IN_PROGRESS"
    REVIEW = "REVIEW"
    ACCEPTED = "ACCEPTED"
    NEEDS_REVISION = "NEEDS_REVISION"
    BLOCKED_WITH_EVIDENCE = "BLOCKED_WITH_EVIDENCE"
    HUMAN_APPROVAL_REQUIRED = "HUMAN_APPROVAL_REQUIRED"
    NOT_APPLICABLE_WITH_REASON = "NOT_APPLICABLE_WITH_REASON"


TERMINAL = {Status.ACCEPTED, Status.NOT_APPLICABLE_WITH_REASON}


@dataclass(frozen=True)
class Evidence:
    """Evidence must point to a real artifact and a content digest."""
    artifact: str
    sha256: str
    test_result: str
    commit: str

    def validate(self) -> None:
        if not self.artifact.strip():
            raise ValueError("evidence artifact is required")
        if len(self.sha256) != 64 or any(c not in "0123456789abcdef" for c in self.sha256):
            raise ValueError("evidence sha256 must be 64 lowercase hex characters")
        if self.test_result not in {"passed", "failed", "not_run"}:
            raise ValueError("test_result must be passed, failed, or not_run")
        if not self.commit.strip():
            raise ValueError("evidence commit is required")


@dataclass
class WorkItem:
    id: str
    source_number: int
    title: str
    owner: str
    dependencies: tuple[str, ...] = ()
    status: Status = Status.NOT_STARTED
    attempts: int = 0
    retry_limit: int = 2
    evidence: list[Evidence] = field(default_factory=list)
    reason: str | None = None
    schedule_enabled: bool = True
    stage_number: int | None = None
    stage_title: str | None = None
    work_package: str | None = None
    claimed_by: str | None = None
    lease_expires_at: float | None = None

    def __post_init__(self) -> None:
        if not self.id or self.source_number < 1 or not self.title.strip():
            raise ValueError("work item requires id, positive source_number and title")
        if self.retry_limit < 0:
            raise ValueError("retry_limit cannot be negative")


class EventLog:
    """Append-only hash-chained events; exportable as canonical JSONL."""
    def __init__(self) -> None:
        self._events: list[dict[str, Any]] = []
        self.on_append = None

    def append(self, event_type: str, item_id: str, payload: Mapping[str, Any]) -> dict[str, Any]:
        previous = self._events[-1]["hash"] if self._events else "0" * 64
        body = {
            "sequence": len(self._events) + 1,
            "type": event_type,
            "item_id": item_id,
            "payload": dict(payload),
            "previous_hash": previous,
        }
        digest = hashlib.sha256(_canonical(body).encode("utf-8")).hexdigest()
        event = {**body, "hash": digest}
        self._events.append(event)
        if self.on_append is not None:
            self.on_append()
        return event

    def verify(self) -> bool:
        previous = "0" * 64
        for expected_sequence, event in enumerate(self._events, 1):
            body = {k: event[k] for k in ("sequence", "type", "item_id", "payload", "previous_hash")}
            if body["sequence"] != expected_sequence or body["previous_hash"] != previous:
                return False
            digest = hashlib.sha256(_canonical(body).encode("utf-8")).hexdigest()
            if event["hash"] != digest:
                return False
            previous = digest
        return True

    def export_jsonl(self) -> str:
        return "".join(_canonical(event) + "\n" for event in self._events)

    @classmethod
    def restore(cls, events: Iterable[Mapping[str, Any]]) -> "EventLog":
        log = cls()
        log._events = [dict(event) for event in events]
        if not log.verify():
            raise ValueError("checkpoint event log hash chain is invalid")
        return log

    @property
    def events(self) -> tuple[dict[str, Any], ...]:
        return tuple(self._events)


def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


class ProductionQueue:
    """Single source of truth for item state and dependency-aware readiness."""
    def __init__(self, items: Iterable[WorkItem], checkpoint_path: str | None = None) -> None:
        rows = list(items)
        self.items = {item.id: item for item in rows}
        if len(self.items) != len(rows):
            raise ValueError("duplicate work item id")
        numbers = [item.source_number for item in rows]
        if len(set(numbers)) != len(numbers):
            raise ValueError("duplicate source_number")
        for item in rows:
            missing = set(item.dependencies) - self.items.keys()
            if missing:
                raise ValueError(f"{item.id}: unknown dependencies: {sorted(missing)}")
            if item.id in item.dependencies:
                raise ValueError(f"{item.id}: self-dependency")
        self._assert_acyclic()
        self.events = EventLog()
        self._claim_lock = threading.RLock()
        self._approval_requests: dict[str, dict[str, Any]] = {}
        self.checkpoint_path = checkpoint_path
        self.refresh_ready()
        if self.checkpoint_path is not None:
            self.events.on_append = self._persist_checkpoint
            self._persist_checkpoint()

    def _assert_acyclic(self) -> None:
        visiting: set[str] = set()
        visited: set[str] = set()

        def visit(item_id: str) -> None:
            if item_id in visiting:
                raise ValueError(f"dependency cycle at {item_id}")
            if item_id in visited:
                return
            visiting.add(item_id)
            for dep in self.items[item_id].dependencies:
                visit(dep)
            visiting.remove(item_id)
            visited.add(item_id)

        for item_id in self.items:
            visit(item_id)

    def refresh_ready(self) -> list[str]:
        ready = []
        for item in self.items.values():
            if item.schedule_enabled and item.status == Status.NOT_STARTED and all(
                self.items[dep].status == Status.ACCEPTED for dep in item.dependencies
            ):
                item.status = Status.READY
                ready.append(item.id)
                self.events.append("ITEM_READY", item.id, {"dependencies": list(item.dependencies)})
        return ready

    def configure_dependencies(self, item_id: str, dependencies: Iterable[str]) -> list[str]:
        """Install an explicit DAG contract and enable scheduling for one item."""
        item = self._item(item_id)
        proposed = tuple(dict.fromkeys(dependencies))
        missing = set(proposed) - self.items.keys()
        if missing:
            raise ValueError(f"{item_id}: unknown dependencies: {sorted(missing)}")
        if item_id in proposed:
            raise ValueError(f"{item_id}: self-dependency")
        previous_dependencies = item.dependencies
        previous_enabled = item.schedule_enabled
        item.dependencies = proposed
        item.schedule_enabled = True
        try:
            self._assert_acyclic()
        except ValueError:
            item.dependencies = previous_dependencies
            item.schedule_enabled = previous_enabled
            raise
        self.events.append("DEPENDENCIES_CONFIGURED", item_id, {
            "dependencies": list(proposed),
        })
        return self.refresh_ready()

    def claim_next(self, worker_id: str, lease_seconds: float = 900, now: float | None = None) -> WorkItem | None:
        """Claim the earliest ready item explicitly assigned to this worker.

        Assignment is never inferred from task title or neighboring work.
        Returns None when this worker has no currently eligible work.
        """
        if not worker_id or not worker_id.strip():
            raise ValueError("worker_id is required")
        if lease_seconds <= 0:
            raise ValueError("lease_seconds must be positive")
        claimed_at = time.time() if now is None else now
        with self._claim_lock:
            candidates = sorted(
                (item for item in self.items.values()
                 if item.status == Status.READY and item.owner == worker_id),
                key=lambda item: (item.source_number, item.id),
            )
            if not candidates:
                self.events.append("WORKER_QUEUE_EMPTY", worker_id, {})
                return None
            item = candidates[0]
            self.start(item.id)
            item.claimed_by = worker_id
            item.lease_expires_at = claimed_at + lease_seconds
            self.events.append("ITEM_CLAIMED", item.id, {
                "worker_id": worker_id, "lease_expires_at": item.lease_expires_at,
            })
            return item

    def heartbeat(self, item_id: str, worker_id: str, lease_seconds: float = 900,
                  now: float | None = None) -> float:
        if not worker_id or not worker_id.strip() or lease_seconds <= 0:
            raise ValueError("worker identity and positive lease_seconds are required")
        current = time.time() if now is None else now
        with self._claim_lock:
            item = self._item(item_id)
            if item.status != Status.IN_PROGRESS or item.claimed_by != worker_id:
                raise ValueError(f"{item_id} is not leased to {worker_id}")
            item.lease_expires_at = current + lease_seconds
            self.events.append("WORKER_HEARTBEAT", item_id, {
                "worker_id": worker_id, "lease_expires_at": item.lease_expires_at,
            })
            return item.lease_expires_at

    def recover_expired_leases(self, now: float | None = None) -> list[str]:
        current = time.time() if now is None else now
        recovered: list[str] = []
        with self._claim_lock:
            for item in sorted(self.items.values(), key=lambda row: row.source_number):
                if (item.status != Status.IN_PROGRESS or item.lease_expires_at is None
                        or item.lease_expires_at > current):
                    continue
                previous_worker = item.claimed_by
                item.claimed_by = None
                item.lease_expires_at = None
                item.status = (Status.READY if item.attempts <= item.retry_limit
                               else Status.BLOCKED_WITH_EVIDENCE)
                item.reason = "worker lease expired"
                self.events.append("WORKER_LEASE_EXPIRED", item.id, {
                    "previous_worker": previous_worker, "attempts": item.attempts,
                    "retry_limit": item.retry_limit, "next_status": item.status.value,
                })
                recovered.append(item.id)
            return recovered

    def start(self, item_id: str) -> None:
        with self._claim_lock:
            item = self._item(item_id)
            if item.status != Status.READY:
                raise ValueError(f"{item_id} is not READY")
            item.status = Status.IN_PROGRESS
            item.attempts += 1
            self.events.append("ITEM_STARTED", item_id, {"attempt": item.attempts})

    def submit(self, item_id: str, evidence: Iterable[Evidence], worker_id: str | None = None,
               expected_attempt: int | None = None) -> None:
        with self._claim_lock:
            item = self._item(item_id)
            if item.status != Status.IN_PROGRESS:
                raise ValueError(f"{item_id} is not IN_PROGRESS")
            if item.claimed_by is not None and item.claimed_by != worker_id:
                raise ValueError(f"{item_id} lease is owned by {item.claimed_by}; stale worker rejected")
            if worker_id is not None and item.claimed_by != worker_id:
                raise ValueError(f"{item_id} is no longer leased to {worker_id}")
            if item.claimed_by is not None and expected_attempt != item.attempts:
                raise ValueError(f"{item_id} lease generation changed; stale attempt rejected")
            if item.claimed_by is not None and expected_attempt != item.attempts:
                raise ValueError(f"{item_id} lease generation changed; stale attempt rejected")
            supplied = list(evidence)
            if not supplied:
                raise ValueError("at least one evidence record is required")
            for record in supplied:
                record.validate()
            item.evidence = supplied
            item.claimed_by = None
            item.lease_expires_at = None
            if any(record.test_result != "passed" for record in supplied):
                item.status = Status.NEEDS_REVISION
                item.reason = "evidence contains failed or unrun tests"
            else:
                item.status = Status.REVIEW
            self.events.append("EVIDENCE_SUBMITTED", item_id, {
                "status": item.status.value,
                "evidence": [asdict(record) for record in supplied],
            })

    def accept(self, item_id: str, reviewer: str) -> list[str]:
        with self._claim_lock:
            item = self._item(item_id)
            if item.status != Status.REVIEW:
                raise ValueError(f"{item_id} is not in REVIEW")
            if not reviewer.strip():
                raise ValueError("independent reviewer identity is required")
            if not item.evidence or any(e.test_result != "passed" for e in item.evidence):
                raise ValueError("cannot accept without passing evidence")
            item.status = Status.ACCEPTED
            item.reason = None
            self.events.append("ITEM_ACCEPTED", item_id, {"reviewer": reviewer})
            return self.refresh_ready()

    def fail(self, item_id: str, reason: str, worker_id: str | None = None,
             expected_attempt: int | None = None) -> Status:
        with self._claim_lock:
            item = self._item(item_id)
            if item.status != Status.IN_PROGRESS:
                raise ValueError(f"{item_id} is not IN_PROGRESS")
            if item.claimed_by is not None and item.claimed_by != worker_id:
                raise ValueError(f"{item_id} lease is owned by {item.claimed_by}; stale worker rejected")
            if worker_id is not None and item.claimed_by != worker_id:
                raise ValueError(f"{item_id} is no longer leased to {worker_id}")
            if not reason.strip():
                raise ValueError("failure reason is required")
            item.reason = reason
            item.claimed_by = None
            item.lease_expires_at = None
            item.status = Status.READY if item.attempts <= item.retry_limit else Status.BLOCKED_WITH_EVIDENCE
            self.events.append("ITEM_FAILED", item_id, {
                "reason": reason, "attempt": item.attempts, "next_status": item.status.value,
            })
            return item.status
    def request_human_approval(self, item_id: str, reason: str) -> None:
        item = self._item(item_id)
        if item_id in self._approval_requests:
            raise ValueError(f"{item_id} already has a pending approval request")
        if item.status not in {Status.IN_PROGRESS, Status.REVIEW}:
            raise ValueError("human approval can only be requested for active work")
        if not reason.strip():
            raise ValueError("approval reason is required")
        prior_status = item.status
        self._approval_requests[item_id] = {
            "reason": reason,
            "requested_from": prior_status.value,
        }
        item.status = Status.HUMAN_APPROVAL_REQUIRED
        item.reason = reason
        self.events.append("HUMAN_APPROVAL_REQUESTED", item_id, {
            "reason": reason, "requested_from": prior_status.value,
        })

    def approve_human_request(self, item_id: str, approver: str, decision_reason: str) -> None:
        """Resolve approval without bypassing the independent evidence review."""
        item = self._item(item_id)
        request = self._approval_requests.get(item_id)
        if item.status != Status.HUMAN_APPROVAL_REQUIRED or request is None:
            raise ValueError(f"{item_id} has no pending human approval")
        if not approver.strip() or not decision_reason.strip():
            raise ValueError("approver identity and decision reason are required")
        item.status = Status.REVIEW
        item.reason = None
        del self._approval_requests[item_id]
        self.events.append("HUMAN_APPROVAL_GRANTED", item_id, {
            "approver": approver,
            "decision_reason": decision_reason,
            "requested_from": request["requested_from"],
        })

    def reject_human_request(self, item_id: str, approver: str, decision_reason: str) -> None:
        """Return rejected work for revision; never silently mark it complete."""
        item = self._item(item_id)
        request = self._approval_requests.get(item_id)
        if item.status != Status.HUMAN_APPROVAL_REQUIRED or request is None:
            raise ValueError(f"{item_id} has no pending human approval")
        if not approver.strip() or not decision_reason.strip():
            raise ValueError("approver identity and decision reason are required")
        item.status = Status.NEEDS_REVISION
        item.reason = decision_reason
        del self._approval_requests[item_id]
        self.events.append("HUMAN_APPROVAL_REJECTED", item_id, {
            "approver": approver,
            "decision_reason": decision_reason,
            "requested_from": request["requested_from"],
        })

    def requeue_revision(self, item_id: str, actor: str, reason: str) -> Status:
        """Put revised work back into the worker queue without reusing stale evidence."""
        item = self._item(item_id)
        if item.status != Status.NEEDS_REVISION:
            raise ValueError(f"{item_id} is not in NEEDS_REVISION")
        if not actor.strip() or not reason.strip():
            raise ValueError("actor identity and revision reason are required")
        if item.attempts > item.retry_limit:
            item.status = Status.BLOCKED_WITH_EVIDENCE
            item.reason = reason
        else:
            item.status = Status.READY
            item.reason = None
        item.evidence = []
        self.events.append("REVISION_REQUEUED" if item.status == Status.READY else "REVISION_RETRY_EXHAUSTED",
            item_id, {"actor": actor, "reason": reason, "attempts": item.attempts,
                      "retry_limit": item.retry_limit, "next_status": item.status.value})
        return item.status

    def _item(self, item_id: str) -> WorkItem:
        try:
            return self.items[item_id]
        except KeyError as exc:
            raise KeyError(f"unknown work item: {item_id}") from exc

    def _persist_checkpoint(self) -> None:
        if self.checkpoint_path is None:
            return
        from GENESIS.production.engine.checkpoint_store import CheckpointStore
        CheckpointStore(self.checkpoint_path).save(self.checkpoint())

    @classmethod
    def from_checkpoint_file(cls, path: str) -> "ProductionQueue":
        from GENESIS.production.engine.checkpoint_store import CheckpointStore
        queue = cls.from_checkpoint(CheckpointStore(path).load())
        queue.checkpoint_path = path
        queue.events.on_append = queue._persist_checkpoint
        return queue

    def checkpoint(self) -> dict[str, Any]:
        """Return a lossless, JSON-serializable recovery point."""
        return {
            "schema_version": 1,
            "items": [
                {
                    "id": item.id,
                    "source_number": item.source_number,
                    "title": item.title,
                    "owner": item.owner,
                    "dependencies": list(item.dependencies),
                    "status": item.status.value,
                    "attempts": item.attempts,
                    "retry_limit": item.retry_limit,
                    "evidence": [asdict(record) for record in item.evidence],
                    "reason": item.reason,
                    "schedule_enabled": item.schedule_enabled,
                    "stage_number": item.stage_number,
                    "stage_title": item.stage_title,
                    "work_package": item.work_package,
                    "claimed_by": item.claimed_by,
                    "lease_expires_at": item.lease_expires_at,
                }
                for item in sorted(self.items.values(), key=lambda row: row.source_number)
            ],
            "approval_requests": {
                key: dict(value) for key, value in sorted(self._approval_requests.items())
            },
            "events": list(self.events.events),
        }

    @classmethod
    def from_checkpoint(cls, data: Mapping[str, Any]) -> "ProductionQueue":
        """Restore a checkpoint only when its schema, references and event chain validate."""
        if data.get("schema_version") != 1:
            raise ValueError("unsupported production checkpoint schema_version")
        rows = data.get("items")
        if not isinstance(rows, list) or not rows:
            raise ValueError("checkpoint items must be a non-empty list")
        items: list[WorkItem] = []
        for row in rows:
            try:
                items.append(WorkItem(
                    id=row["id"],
                    source_number=int(row["source_number"]),
                    title=row["title"],
                    owner=row["owner"],
                    dependencies=tuple(row.get("dependencies", [])),
                    status=Status(row["status"]),
                    attempts=int(row.get("attempts", 0)),
                    retry_limit=int(row.get("retry_limit", 2)),
                    evidence=[Evidence(**record) for record in row.get("evidence", [])],
                    reason=row.get("reason"),
                    schedule_enabled=bool(row.get("schedule_enabled", False)),
                    stage_number=row.get("stage_number"),
                    stage_title=row.get("stage_title"),
                    work_package=row.get("work_package"),
                    claimed_by=row.get("claimed_by"),
                    lease_expires_at=row.get("lease_expires_at"),
                ))
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError(f"invalid checkpoint work item: {exc}") from exc
        queue = cls(items)
        approvals = data.get("approval_requests", {})
        if not isinstance(approvals, dict):
            raise ValueError("checkpoint approval_requests must be an object")
        for item_id, request in approvals.items():
            item = queue._item(item_id)
            if item.status != Status.HUMAN_APPROVAL_REQUIRED or not isinstance(request, dict):
                raise ValueError(f"invalid pending approval for {item_id}")
            if not request.get("reason") or not request.get("requested_from"):
                raise ValueError(f"incomplete pending approval for {item_id}")
        for item in queue.items.values():
            if item.status == Status.HUMAN_APPROVAL_REQUIRED and item.id not in approvals:
                raise ValueError(f"missing pending approval record for {item.id}")
        queue._approval_requests = {key: dict(value) for key, value in approvals.items()}
        queue.events = EventLog.restore(data.get("events", []))
        return queue

    def snapshot(self) -> dict[str, Any]:
        counts: dict[str, int] = {}
        for item in self.items.values():
            counts[item.status.value] = counts.get(item.status.value, 0) + 1
        return {
            "total": len(self.items),
            "counts": counts,
            "items": [
                {
                    "id": item.id, "source_number": item.source_number,
                    "title": item.title, "owner": item.owner,
                    "dependencies": list(item.dependencies), "status": item.status.value,
                    "attempts": item.attempts, "reason": item.reason,
                    "stage_number": item.stage_number, "stage_title": item.stage_title,
                    "work_package": item.work_package,
                }
                for item in sorted(self.items.values(), key=lambda row: row.source_number)
            ],
            "event_log_valid": self.events.verify(),
        }
