#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS Living Film State v0.1.

A deterministic, stdlib-only projection of an append-only causal event stream.
This is a domain model, not a second database, journal, Run Manifest, or DAG
runtime. The caller owns persistence and supplies the canonical event stream.

Invariants:
- identity is immutable after entity creation;
- evolving state changes only through explicit, causally-linked transitions;
- every event is ordered and hash-chained;
- stale revisions, unknown parents, duplicate-conflicting IDs and tampering fail closed;
- replaying the same exact event ID is idempotent.
"""
from __future__ import annotations

import hashlib
import json
from copy import deepcopy
from dataclasses import dataclass, field
from typing import Any, Iterable

SCHEMA = "GENESIS-FILM-EVENT-1"
ZERO_HASH = "0" * 64
EVENT_TYPES = {"film.intent", "entity.created", "entity.transitioned"}


class FilmStateError(ValueError):
    """Invalid or inconsistent film-state history."""


def _canonical(value: Any) -> bytes:
    try:
        return json.dumps(
            value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise FilmStateError(f"event data is not canonical JSON: {exc}") from exc


def _sha256(value: Any) -> str:
    return hashlib.sha256(_canonical(value)).hexdigest()


def _required_text(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise FilmStateError(f"{label} must be a non-empty string")
    return value


@dataclass
class Entity:
    entity_id: str
    identity: dict[str, Any]
    state: dict[str, Any]
    revision: int
    created_by: str
    last_event_id: str

    def snapshot(self) -> dict[str, Any]:
        return {
            "entity_id": self.entity_id,
            "identity": deepcopy(self.identity),
            "state": deepcopy(self.state),
            "revision": self.revision,
            "created_by": self.created_by,
            "last_event_id": self.last_event_id,
        }


@dataclass
class LivingFilmState:
    """Replayable film-state projection over caller-owned event records."""

    events: list[dict[str, Any]] = field(default_factory=list)
    entities: dict[str, Entity] = field(default_factory=dict)
    event_hashes: dict[str, str] = field(default_factory=dict)
    head_hash: str = ZERO_HASH

    @classmethod
    def replay(cls, records: Iterable[dict[str, Any]]) -> "LivingFilmState":
        result = cls()
        for record in records:
            result.apply(record)
        return result

    def apply(self, record: dict[str, Any]) -> str:
        if not isinstance(record, dict):
            raise FilmStateError("event must be an object")
        event = deepcopy(record)
        supplied_hash = event.pop("event_sha256", None)
        if event.get("schema") != SCHEMA:
            raise FilmStateError(f"schema must be {SCHEMA}")
        event_id = _required_text(event.get("event_id"), "event_id")
        event_type = event.get("event_type")
        if not isinstance(event_type, str) or event_type not in EVENT_TYPES:
            raise FilmStateError(f"unsupported event_type: {event_type!r}")

        digest = _sha256(event)
        if supplied_hash is not None and (
            not isinstance(supplied_hash, str) or supplied_hash != digest
        ):
            raise FilmStateError("event_sha256 does not match canonical event bytes")
        if event_id in self.event_hashes:
            if self.event_hashes[event_id] == digest:
                return digest
            raise FilmStateError(f"event_id collision with different content: {event_id}")

        expected_seq = len(self.events) + 1
        sequence = event.get("sequence")
        if not isinstance(sequence, int) or isinstance(sequence, bool) or sequence != expected_seq:
            raise FilmStateError(f"sequence must be integer {expected_seq}")
        if event.get("previous_event_sha256") != self.head_hash:
            raise FilmStateError("event hash-chain predecessor mismatch")

        parents = event.get("causal_parent_ids")
        if not isinstance(parents, list) or any(not isinstance(parent, str) for parent in parents):
            raise FilmStateError("causal_parent_ids must be a list of strings")
        if len(parents) != len(set(parents)):
            raise FilmStateError("causal_parent_ids must be a unique list")
        if any(parent not in self.event_hashes for parent in parents):
            raise FilmStateError("every causal parent must already exist in this history")
        if not isinstance(event.get("payload"), dict):
            raise FilmStateError("payload must be an object")
        if event_type == "film.intent":
            if event.get("entity_id") is not None or parents:
                raise FilmStateError("film.intent must be a root event without entity_id")
            _required_text(event.get("payload", {}).get("intent"), "payload.intent")
        elif event_type == "entity.created":
            entity_id = _required_text(event.get("entity_id"), "entity_id")
            payload = event.get("payload")
            if not isinstance(payload, dict):
                raise FilmStateError("payload must be an object")
            identity, state = payload.get("identity"), payload.get("state")
            if not isinstance(identity, dict) or not identity:
                raise FilmStateError("entity identity must be a non-empty object")
            if not isinstance(state, dict):
                raise FilmStateError("entity state must be an object")
            if entity_id in self.entities:
                raise FilmStateError(f"entity already exists: {entity_id}")
            if not parents:
                raise FilmStateError("entity creation must cite a causal parent")
        else:
            entity_id = _required_text(event.get("entity_id"), "entity_id")
            payload = event.get("payload")
            if not isinstance(payload, dict):
                raise FilmStateError("payload must be an object")
            entity = self.entities.get(entity_id)
            if entity is None:
                raise FilmStateError(f"unknown entity: {entity_id}")
            if payload.get("expected_revision") != entity.revision:
                raise FilmStateError(
                    f"stale entity revision: expected {entity.revision}, "
                    f"received {payload.get('expected_revision')!r}"
                )
            if entity.last_event_id not in parents:
                raise FilmStateError("transition must causally descend from the entity's latest event")
            patch = payload.get("state_patch")
            domains = payload.get("changed_domains")
            if not isinstance(patch, dict) or not patch:
                raise FilmStateError("state_patch must be a non-empty object")
            if not isinstance(domains, list) or not domains or any(
                not isinstance(item, str) or not item.strip() for item in domains
            ):
                raise FilmStateError("changed_domains must be a non-empty list of strings")
            if "identity" in patch:
                raise FilmStateError("identity is immutable; use a new entity or explicit identity lineage")

        # Mutate only after all validation succeeds.
        if event_type == "entity.created":
            self.entities[entity_id] = Entity(
                entity_id=entity_id,
                identity=deepcopy(identity),
                state=deepcopy(state),
                revision=0,
                created_by=event_id,
                last_event_id=event_id,
            )
        elif event_type == "entity.transitioned":
            entity = self.entities[entity_id]
            entity.state.update(deepcopy(patch))
            entity.revision += 1
            entity.last_event_id = event_id

        self.events.append({**event, "event_sha256": digest})
        self.event_hashes[event_id] = digest
        self.head_hash = digest
        return digest

    def snapshot(self) -> dict[str, Any]:
        return {
            "schema": "GENESIS-LIVING-FILM-STATE-1",
            "event_count": len(self.events),
            "event_head_sha256": self.head_hash,
            "entities": {
                key: self.entities[key].snapshot() for key in sorted(self.entities)
            },
        }

    def export_events(self) -> list[dict[str, Any]]:
        return deepcopy(self.events)


def make_event(
    *, event_id: str, sequence: int, event_type: str,
    entity_id: str | None, payload: dict[str, Any],
    causal_parent_ids: list[str], previous_event_sha256: str,
) -> dict[str, Any]:
    """Build a canonical event record; the state reducer still validates it."""
    event = {
        "schema": SCHEMA,
        "event_id": _required_text(event_id, "event_id"),
        "sequence": sequence,
        "event_type": event_type,
        "entity_id": entity_id,
        "causal_parent_ids": list(causal_parent_ids),
        "previous_event_sha256": previous_event_sha256,
        "payload": deepcopy(payload),
    }
    event["event_sha256"] = _sha256(event)
    return event
