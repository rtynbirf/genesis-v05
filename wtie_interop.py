"""WTIE PID0→PID1 interoperability kernel.

PID0 is a non-directional catalogue of external vocabularies and practices.
PID1 composes them through explicit, provenance-bearing mappings. This module
never treats a merely related concept as equivalent and never silently drops
unmapped source concepts. Standard-library only.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Iterable


RELATIONS = {"EXACT", "BROADER_THAN", "NARROWER_THAN", "RELATED_TO"}


class MappingError(ValueError):
    pass


@dataclass(frozen=True, order=True)
class Concept:
    system: str
    concept_id: str
    label: str

    def __post_init__(self):
        if not all(isinstance(v, str) and v.strip()
                   for v in (self.system, self.concept_id, self.label)):
            raise MappingError("concept system, concept_id and label are required")


@dataclass(frozen=True)
class Mapping:
    source: Concept
    target: Concept
    relation: str
    source_reference: str
    rationale: str

    def __post_init__(self):
        if self.relation not in RELATIONS:
            raise MappingError(f"unsupported mapping relation: {self.relation}")
        if not self.source_reference.strip() or not self.rationale.strip():
            raise MappingError("mapping provenance and rationale are mandatory")


class MappingRegistry:
    """Immutable-in-use mapping catalogue with explicit ambiguity reporting."""

    def __init__(self, mappings: Iterable[Mapping] = ()):
        self._mappings: list[Mapping] = []
        for mapping in mappings:
            self.register(mapping)

    def register(self, mapping: Mapping) -> None:
        if not isinstance(mapping, Mapping):
            raise MappingError("expected Mapping")
        for current in self._mappings:
            if current == mapping:
                return
            if (current.source == mapping.source
                    and current.relation == mapping.relation == "EXACT"
                    and current.target != mapping.target):
                raise MappingError(
                    "conflicting EXACT mappings; preserve alternatives explicitly"
                )
        self._mappings.append(mapping)
        self._mappings.sort(
            key=lambda m: (m.source.system, m.source.concept_id,
                           m.relation, m.target.system, m.target.concept_id)
        )

    def resolve(self, source: Concept) -> dict:
        candidates = [m for m in self._mappings if m.source == source]
        exact = [m for m in candidates if m.relation == "EXACT"]
        if len(exact) == 1:
            status = "EXACT"
        elif len(exact) > 1:
            status = "AMBIGUOUS"
        elif candidates:
            status = "RELATED_ONLY"
        else:
            status = "UNMAPPED"
        return {
            "status": status,
            "source": asdict(source),
            "candidates": [
                {"target": asdict(m.target), "relation": m.relation,
                 "source_reference": m.source_reference,
                 "rationale": m.rationale}
                for m in candidates
            ],
            "lossless": status == "EXACT",
            "requires_review": status != "EXACT",
        }

    def export(self) -> list[dict]:
        return [
            {"source": asdict(m.source), "target": asdict(m.target),
             "relation": m.relation, "source_reference": m.source_reference,
             "rationale": m.rationale}
            for m in self._mappings
        ]
