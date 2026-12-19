"""Minimal append-only event-graph runtime for GENESIS emergence processes.

This is an executable prototype, not a persistent or production-enabled service.
"""
from dataclasses import asdict, dataclass
import json

VALID_VERBS = {
    "emerge", "differentiate", "interact", "transform", "repeat",
    "detect_pattern", "order", "verify", "generalize", "transmit",
    "restructure", "generate_new",
}
VALID_OUTCOMES = {"PASS", "FAIL", "UNKNOWN", "BLOCKED"}


@dataclass(frozen=True)
class ProcessEvent:
    event_id: str
    process_id: str
    verb: str
    occurred_at: str
    parents: tuple = ()
    inputs: tuple = ()
    outputs: tuple = ()
    evidence: tuple = ()
    outcome: str = "UNKNOWN"
    actor: str = "unspecified"


class EmergenceEngine:
    """Append-only causal event graph; branches and multi-parent merges are allowed."""

    def __init__(self):
        self._events = {}

    def append(self, event):
        if not isinstance(event, ProcessEvent):
            raise TypeError("event must be ProcessEvent")
        if not event.event_id or not event.process_id or not event.occurred_at:
            raise ValueError("event_id, process_id and occurred_at are required")
        if event.event_id in self._events:
            raise ValueError(f"duplicate event_id: {event.event_id}")
        if event.verb not in VALID_VERBS:
            raise ValueError(f"unknown verb: {event.verb}")
        if event.outcome not in VALID_OUTCOMES:
            raise ValueError(f"unknown outcome: {event.outcome}")
        if len(event.parents) != len(set(event.parents)):
            raise ValueError("duplicate causal parent")
        missing = [parent for parent in event.parents if parent not in self._events]
        if missing:
            raise ValueError(f"causal parents must already exist: {missing}")
        foreign = [parent for parent in event.parents
                   if self._events[parent].process_id != event.process_id]
        if foreign:
            raise ValueError(f"cross-process parent requires an explicit transmit event: {foreign}")
        self._events[event.event_id] = event
        return event

    def get(self, event_id):
        return self._events[event_id]

    def events(self, process_id=None):
        return tuple(
            event for event in self._events.values()
            if process_id is None or event.process_id == process_id
        )

    def frontier(self, process_id):
        """Return current leaf events; multiple leaves represent parallel branches."""
        referenced = {
            parent
            for event in self._events.values()
            if event.process_id == process_id
            for parent in event.parents
        }
        return tuple(
            event for event in self._events.values()
            if event.process_id == process_id and event.event_id not in referenced
        )

    def to_jsonl(self, process_id=None):
        return "".join(
            json.dumps(asdict(event), ensure_ascii=False, sort_keys=True) + "\n"
            for event in self.events(process_id)
        )
