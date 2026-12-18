#!/usr/bin/env python3
"""Read-only AAPS dependency projection through the pinned COMMONS TaskGraph.

This adapter validates DAG structure only. It deliberately does not call
makespan(), assign durations, write COMMONS run history, or authorize execution.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

COMMONS_COMMIT = "7e2020a686d4e167aefd5b1be296558574d8091d"
OUTPUT_SCHEMA = "aaps.commons-taskgraph-observation"
OUTPUT_VERSION = "0.1.0"


def _node_key(node: dict[str, Any]) -> str:
    namespace = node.get("namespace")
    node_id = node.get("id")
    if not isinstance(namespace, str) or not namespace.strip():
        raise ValueError("node namespace must be a non-empty string")
    if not isinstance(node_id, str) or not node_id.strip():
        raise ValueError("node id must be a non-empty string")
    return f"{namespace}:{node_id}"


def project_dependency_graph(document: dict[str, Any], commons_commit: str = COMMONS_COMMIT) -> dict[str, Any]:
    if not isinstance(document, dict) or document.get("schema") != "aaps.production-dependency-graph":
        raise ValueError("unsupported AAPS dependency graph schema")
    if document.get("execution_authority") is not False or document.get("scheduling_enabled") is not False:
        raise ValueError("dependency snapshot must remain non-executable and scheduling-disabled")
    if commons_commit != COMMONS_COMMIT:
        raise ValueError("COMMONS commit does not match the reviewed pin")

    nodes = document.get("nodes")
    edges = document.get("edges")
    if not isinstance(nodes, list) or not isinstance(edges, list):
        raise ValueError("nodes and edges must be arrays")

    from taskgraph import TaskGraph, kahn

    graph = TaskGraph("AAPS read-only dependency projection")
    key_by_id: dict[str, str] = {}
    for node in nodes:
        if not isinstance(node, dict):
            raise ValueError("each node must be an object")
        key = _node_key(node)
        if key in key_by_id.values():
            raise ValueError(f"duplicate namespaced node: {key}")
        # Zero is a neutral placeholder required by COMMONS' TaskGraph API.
        # It is NOT a duration estimate and is never passed to a scheduler.
        graph.add(key, dur=0.0)
        key_by_id[key] = key

    seen_edges: set[tuple[str, str]] = set()
    for edge in edges:
        if not isinstance(edge, dict):
            raise ValueError("each edge must be an object")
        source = edge.get("from")
        target = edge.get("to")
        matches_source = [n for n in nodes if n.get("id") == source]
        matches_target = [n for n in nodes if n.get("id") == target]
        if len(matches_source) != 1 or len(matches_target) != 1:
            raise ValueError(f"edge endpoints must resolve uniquely: {source!r}->{target!r}")
        u, v = _node_key(matches_source[0]), _node_key(matches_target[0])
        if (u, v) in seen_edges:
            raise ValueError(f"duplicate dependency edge: {u}->{v}")
        seen_edges.add((u, v))
        graph.dep(u, v)

    order, cycles = kahn(graph)
    if cycles or len(order) != len(nodes):
        raise ValueError(f"dependency graph contains cycle(s): {cycles}")

    canonical = json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return {
        "schema": OUTPUT_SCHEMA,
        "schema_version": OUTPUT_VERSION,
        "source_graph_id": document.get("graph_id"),
        "source_graph_sha256": hashlib.sha256(canonical).hexdigest(),
        "commons": {
            "repository": "rtynbirf/commons",
            "commit": commons_commit,
            "package_version": "0.51.0",
            "api": "taskgraph.TaskGraph + taskgraph.kahn",
        },
        "projection": {
            "mode": "dependency_only",
            "node_count": len(nodes),
            "edge_count": len(edges),
            "topological_order": order,
            "durations": "UNKNOWN_NOT_ASSIGNED",
            "critical_path": "NOT_COMPUTED",
        },
        "policy": {
            "read_only": True,
            "execution_authority": False,
            "scheduling_enabled": False,
            "commons_run_history_written": False,
            "source_files_mutated": False,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("graph", type=Path)
    parser.add_argument("--commons-commit", default=COMMONS_COMMIT)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    document = json.loads(args.graph.read_text(encoding="utf-8"))
    result = project_dependency_graph(document, args.commons_commit)
    rendered = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
