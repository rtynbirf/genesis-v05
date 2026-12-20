"""One-step worker orchestration over the existing GENESIS production kernel."""
from __future__ import annotations
from collections.abc import Callable, Mapping
from typing import Any
from GENESIS.production.engine.artifact_queue_bridge import publish_accepted_result
from GENESIS.production.engine.artifact_registry import ArtifactRegistry
from GENESIS.production.engine.production_queue import Evidence, ProductionQueue
from GENESIS.production.engine.production_state_store import ProductionStateStore

Worker = Callable[[Any], Mapping[str, Any]]

class ProductionOrchestrator:
    """Dispatch one explicitly assigned task and persist every safe transition.

    Worker contract: return {evidence: [Evidence | dict], artifact_id: str,
    content: bytes, commit: str, parents?: [sha256], media_type?: str}.
    Reviewer identity is supplied by the independent review integration.
    """
    def __init__(self, queue: ProductionQueue, registry: ArtifactRegistry,
                 state_store: ProductionStateStore) -> None:
        self.queue = queue
        self.registry = registry
        self.state_store = state_store

    def run_once(self, worker_id: str, worker: Worker, *, reviewer: str,
                 lease_seconds: float = 900, now: float | None = None) -> dict[str, Any]:
        if not callable(worker):
            raise TypeError("worker must be callable")
        if not reviewer.strip():
            raise ValueError("independent reviewer identity is required")
        item = self.queue.claim_next(worker_id, lease_seconds=lease_seconds, now=now)
        if item is None:
            self.state_store.save(self.queue, self.registry)
            return {"status": "NO_WORK", "worker": worker_id}
        lease_generation = item.attempts
        self.state_store.save(self.queue, self.registry)
        try:
            result = worker(item)
            if not isinstance(result, Mapping):
                raise ValueError("worker result must be an object")
            raw_evidence = result.get("evidence")
            if not isinstance(raw_evidence, list) or not raw_evidence:
                raise ValueError("worker must return non-empty evidence")
            evidence = [row if isinstance(row, Evidence) else Evidence(**row) for row in raw_evidence]
            for record in evidence:
                record.validate()
            artifact_id = result.get("artifact_id")
            content = result.get("content")
            commit = result.get("commit")
            parents = result.get("parents")
            media_type = result.get("media_type", "application/octet-stream")
            if not isinstance(artifact_id, str) or not artifact_id.strip() or not isinstance(content, bytes):
                raise ValueError("worker result requires artifact_id and bytes content")
            if not isinstance(commit, str) or not commit.strip():
                raise ValueError("worker result requires a non-empty commit")
            if not isinstance(media_type, str) or not media_type.strip():
                raise ValueError("worker result requires a non-empty media_type")
            if parents is not None and (not isinstance(parents, list) or any(not isinstance(parent, str) for parent in parents)):
                raise ValueError("parents must be a list of artifact sha256 references")
            if any(record.commit != commit for record in evidence if record.test_result == "passed"):
                raise ValueError("publication commit must match passing evidence")
            if any(not self.registry.has_version(parent) for parent in (parents or [])):
                raise ValueError("worker result references an unknown parent artifact version")
            self.queue.submit(item.id, evidence, worker_id=worker_id, expected_attempt=lease_generation)
            self.state_store.save(self.queue, self.registry)
            if self.queue.items[item.id].status.value != "REVIEW":
                return {"status": self.queue.items[item.id].status.value, "item_id": item.id}
            self.queue.accept(item.id, reviewer)
            self.state_store.save(self.queue, self.registry)
            artifact = publish_accepted_result(self.queue, self.registry, item.id, artifact_id, content,
                commit=commit, parents=result.get("parents"), media_type=result.get("media_type", "application/octet-stream"))
            self.state_store.save(self.queue, self.registry)
            return {"status": "ACCEPTED", "item_id": item.id, "artifact": artifact}
        except Exception as exc:
            current = self.queue.items[item.id]
            if current.status.value == "IN_PROGRESS":
                self.queue.fail(item.id, f"worker execution failed: {type(exc).__name__}: {exc}", worker_id=worker_id, expected_attempt=lease_generation)
            self.state_store.save(self.queue, self.registry)
            raise