#!/usr/bin/env python3
"""Fail-closed structural and provenance checks for AAPS baseline manifests."""
from __future__ import annotations

import argparse
import hashlib
import json
import glob
from pathlib import Path
from typing import Any


def _git_blob_sha(path: Path) -> str:
    data = path.read_bytes()
    header = b"blob " + str(len(data)).encode("ascii") + bytes([0])
    return hashlib.sha1(header + data).hexdigest()


def _within_root(root: Path, candidate: Path) -> bool:
    try:
        candidate.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def validate_documents(graph: dict[str, Any], artifact_map: dict[str, Any],
                       repo_root: Path, pipeline: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    root = repo_root.resolve()

    if graph.get("schema") != "aaps.production-dependency-graph":
        errors.append("graph: unexpected schema")
    if graph.get("execution_authority") is not False:
        errors.append("graph: execution_authority must remain false")
    if graph.get("scheduling_enabled") is not False:
        errors.append("graph: scheduling_enabled must remain false")

    nodes = graph.get("nodes", [])
    node_ids = [n.get("id") for n in nodes]
    if len(node_ids) != len(set(node_ids)):
        errors.append("graph: duplicate node IDs")
    node_set = set(node_ids)
    adjacency = {node_id: [] for node_id in node_set}
    edge_pairs: set[tuple[str, str]] = set()

    for edge in graph.get("edges", []):
        source, target = edge.get("from"), edge.get("to")
        if source not in node_set or target not in node_set:
            errors.append(f"graph: dangling edge {source!r} -> {target!r}")
            continue
        pair = (source, target)
        if pair in edge_pairs:
            errors.append(f"graph: duplicate edge pair {source!r} -> {target!r}")
        edge_pairs.add(pair)
        classes = edge.get("evidence_classes", [])
        if not isinstance(classes, list) or not classes or not all(
            isinstance(item, str) and item for item in classes
        ):
            errors.append(f"graph: edge {source!r} -> {target!r} lacks evidence_classes")
        adjacency[source].append(target)

    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node: str) -> None:
        if node in visiting:
            errors.append(f"graph: dependency cycle reaches {node!r}")
            return
        if node in visited:
            return
        visiting.add(node)
        for child in adjacency.get(node, []):
            visit(child)
        visiting.remove(node)
        visited.add(node)

    for node in node_set:
        visit(node)

    products = pipeline.get("products", {})
    for instance in graph.get("gate_instances", []):
        product_id = instance.get("product_id")
        product = products.get(product_id)
        if product is None:
            errors.append(f"gate instance: missing GENESIS product {product_id!r}")
            continue
        gate_ids = instance.get("gate_ids", [])
        statuses = instance.get("source_statuses", [])
        actual_gates = product.get("gates", {})
        if len(gate_ids) != len(statuses):
            errors.append(f"gate instance {product_id}: gate/status lengths differ")
        for gate_id, recorded_status in zip(gate_ids, statuses):
            actual = actual_gates.get(gate_id)
            if actual is None:
                errors.append(f"gate instance {product_id}: missing {gate_id}")
            elif actual.get("status") != recorded_status:
                errors.append(
                    f"gate instance {product_id}/{gate_id}: "
                    f"recorded {recorded_status!r}, source {actual.get('status')!r}"
                )

    for source_name in ("source_registry", "source_genesis"):
        source = graph.get(source_name, {})
        relative, expected = source.get("path"), source.get("blob_sha")
        if not relative or not expected:
            errors.append(f"graph: {source_name} path/blob_sha missing")
            continue
        candidate = root / relative
        if not _within_root(root, candidate) or not candidate.is_file():
            errors.append(f"graph: {source_name} source file missing or escapes repository")
        elif _git_blob_sha(candidate) != expected:
            errors.append(f"graph: {source_name} blob SHA mismatch")

    if artifact_map.get("schema") != "aaps.artifact-ownership-interface-map":
        errors.append("artifact map: unexpected schema")
    artifact_ids: set[str] = set()
    for record in artifact_map.get("records", []):
        artifact_id = record.get("artifact_id")
        if not artifact_id or artifact_id in artifact_ids:
            errors.append(f"artifact map: missing or duplicate artifact_id {artifact_id!r}")
        artifact_ids.add(artifact_id)
        raw_path = record.get("path", "")
        if not raw_path:
            errors.append(f"artifact {artifact_id!r}: path missing")
            continue
        relative = Path(raw_path)
        if relative.is_absolute() or ".." in relative.parts:
            errors.append(f"artifact {artifact_id!r}: unsafe repository-relative path {raw_path!r}")
            continue
        matches = [Path(p) for p in glob.glob(str(root / raw_path))]
        if any(not _within_root(root, item) for item in matches):
            errors.append(f"artifact {artifact_id!r}: resolved path escapes repository")
            continue
        if not matches:
            errors.append(f"artifact {artifact_id!r}: path has no repository match: {raw_path}")
            continue
        if raw_path.endswith("/") and not any(item.is_dir() for item in matches):
            errors.append(f"artifact {artifact_id!r}: expected directory: {raw_path}")
        elif not raw_path.endswith("/") and not any(item.is_file() for item in matches):
            errors.append(f"artifact {artifact_id!r}: expected file match: {raw_path}")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    root = args.repo_root.resolve()
    try:
        graph = json.loads((root / "AAPS/architecture/production_dependency_graph.v0.1.0.json").read_text(encoding="utf-8"))
        artifact_map = json.loads((root / "AAPS/contracts/artifact_ownership_interface_map.v0.1.0.json").read_text(encoding="utf-8"))
        pipeline = json.loads((root / "GENESIS/production/apo-chemu/PRODUCTION_PIPELINE.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"INPUT ERROR: {exc}")
        return 2
    errors = validate_documents(graph, artifact_map, root, pipeline)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        print(f"FAILED: {len(errors)} validation error(s)")
        return 1
    print(
        f"PASS: {len(graph.get('nodes', []))} nodes, "
        f"{len(graph.get('edges', []))} unique dependency edges, "
        f"{len(artifact_map.get('records', []))} artifact records, "
        f"{len(graph.get('gate_instances', []))} gate instances; "
        "source SHAs and repository paths verified."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
