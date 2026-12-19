"""Append-only causal event graph for the GENESIS emergence ontology.

The runtime records becoming as events, not as a static catalogue. It permits
parallel branches and multi-parent merges; process state may evolve non-linearly.
"""
from dataclasses import asdict, dataclass
import json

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
    """Append-only event graph with branch, merge and explicit transmission."""

    def __init__(self):
        self._events = {}

    def append(self, event):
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
        self._events[event.event_id] = event
        return event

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
