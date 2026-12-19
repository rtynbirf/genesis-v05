"""Append-only causal event graph for the GENESIS emergence ontology.

This reference runtime supports parallel branches, multi-parent merges and
explicit cross-process transmission. JSONL persistence uses a single-writer
contract; it is not a distributed multi-writer database.
"""
from dataclasses import asdict, dataclass
import json
import os
import hashlib
from pathlib import Path

OPERATORS = {
    "EMERGE", "DIFFERENTIATE", "INTERACT", "CHANGE", "RECUR",
    "DISCOVER_PATTERN", "ORGANIZE", "VERIFY", "GENERALIZE",
    "TRANSMIT", "RECONFIGURE", "GENERATE",
}
VERIFICATION_STATES = {"PASS", "FAIL", "UNKNOWN", "BLOCKED"}


@dataclass(frozen=True)
class GenesisEvent:
    event_id: str
    process_id: str
    operator: str
    occurred_at: str
    subject: str
    cause_or_trigger: str
    context: str
    inputs: tuple = ()
    outputs: tuple = ()
    evidence: tuple = ()
    uncertainty: str = "unspecified"
    actor_or_capability: str = "unspecified"
    verification_state: str = "UNKNOWN"
    causal_parents: tuple = ()


class EmergenceEventGraph:
    """Append-only event graph; parallel leaves and causal joins are preserved."""

    def __init__(self):
        self._events = {}

    def _validate(self, event):
        if not isinstance(event, GenesisEvent):
            raise TypeError("event must be GenesisEvent")
        required = (event.event_id, event.process_id, event.occurred_at,
                    event.subject, event.cause_or_trigger, event.context)
        if not all(required):
            raise ValueError("event identity, time, subject, cause and context are required")
        if event.event_id in self._events:
            raise ValueError(f"duplicate event_id: {event.event_id}")
        if event.operator not in OPERATORS:
            raise ValueError(f"unknown operator: {event.operator}")
        if event.verification_state not in VERIFICATION_STATES:
            raise ValueError(f"unknown verification_state: {event.verification_state}")
        if len(event.causal_parents) != len(set(event.causal_parents)):
            raise ValueError("duplicate causal parent")
        missing = [parent for parent in event.causal_parents if parent not in self._events]
        if missing:
            raise ValueError(f"causal parents must already exist: {missing}")
        foreign = [parent for parent in event.causal_parents
                   if self._events[parent].process_id != event.process_id]
        if foreign and event.operator != "TRANSMIT":
            raise ValueError("cross-process causality requires TRANSMIT")

    def append(self, event):
        self._validate(event)
        self._events[event.event_id] = event
        return event

    def append_to_ledger(self, event, path):
        """Durably append one event, then update memory. Requires one writer."""
        path = Path(path)
        disk_graph = self.from_jsonl(path) if path.exists() else EmergenceEventGraph()
        if self._events and self._events != disk_graph._events:
            raise ValueError("in-memory graph differs from ledger; reload before append")
        disk_graph._validate(event)
        path.parent.mkdir(parents=True, exist_ok=True)
        record = json.dumps(asdict(event), ensure_ascii=False, sort_keys=True) + "\n"
        with path.open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(record)
            stream.flush()
            os.fsync(stream.fileno())
        disk_graph._events[event.event_id] = event
        self._events = disk_graph._events.copy()
        return event

    @classmethod
    def from_jsonl(cls, path):
        graph = cls()
        path = Path(path)
        if not path.exists():
            return graph
        with path.open("r", encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, 1):
                if not line.strip():
                    continue
                try:
                    record = json.loads(line)
                    for key in ("inputs", "outputs", "evidence", "causal_parents"):
                        record[key] = tuple(record.get(key, ()))
                    graph.append(GenesisEvent(**record))
                except Exception as exc:
                    raise ValueError(f"invalid event ledger line {line_number}: {exc}") from exc
        return graph

    def get(self, event_id):
        return self._events[event_id]

    def events(self, process_id=None):
        return tuple(e for e in self._events.values()
                     if process_id is None or e.process_id == process_id)

    def frontier(self, process_id):
        """Return leaf events; multiple leaves represent unresolved parallel branches."""
        referenced = {
            parent for e in self._events.values()
            if e.process_id == process_id for parent in e.causal_parents
        }
        return tuple(e for e in self._events.values()
                     if e.process_id == process_id and e.event_id not in referenced)

    def to_jsonl(self, process_id=None):
        return "".join(
            json.dumps(asdict(e), ensure_ascii=False, sort_keys=True) + "\n"
            for e in self.events(process_id)
        )

    def digest(self):
        """Return the SHA-256 commitment to the canonical in-memory JSONL history."""
        payload = self.to_jsonl().encode("utf-8")
        return hashlib.sha256(payload).hexdigest()

    def snapshot_manifest(self):
        """Describe the current snapshot without claiming external attestation."""
        return {
            "schema": "genesis.event-graph.snapshot.v1",
            "event_count": len(self._events),
            "sha256": self.digest(),
            "verification_state": "COMPUTED_NOT_EXTERNALLY_ATTESTED",
        }

    @classmethod
    def verify_jsonl(cls, path, expected_digest):
        """Validate JSONL structure and compare its exact bytes to a supplied commitment."""
        path = Path(path)
        raw = path.read_bytes()
        graph = cls.from_jsonl(path)
        actual_digest = hashlib.sha256(raw).hexdigest()
        return {
            "valid": actual_digest == expected_digest,
            "event_count": len(graph._events),
            "sha256": actual_digest,
            "verification_state": "COMPUTED_NOT_EXTERNALLY_ATTESTED",
        }
