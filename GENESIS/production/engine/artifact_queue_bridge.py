"""Acceptance-gated bridge between the production queue and artifact registry."""
from __future__ import annotations
from typing import Any, Mapping
from GENESIS.production.engine.artifact_registry import ArtifactRegistry
from GENESIS.production.engine.production_queue import ProductionQueue, Status

def publish_accepted_result(queue: ProductionQueue, registry: ArtifactRegistry,
                            item_id: str, artifact_id: str, content: bytes, *,
                            commit: str, parents: list[str] | None = None,
                            media_type: str = "application/octet-stream") -> dict[str, Any]:
    """Publish an artifact only after independent queue acceptance."""
    item = queue._item(item_id)
    if item.status != Status.ACCEPTED:
        raise ValueError(f"{item_id}: artifact publication requires ACCEPTED status")
    if not item.evidence or any(row.test_result != "passed" for row in item.evidence):
        raise ValueError(f"{item_id}: accepted item has no passing evidence")
    evidence_commits = {row.commit for row in item.evidence}
    if commit not in evidence_commits:
        raise ValueError(f"{item_id}: publication commit is not present in accepted evidence")
    return registry.publish(artifact_id, content, source_item=item_id,
                            producer=item.owner, commit=commit, parents=parents,
                            media_type=media_type)

def validate_pinned_inputs(registry: ArtifactRegistry,
                           pinned_inputs: Mapping[str, str]) -> dict[str, dict[str, Any]]:
    """Resolve exact input versions and reject pins that are no longer latest."""
    if not isinstance(pinned_inputs, Mapping) or not pinned_inputs:
        raise ValueError("at least one pinned input is required")
    resolved = {}
    stale = []
    for artifact_id, pinned_sha in sorted(pinned_inputs.items()):
        if not isinstance(artifact_id, str) or not artifact_id.strip():
            raise ValueError("pinned input artifact_id is required")
        if not isinstance(pinned_sha, str) or len(pinned_sha) != 64:
            raise ValueError(f"{artifact_id}: pinned sha256 must contain 64 characters")
        pinned = registry.get(artifact_id, pinned_sha)
        latest = registry.get(artifact_id)
        resolved[artifact_id] = pinned
        if latest["sha256"] != pinned_sha:
            stale.append({"artifact_id": artifact_id, "pinned_sha256": pinned_sha,
                          "latest_sha256": latest["sha256"]})
    if stale:
        raise ValueError(f"stale production inputs: {stale}")
    return resolved