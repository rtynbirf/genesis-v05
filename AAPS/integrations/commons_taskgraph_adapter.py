"""Read-only AAPS bridge to rtynbirf/commons taskgraph (SPEC-0011).

This adapter translates an explicit JSON DAG into the upstream TaskGraph API.
It never executes tasks, writes COMMONS run state, or treats reconstructed AAPS
edges as executable authority.
"""
from __future__ import annotations

from typing import Any
import math


class TaskGraphAdapterError(ValueError):
    """Invalid or unsupported AAPS -> COMMONS graph contract."""


def _is_finite_number(value: Any) -> bool:
    """Reject booleans, non-numbers, infinities, NaN and overflowing integers."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(value)
    except (OverflowError, TypeError, ValueError):
        return False


def build_task_graph(payload: dict[str, Any], *, taskgraph_module=None):
    """Build and validate a COMMONS TaskGraph from a versioned AAPS payload.

    Required shape:
      {"schema_version":"aaps.commons-taskgraph.v1",
       "tasks":[{"id":"...", "duration":0, "probability":1}],
       "dependencies":[{"from":"...", "to":"...", "weight":0,
                        "cost":0, "capacity":null}]}

    Returns (graph, topological_order). No scheduling or task execution occurs.
    """
    if not isinstance(payload, dict):
        raise TaskGraphAdapterError("payload must be an object")
    if payload.get("schema_version") != "aaps.commons-taskgraph.v1":
        raise TaskGraphAdapterError("unsupported schema_version")
    tasks = payload.get("tasks")
    dependencies = payload.get("dependencies")
    if not isinstance(tasks, list) or not tasks:
        raise TaskGraphAdapterError("tasks must be a non-empty list")
    if not isinstance(dependencies, list):
        raise TaskGraphAdapterError("dependencies must be a list")

    if taskgraph_module is None:
        try:
            from taskgraph import TaskGraph, kahn
        except ImportError as exc:
            raise TaskGraphAdapterError(
                "COMMONS taskgraph is not installed; install the pinned COMMONS package"
            ) from exc
    else:
        TaskGraph, kahn = taskgraph_module.TaskGraph, taskgraph_module.kahn

    graph = TaskGraph("AAPS")
    ids = set()
    for i, task in enumerate(tasks):
        if not isinstance(task, dict):
            raise TaskGraphAdapterError(f"tasks[{i}] must be an object")
        node = task.get("id")
        if not isinstance(node, str) or not node.strip():
            raise TaskGraphAdapterError(f"tasks[{i}].id must be a non-empty string")
        if node in ids:
            raise TaskGraphAdapterError(f"duplicate task id: {node}")
        duration = task.get("duration", 0)
        probability = task.get("probability", 1)
        if not _is_finite_number(duration):
            raise TaskGraphAdapterError(f"{node}.duration must be finite numeric")
        if not _is_finite_number(probability):
            raise TaskGraphAdapterError(f"{node}.probability must be finite numeric")
        try:
            graph.add(node, dur=duration, prob=probability)
        except (TypeError, ValueError) as exc:
            raise TaskGraphAdapterError(f"invalid task {node}: {exc}") from exc
        ids.add(node)

    seen_edges = set()
    for i, edge in enumerate(dependencies):
        if not isinstance(edge, dict):
            raise TaskGraphAdapterError(f"dependencies[{i}] must be an object")
        source, target = edge.get("from"), edge.get("to")
        if (not isinstance(source, str) or not isinstance(target, str)
                or source not in ids or target not in ids):
            raise TaskGraphAdapterError(f"dependencies[{i}] references unknown task")
        if (source, target) in seen_edges:
            raise TaskGraphAdapterError(f"duplicate dependency: {source}->{target}")
        seen_edges.add((source, target))
        values = [edge.get("weight", 0), edge.get("cost", 0)]
        capacity = edge.get("capacity")
        if any(not _is_finite_number(v) for v in values):
            raise TaskGraphAdapterError(f"dependencies[{i}] weight/cost must be finite numeric")
        if capacity is not None and (
            not _is_finite_number(capacity) or capacity < 0
        ):
            raise TaskGraphAdapterError(f"dependencies[{i}].capacity must be non-negative numeric or null")
        try:
            graph.dep(source, target, w=values[0], cost=values[1], cap=capacity)
        except (TypeError, ValueError) as exc:
            raise TaskGraphAdapterError(f"invalid dependency {source}->{target}: {exc}") from exc

    order, cycles = kahn(graph)
    if cycles:
        raise TaskGraphAdapterError(f"dependency graph contains cycle: {cycles}")
    return graph, order
