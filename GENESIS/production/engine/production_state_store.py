"""Atomic joint recovery point for production queue and artifact registry."""
from __future__ import annotations
from pathlib import Path
from typing import Any
from GENESIS.production.engine.artifact_registry import ArtifactRegistry
from GENESIS.production.engine.checkpoint_store import CheckpointStore
from GENESIS.production.engine.production_queue import ProductionQueue, Status

class ProductionStateStore:
    """Persist both production state machines in one atomic checkpoint envelope."""
    def __init__(self, path: str | Path) -> None:
        self._store = CheckpointStore(path)

    def save(self, queue: ProductionQueue, registry: ArtifactRegistry) -> str:
        self._validate(queue, registry)
        return self._store.save({
            "state_schema": 1,
            "queue": queue.checkpoint(),
            "artifacts": registry.checkpoint(),
        })

    def load(self) -> tuple[ProductionQueue, ArtifactRegistry]:
        payload = self._store.load()
        if payload.get("state_schema") != 1:
            raise ValueError("unsupported unified production state schema")
        queue = ProductionQueue.from_checkpoint(payload.get("queue", {}))
        registry = ArtifactRegistry.from_checkpoint(payload.get("artifacts", {}))
        self._validate(queue, registry)
        return queue, registry

    @staticmethod
    def _validate(queue: ProductionQueue, registry: ArtifactRegistry) -> None:
        if not registry.verify() or not queue.events.verify():
            raise ValueError("production state contains an invalid event chain")
        for artifact_id in sorted({row["artifact_id"] for row in registry.checkpoint()["versions"]}):
            for version in registry.history(artifact_id):
                try:
                    item = queue.items[version["source_item"]]
                except KeyError as exc:
                    raise ValueError(f"artifact {artifact_id} references unknown source item") from exc
                if item.status != Status.ACCEPTED:
                    raise ValueError(f"artifact {artifact_id} source item is not ACCEPTED")
                if not any(e.test_result == "passed" and e.commit == version["commit"] for e in item.evidence):
                    raise ValueError(f"artifact {artifact_id} has no matching accepted evidence")