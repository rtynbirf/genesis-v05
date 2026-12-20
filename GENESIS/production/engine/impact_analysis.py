"""Deterministic change-impact planning for production artifacts.

This module computes the smallest downstream work set affected by changed
artifact digests. Planning is side-effect free: orchestration decides when
and how to reschedule the returned items.
"""
from __future__ import annotations

import hashlib
import json
from collections import deque
from typing import Any, Iterable, Mapping


def _digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
        separators=(",", ":")).encode("utf-8")).hexdigest()


def plan_artifact_impact(previous: Mapping[str, Mapping[str, Any]],
                         current: Mapping[str, Mapping[str, Any]],
                         item_dependencies: Mapping[str, Iterable[str]]) -> dict[str, Any]:
    """Return changed artifacts and transitive consumers in deterministic order."""
    for label, manifest in (("previous", previous), ("current", current)):
        if not isinstance(manifest, Mapping):
            raise ValueError(f"{label} artifact manifest must be an object")
        for artifact_id, record in manifest.items():
            if not isinstance(artifact_id, str) or not artifact_id.strip() or not isinstance(record, Mapping):
                raise ValueError(f"{label} manifest has an invalid artifact record")
            digest = record.get("sha256")
            consumers = record.get("consumers")
            if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
                raise ValueError(f"{label} artifact {artifact_id} has invalid sha256")
            if not isinstance(consumers, list) or any(not isinstance(x, str) or not x.strip() for x in consumers):
                raise ValueError(f"{label} artifact {artifact_id} consumers must be item IDs")

    graph = {}
    for item_id, dependencies in item_dependencies.items():
        deps = list(dependencies)
        if not isinstance(item_id, str) or not item_id.strip() or any(not isinstance(x, str) or not x.strip() for x in deps):
            raise ValueError("dependency graph contains invalid item IDs")
        if len(deps) != len(set(deps)):
            raise ValueError(f"{item_id}: duplicate dependencies")
        graph[item_id] = set(deps)
    unknown = sorted({d for deps in graph.values() for d in deps} - set(graph))
    if unknown:
        raise ValueError(f"dependency graph contains unknown items: {unknown}")

    changed = [aid for aid in sorted(set(previous) | set(current))
               if aid not in previous or aid not in current
               or previous[aid]["sha256"] != current[aid]["sha256"]]
    direct = set()
    for aid in changed:
        direct.update(previous.get(aid, {}).get("consumers", []))
        direct.update(current.get(aid, {}).get("consumers", []))
    unknown_consumers = sorted(direct - set(graph))
    if unknown_consumers:
        raise ValueError(f"artifact manifest contains unknown consumers: {unknown_consumers}")

    impacted = set(direct)
    frontier = deque(sorted(direct))
    while frontier:
        prerequisite = frontier.popleft()
        for consumer in sorted(x for x, deps in graph.items() if prerequisite in deps):
            if consumer not in impacted:
                impacted.add(consumer)
                frontier.append(consumer)

    indegree = {x: len(graph[x] & impacted) for x in impacted}
    ready = sorted(x for x, degree in indegree.items() if degree == 0)
    ordered = []
    while ready:
        item = ready.pop(0)
        ordered.append(item)
        for consumer in sorted(x for x in impacted if item in graph[x]):
            indegree[consumer] -= 1
            if indegree[consumer] == 0:
                ready.append(consumer)
                ready.sort()
    if len(ordered) != len(impacted):
        raise ValueError("dependency graph contains a cycle")
    result = {"changed_artifacts": changed, "direct_consumers": sorted(direct), "impacted_items": ordered}
    result["plan_sha256"] = _digest(result)
    return result