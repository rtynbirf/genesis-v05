#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WTIE PID0/PID1 interoperability kernel.

PID0 adapters preserve source vocabulary and provenance. PID1 canonicalization is
explicit and versioned: unknown terms remain opaque instead of being guessed.
Python standard library only; this is a mapping kernel, not a claim of complete
EBUCorePlus/ISAN/Kitsu/SMPTE/PROV-O conformance.
"""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from typing import Any


class InteropError(ValueError):
    """Invalid or lossy interoperability input."""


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


def normalize_source_record(record: dict, mappings: list[TermMapping]) -> dict:
    """Map one PID0 record to PID1 while retaining the complete source record."""
    if not isinstance(record, dict):
        raise InteropError("record must be an object")
    source_system = _required_text(record.get("source_system"), "source_system")
    source_id = _required_text(record.get("source_id"), "source_id")
    source_term = _required_text(record.get("source_term"), "source_term")
    mapping = next((m for m in mappings
                    if m.source_system == source_system and m.source_term == source_term), None)

    return {
        "canonical_id": f"{source_system}:{source_id}",
        "canonical_type": mapping.canonical_type if mapping else "UNMAPPED",
        "relation": mapping.relation if mapping else None,
        "mapping_status": "MAPPED" if mapping else "UNMAPPED",
        "mapping_version": mapping.mapping_version if mapping else None,
        "source": {
            "system": source_system,
            "id": source_id,
            "term": source_term,
            "record": deepcopy(record),
        },
    }


def normalize_graph(records: list[dict], mappings: list[TermMapping]) -> dict:
    """Build a lossless graph envelope; reject duplicate IDs and dangling edges."""
    if not isinstance(records, list) or not isinstance(mappings, list):
        raise InteropError("records and mappings must be lists")
    nodes = [normalize_source_record(record, mappings) for record in records]
    ids = [node["canonical_id"] for node in nodes]
    if len(ids) != len(set(ids)):
        raise InteropError("duplicate source identity")
    known = set(ids)
    edges = []
    for record, node in zip(records, nodes):
        target = record.get("target_source_id")
        if target is not None:
            target = _required_text(target, "target_source_id")
            target_id = f'{node["source"]["system"]}:{target}'
            if target_id not in known:
                raise InteropError(f"dangling relation target: {target_id}")
            edges.append({
                "from": node["canonical_id"],
                "to": target_id,
                "source_relation": record.get("source_relation"),
                "relation": record.get("canonical_relation"),
                "provenance": {
                    "source_system": node["source"]["system"],
                    "source_record_id": node["source"]["id"],
                },
            })
    return {
        "schema": "GENESIS-WTIE-INTEROP-0.1",
        "nodes": nodes,
        "edges": edges,
        "unmapped_terms": sorted({
            node["source"]["term"] for node in nodes
            if node["mapping_status"] == "UNMAPPED"
        }),
        "lossless_source_retention": True,
    }


def verify_round_trip(graph: dict) -> bool:
    """Verify every normalized node still contains its exact original source record."""
    if not isinstance(graph, dict) or graph.get("lossless_source_retention") is not True:
        return False
    nodes = graph.get("nodes")
    if not isinstance(nodes, list):
        return False
    seen = set()
    for node in nodes:
        try:
            source = node["source"]
            key = (source["system"], source["id"])
            if key in seen or not isinstance(source["record"], dict):
                return False
            seen.add(key)
            if source["record"].get("source_id") != source["id"]:
                return False
            if source["record"].get("source_term") != source["term"]:
                return False
            if source["record"].get("source_system") != source["system"]:
                return False
        except (KeyError, TypeError):
            return False
    return True
