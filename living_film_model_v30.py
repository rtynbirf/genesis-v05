#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS 3.0 — Living Film Model (executable core).

Pure, deterministic projection of film continuity state.
Does not own storage, media, or Runtime. Callers own events and persist snapshots.

Invariants:
- immutable entity identity, versioned mutable state
- every transition has causal parent + revision check
- impact analysis returns only truly dependent artifacts
- shot context is assembled from current consistent snapshot
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Any, Optional


class EntityKind(str, Enum):
    CHARACTER = "character"
    PROP = "prop"
    LOCATION = "location"
    EVENT = "event"
    SHOT = "shot"
    SEQUENCE = "sequence"
    SOUND = "sound"
    VISUAL_RULE = "visual_rule"


class TransitionType(str, Enum):
    CREATE = "create"
    UPDATE = "update"
    TRANSFER = "transfer"          # object changes owner
    APPEAR = "appear"
    DISAPPEAR = "disappear"
    EMOTION = "emotion"
    KNOWLEDGE = "knowledge"
    RELATION = "relation"
    TIMING = "timing"              # editorial
    VISUAL = "visual"


@dataclass(frozen=True)
class EntityRef:
    kind: EntityKind
    entity_id: str

    def key(self) -> str:
        return f"{self.kind.value}:{self.entity_id}"


@dataclass
class EntityState:
    ref: EntityRef
    revision: int
    attrs: dict[str, Any]
    causal_parent: Optional[str] = None  # event_id that produced this revision

    def fingerprint(self) -> str:
        payload = {
            "key": self.ref.key(),
            "revision": self.revision,
            "attrs": self.attrs,
            "causal_parent": self.causal_parent,
        }
        raw = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()


@dataclass
class FilmEvent:
    event_id: str
    sequence: int
    transition: TransitionType
    target: EntityRef
    payload: dict[str, Any]
    parent_event_ids: list[str] = field(default_factory=list)
    expected_revision: Optional[int] = None  # for optimistic concurrency

    def fingerprint(self) -> str:
        payload = asdict(self)
        raw = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()


@dataclass
class ImpactReport:
    changed_entities: list[str]
    invalidated_shots: list[str]
    invalidated_artifacts: list[str]
    reasons: dict[str, str]


class LivingFilmModel:
    """In-memory causal film state. Replayable. Fail-closed."""

    def __init__(self) -> None:
        self._entities: dict[str, EntityState] = {}
        self._events: list[FilmEvent] = []
        self._event_index: dict[str, FilmEvent] = {}
        self._shot_deps: dict[str, set[str]] = {}  # shot_id -> set of entity keys
        self._chain_hash: str = "GENESIS-LFM-0"

    # ------------------------------------------------------------------ API

    def apply(self, event: FilmEvent) -> EntityState:
        if event.event_id in self._event_index:
            existing = self._event_index[event.event_id]
            if existing.fingerprint() != event.fingerprint():
                raise ValueError(f"conflicting event_id {event.event_id}")
            # exact replay → return current state of target
            key = event.target.key()
            if key not in self._entities:
                raise ValueError(f"replay of create missing entity {key}")
            return self._entities[key]

        if event.sequence != len(self._events):
            raise ValueError(
                f"out-of-order event: expected sequence {len(self._events)}, got {event.sequence}"
            )

        for pid in event.parent_event_ids:
            if pid not in self._event_index:
                raise ValueError(f"unknown parent event {pid}")

        key = event.target.key()
        current = self._entities.get(key)

        if event.transition == TransitionType.CREATE:
            if current is not None:
                raise ValueError(f"entity already exists: {key}")
            new_state = EntityState(
                ref=event.target,
                revision=0,
                attrs=dict(event.payload),
                causal_parent=event.event_id,
            )
        else:
            if current is None:
                raise ValueError(f"entity does not exist: {key}")
            if event.expected_revision is not None and event.expected_revision != current.revision:
                raise ValueError(
                    f"stale revision for {key}: expected {event.expected_revision}, "
                    f"actual {current.revision}"
                )
            new_attrs = dict(current.attrs)
            new_attrs.update(event.payload)
            new_state = EntityState(
                ref=event.target,
                revision=current.revision + 1,
                attrs=new_attrs,
                causal_parent=event.event_id,
            )

        self._entities[key] = new_state
        self._events.append(event)
        self._event_index[event.event_id] = event
        self._chain_hash = hashlib.sha256(
            (self._chain_hash + event.fingerprint()).encode("utf-8")
        ).hexdigest()
        return new_state

    def register_shot_dependencies(self, shot_id: str, entity_keys: list[str]) -> None:
        self._shot_deps[shot_id] = set(entity_keys)

    def impact_analysis(self, changed_keys: list[str]) -> ImpactReport:
        changed = set(changed_keys)
        invalidated_shots: list[str] = []
        reasons: dict[str, str] = {}
        for shot_id, deps in self._shot_deps.items():
            overlap = changed & deps
            if overlap:
                invalidated_shots.append(shot_id)
                reasons[shot_id] = f"depends on {sorted(overlap)}"
        return ImpactReport(
            changed_entities=sorted(changed),
            invalidated_shots=sorted(invalidated_shots),
            invalidated_artifacts=[],  # filled by caller that owns artifact registry
            reasons=reasons,
        )

    def shot_context(self, shot_id: str) -> dict[str, Any]:
        """Context every production worker must receive for a shot."""
        deps = self._shot_deps.get(shot_id, set())
        entities = {}
        for key in sorted(deps):
            st = self._entities.get(key)
            if st is not None:
                entities[key] = {
                    "revision": st.revision,
                    "attrs": st.attrs,
                    "fingerprint": st.fingerprint(),
                }
        return {
            "shot_id": shot_id,
            "model_chain_hash": self._chain_hash,
            "entities": entities,
            "event_count": len(self._events),
        }

    def snapshot(self) -> dict[str, Any]:
        return {
            "schema": "GENESIS-LFM-3.0",
            "chain_hash": self._chain_hash,
            "event_count": len(self._events),
            "entities": {
                k: {
                    "kind": v.ref.kind.value,
                    "entity_id": v.ref.entity_id,
                    "revision": v.revision,
                    "attrs": v.attrs,
                    "causal_parent": v.causal_parent,
                    "fingerprint": v.fingerprint(),
                }
                for k, v in sorted(self._entities.items())
            },
            "shot_deps": {k: sorted(v) for k, v in sorted(self._shot_deps.items())},
        }

    def get(self, kind: EntityKind, entity_id: str) -> Optional[EntityState]:
        return self._entities.get(EntityRef(kind, entity_id).key())


# ------------------------------------------------------------------ helpers

def make_create(
    event_id: str,
    sequence: int,
    kind: EntityKind,
    entity_id: str,
    attrs: dict[str, Any],
    parents: list[str] | None = None,
) -> FilmEvent:
    return FilmEvent(
        event_id=event_id,
        sequence=sequence,
        transition=TransitionType.CREATE,
        target=EntityRef(kind, entity_id),
        payload=attrs,
        parent_event_ids=parents or [],
    )


def make_update(
    event_id: str,
    sequence: int,
    kind: EntityKind,
    entity_id: str,
    attrs: dict[str, Any],
    expected_revision: int,
    parents: list[str] | None = None,
) -> FilmEvent:
    return FilmEvent(
        event_id=event_id,
        sequence=sequence,
        transition=TransitionType.UPDATE,
        target=EntityRef(kind, entity_id),
        payload=attrs,
        parent_event_ids=parents or [],
        expected_revision=expected_revision,
    )
