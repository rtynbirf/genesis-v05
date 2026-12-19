#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Lossless PID0/PID1 interoperability kernel for WTIE (stdlib only)."""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
import hashlib
import json
from typing import Any


class InteropError(ValueError):
    """Invalid, ambiguous, or lossy interoperability input."""


@dataclass(frozen=True)
class TermMapping:
    source_system: str
    source_term: str
    canonical_type: str
    mapping_version: str
    relation: str | None = None


def _required_text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise InteropError(f"{field} must be a non-empty string")
    return value.strip()


def _canonical_json(value: Any) -> bytes:
    try:
        return json.dumps(value, ensure_ascii=False, sort_keys=True,
                          separators=(",", ":"), allow_nan=False).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise InteropError("source record must be finite JSON data") from exc


def _source_digest(record: dict) -> str:
    return hashlib.sha256(_canonical_json(record)).hexdigest()


def _index_mappings(mappings: list[TermMapping]) -> dict:
    if not isinstance(mappings, list):
        raise InteropError("mappings must be a list")
    index = {}
    for item in mappings:
        if not isinstance(item, TermMapping):
            raise InteropError("each mapping must be a TermMapping")
        key = (_required_text(item.source_system, "mapping.source_system"),
               _required_text(item.source_term, "mapping.source_term"))
        value = (_required_text(item.canonical_type, "mapping.canonical_type"),
                 _required_text(item.mapping_version, "mapping.mapping_version"),
                 item.relation)
        if key in index and index[key] != value:
            raise InteropError(f"ambiguous mapping for {key[0]}:{key[1]}")
        index[key] = value
    return index


def normalize_source_record(record: dict, mappings: list[TermMapping]) -> dict:
    """Map one PID0 record while preserving exact source data and its digest."""
    if not isinstance(record, dict):
        raise InteropError("record must be an object")
    source_system = _required_text(record.get("source_system"), "source_system")
    source_id = _required_text(record.get("source_id"), "source_id")
    source_term = _required_text(record.get("source_term"), "source_term")
    mapping = _index_mappings(mappings).get((source_system, source_term))
    return {
        "canonical_id": f"{source_system}:{source_id}",
        "canonical_type": mapping[0] if mapping else "UNMAPPED",
        "relation": mapping[2] if mapping else None,
        "mapping_status": "MAPPED" if mapping else "UNMAPPED",
        "mapping_version": mapping[1] if mapping else None,
        "source_record_sha256": _source_digest(record),
        "source": {
            "system": source_system, "id": source_id, "term": source_term,
            "record": deepcopy(record),
        },
    }


def normalize_graph(records: list[dict], mappings: list[TermMapping]) -> dict:
    """Build a lossless graph; reject duplicate IDs, ambiguous maps and dangling edges."""
    if not isinstance(records, list):
        raise InteropError("records must be a list")
    _index_mappings(mappings)
    nodes = [normalize_source_record(record, mappings) for record in records]
    ids = [node["canonical_id"] for node in nodes]
    if len(ids) != len(set(ids)):
        raise InteropError("duplicate source identity")
    known = set(ids)
    edges = []
    for record, node in zip(records, nodes):
        target = record.get("target_source_id")
        if target is None:
            continue
        target_system = _required_text(
            record.get("target_source_system", node["source"]["system"]),
            "target_source_system")
        target_id = f"{target_system}:{_required_text(target, 'target_source_id')}"
        if target_id not in known:
            raise InteropError(f"dangling relation target: {target_id}")
        edges.append({
            "from": node["canonical_id"], "to": target_id,
            "source_relation": record.get("source_relation"),
            "relation": record.get("canonical_relation"),
            "provenance": {"source_system": node["source"]["system"],
                           "source_record_id": node["source"]["id"]},
        })
    return {
        "schema": "GENESIS-WTIE-INTEROP-0.2",
        "nodes": nodes,
        "edges": edges,
        "unmapped_terms": sorted({n["source"]["term"] for n in nodes
                                  if n["mapping_status"] == "UNMAPPED"}),
        "lossless_source_retention": True,
    }


def verify_round_trip(graph: dict) -> bool:
    """Detect source-payload tampering, malformed nodes and duplicate identities."""
    if not isinstance(graph, dict) or graph.get("lossless_source_retention") is not True:
        return False
    nodes = graph.get("nodes")
    if not isinstance(nodes, list):
        return False
    seen = set()
    expected_unmapped = set()
    for node in nodes:
        try:
            source = node["source"]
            record = source["record"]
            key = (source["system"], source["id"])
            if key in seen or not isinstance(record, dict):
                return False
            seen.add(key)
            if (record.get("source_id") != source["id"]
                    or record.get("source_term") != source["term"]
                    or record.get("source_system") != source["system"]
                    or node["canonical_id"] != f"{source['system']}:{source['id']}"
                    or node["source_record_sha256"] != _source_digest(record)):
                return False
            if node.get("mapping_status") == "UNMAPPED":
                if node.get("canonical_type") != "UNMAPPED":
                    return False
                expected_unmapped.add(source["term"])
            elif node.get("mapping_status") != "MAPPED":
                return False
        except (KeyError, TypeError, InteropError):
            return False
    if graph.get("unmapped_terms") != sorted(expected_unmapped):
        return False
    known_ids = {f"{system}:{source_id}" for system, source_id in seen}
    edges = graph.get("edges")
    if not isinstance(edges, list):
        return False
    for edge in edges:
        if not isinstance(edge, dict):
            return False
        if edge.get("from") not in known_ids or edge.get("to") not in known_ids:
            return False
        provenance = edge.get("provenance")
        if not isinstance(provenance, dict) or edge["from"] != (
                f"{provenance.get('source_system')}:{provenance.get('source_record_id')}"):
            return False
    return True
