"""Read-only adapter over the pinned COMMONS taskgraph library.

This module adapts AAPS-supplied dependency data to the existing graph solver.
It does not own cycle definitions, execute work, approve releases, or write to
COMMONS. Upstream modules are verified by Git blob SHA before import.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import math
import os
import re
import sys
from pathlib import Path
from typing import Any

ADAPTER_VERSION = "0.1.0"
SOURCE_REPOSITORY = "rtynbirf/commons"
SOURCE_COMMIT = "1f1bf083d3126c17042ca7fa77059adca5f476bc"
SOURCE_VERSION = "0.51.0"
PINNED_FILES = {
    "taskgraph/__init__.py": "781ebf6f34d9f8f1a1746b24ba774f2dc59c3dc0",
    "taskgraph/graph.py": "926cebc641091a293e89097fe9ef00b239c3cc6e",
    "taskgraph/sweep.py": "1155e77df4d455e27495fa24f14de6de54eebad2",
    "taskgraph/schedule.py": "ab7e2a0d5edfde1e639c03730fc167e4f799aee0",
    "taskgraph/semiring.py": "145ca85169ef85053d5f779151698d76fd9ac6e3",
}


class SourcePinMismatch(RuntimeError):
    """The imported COMMONS taskgraph is not the reviewed pinned source."""


def git_blob_sha(content: bytes) -> str:
    header = b"blob " + str(len(content)).encode("ascii") + b"\0"
    return hashlib.sha1(header + content).hexdigest()


def validate_graph_spec(spec: Any) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    if not isinstance(spec, dict):
        raise ValueError("graph specification must be an object")
    if spec.get("schema") != "aaps-dependency-graph":
        raise ValueError("schema must be 'aaps-dependency-graph'")
    if spec.get("version") != "0.1.0":
        raise ValueError("unsupported AAPS dependency graph version")

    nodes = spec.get("nodes")
    edges = spec.get("edges")
    if not isinstance(nodes, list) or not nodes:
        raise ValueError("nodes must be a non-empty array")
    if not isinstance(edges, list):
        raise ValueError("edges must be an array")

    clean_nodes: list[dict[str, Any]] = []
    node_ids: set[str] = set()
    for index, node in enumerate(nodes):
        if not isinstance(node, dict):
            raise ValueError(f"nodes[{index}] must be an object")
        node_id = node.get("id")
        duration = node.get("duration")
        probability = node.get("probability", 1.0)
        if not isinstance(node_id, str) or not node_id.strip():
            raise ValueError(f"nodes[{index}].id must be a non-empty string")
        if node_id in node_ids:
            raise ValueError(f"duplicate node id: {node_id}")
        if type(duration) not in (int, float) or not math.isfinite(duration) or duration < 0:
            raise ValueError(f"nodes[{index}].duration must be a finite non-negative number")
        if type(probability) not in (int, float) or not math.isfinite(probability) or not 0 < probability <= 1:
            raise ValueError(f"nodes[{index}].probability must be in (0, 1]")
        node_ids.add(node_id)
        clean_nodes.append({"id": node_id, "duration": float(duration), "probability": float(probability)})

    clean_edges: list[dict[str, Any]] = []
    seen_edges: set[tuple[str, str]] = set()
    for index, edge in enumerate(edges):
        if not isinstance(edge, dict):
            raise ValueError(f"edges[{index}] must be an object")
        source, target = edge.get("from"), edge.get("to")
        lag = edge.get("lag", 0.0)
        if (not isinstance(source, str) or not isinstance(target, str)
                or source not in node_ids or target not in node_ids):
            raise ValueError(f"edges[{index}] references an unknown node")
        if source == target:
            raise ValueError(f"edges[{index}] self-dependency is not allowed")
        key = (source, target)
        if key in seen_edges:
            raise ValueError(f"duplicate dependency edge: {source}->{target}")
        if type(lag) not in (int, float) or not math.isfinite(lag) or lag < 0:
            raise ValueError(f"edges[{index}].lag must be a finite non-negative number")
        seen_edges.add(key)
        clean_edges.append({"from": source, "to": target, "lag": float(lag)})

    return clean_nodes, clean_edges


def _git_head_sha(root: Path) -> str | None:
    git_marker = root / ".git"
    if git_marker.is_file():
        marker = git_marker.read_text(encoding="utf-8").strip()
        if marker.startswith("gitdir: "):
            git_dir = (root / marker[8:]).resolve()
        else:
            return None
    elif git_marker.is_dir():
        git_dir = git_marker
    else:
        return None

    head = (git_dir / "HEAD").read_text(encoding="utf-8").strip()
    if re.fullmatch(r"[0-9a-f]{40}", head):
        return head
    if head.startswith("ref: "):
        ref = head[5:]
        ref_path = git_dir / ref
        if ref_path.is_file():
            value = ref_path.read_text(encoding="utf-8").strip()
            return value if re.fullmatch(r"[0-9a-f]{40}", value) else None
        packed = git_dir / "packed-refs"
        if packed.is_file():
            for line in packed.read_text(encoding="utf-8").splitlines():
                parts = line.split()
                if len(parts) == 2 and parts[1] == ref and re.fullmatch(r"[0-9a-f]{40}", parts[0]):
                    return parts[0]
    return None


def load_taskgraph(commons_root: str | Path):
    root = Path(commons_root).resolve()
    package_init = (root / "taskgraph" / "__init__.py").resolve()
    actual_commit = _git_head_sha(root)
    if actual_commit != SOURCE_COMMIT:
        raise SourcePinMismatch(
            f"COMMONS commit mismatch: expected {SOURCE_COMMIT}, got {actual_commit!r}"
        )
    if not package_init.is_file():
        raise FileNotFoundError(f"COMMONS taskgraph package not found under {root}")

    for relative_path, expected_sha in PINNED_FILES.items():
        path = root / relative_path
        if not path.is_file():
            raise FileNotFoundError(f"Pinned COMMONS module missing: {relative_path}")
        actual_sha = git_blob_sha(path.read_bytes())
        if actual_sha != expected_sha:
            raise SourcePinMismatch(
                f"{relative_path} drift: expected {expected_sha}, got {actual_sha}"
            )

    loaded = sys.modules.get("taskgraph")
    if loaded is not None:
        loaded_path = Path(getattr(loaded, "__file__", "")).resolve()
        if loaded_path != package_init:
            raise SourcePinMismatch(
                f"another taskgraph package is already loaded: {loaded_path}"
            )
    else:
        sys.path.insert(0, str(root))

    package = importlib.import_module("taskgraph")
    if Path(package.__file__).resolve() != package_init:
        raise SourcePinMismatch("taskgraph imported from an unexpected location")
    for module_name in ("graph", "sweep", "schedule", "semiring"):
        module = importlib.import_module(f"taskgraph.{module_name}")
        expected_module = (root / "taskgraph" / f"{module_name}.py").resolve()
        if Path(module.__file__).resolve() != expected_module:
            raise SourcePinMismatch(f"taskgraph.{module_name} imported from an unexpected location")
    if getattr(package, "__version__", None) != SOURCE_VERSION:
        raise SourcePinMismatch(
            f"taskgraph version mismatch: expected {SOURCE_VERSION}, "
            f"got {getattr(package, '__version__', None)!r}"
        )
    return package


def analyze_graph(spec: Any, commons_root: str | Path) -> dict[str, Any]:
    nodes, edges = validate_graph_spec(spec)
    package = load_taskgraph(commons_root)
    graph = package.TaskGraph(name=str(spec.get("name") or "AAPS dependency graph"))
    for node in nodes:
        graph.add(node["id"], node["duration"], node["probability"])
    for edge in edges:
        graph.dep(edge["from"], edge["to"], w=edge["lag"])

    order, cycles = package.kahn(graph)
    if cycles:
        raise ValueError(f"dependency graph must be acyclic; cycle edges: {cycles[:5]}")

    duration, early, late, slack, critical_path = package.makespan(graph)
    criticality = package.criticality(graph)
    canonical_input = json.dumps(spec, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return {
        "adapter": "aaps.commons-taskgraph-readonly",
        "adapter_version": ADAPTER_VERSION,
        "read_only": True,
        "execution_authorized": False,
        "source": {
            "repository": SOURCE_REPOSITORY,
            "commit": SOURCE_COMMIT,
            "package_version": SOURCE_VERSION,
            "pinned_files": PINNED_FILES,
        },
        "input_sha256": hashlib.sha256(canonical_input).hexdigest(),
        "graph": {
            "node_count": len(nodes),
            "edge_count": len(edges),
            "topological_order": order,
        },
        "analysis": {
            "makespan": duration,
            "earliest_finish": early,
            "latest_finish": late,
            "slack": slack,
            "critical_path": critical_path,
            "criticality": criticality,
        },
        "limitations": [
            "The adapter analyzes only the graph explicitly supplied by its caller.",
            "It does not derive dependencies from the partial Master Cycle Registry reconstruction.",
            "It does not schedule workers, execute tasks, mutate donor repositories, or authorize release.",
            "The upstream COMMONS taskgraph source must match all pinned module blob hashes.",
        ],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("graph", help="path to an AAPS dependency graph JSON file")
    parser.add_argument(
        "--commons-root",
        default=os.environ.get("AAPS_COMMONS_ROOT"),
        help="local checkout of rtynbirf/commons at the pinned source commit",
    )
    args = parser.parse_args(argv)
    if not args.commons_root:
        parser.error("--commons-root or AAPS_COMMONS_ROOT is required")
    try:
        spec = json.loads(Path(args.graph).read_text(encoding="utf-8"))
        result = analyze_graph(spec, args.commons_root)
    except (OSError, json.JSONDecodeError, ValueError, SourcePinMismatch) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
