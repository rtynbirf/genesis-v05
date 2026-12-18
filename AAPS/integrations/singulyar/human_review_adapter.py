"""Build a consent-free SINGULYAR draft object from an AAPS review event.

This is a local, deterministic mapping only. It never probes a provider, persists
consent, sends data, changes GENESIS, or interprets delivery as approval.
"""
from __future__ import annotations

from datetime import datetime, timezone
import re
from typing import Any

ADAPTER_VERSION = "0.1.0"
SINGULYAR_SCHEMA = "singulyar.object.v0.1"
ALLOWED_REVIEW_STATES = {"PASS", "FAIL", "BLOCKED", "NOT_STARTED"}


class MappingError(ValueError):
    """Raised when an AAPS review event is incomplete or unsafe to map."""


def _required_text(data: dict[str, Any], key: str, *, max_length: int = 256) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip() or len(value) > max_length:
        raise MappingError(f"{key} must be a non-empty string of at most {max_length} characters")
    return value.strip()


def _utc_datetime(value: Any) -> str:
    if not isinstance(value, str):
        raise MappingError("created_at must be an ISO-8601 datetime string")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise MappingError("created_at must be an ISO-8601 datetime string") from exc
    if parsed.tzinfo is None:
        raise MappingError("created_at must include a timezone")
    return parsed.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def map_review_event(event: dict[str, Any]) -> dict[str, Any]:
    """Map a validated AAPS review event to an unsent SINGULYAR draft object."""
    if not isinstance(event, dict):
        raise MappingError("review event must be an object")
    if event.get("schema") != "aaps.review-event.v0.1":
        raise MappingError("unsupported AAPS review event schema")

    event_id = _required_text(event, "event_id", max_length=128)
    if len(event_id) < 8 or not re.fullmatch(r"[A-Za-z0-9._:-]+", event_id):
        raise MappingError("event_id must be 8-128 safe identifier characters")
    sender = _required_text(event, "sender")
    recipient = _required_text(event, "recipient")
    title = _required_text(event, "title", max_length=200)
    summary = _required_text(event, "summary", max_length=4000)
    source_ref = _required_text(event, "source_ref", max_length=1024)
    created_at = _utc_datetime(event.get("created_at"))

    review_state = event.get("review_state")
    if review_state not in ALLOWED_REVIEW_STATES:
        raise MappingError("review_state must be PASS, FAIL, BLOCKED or NOT_STARTED")

    evidence = event.get("evidence_refs", [])
    if not isinstance(evidence, list) or any(
        not isinstance(item, str) or not item.strip() or len(item) > 1024
        for item in evidence
    ):
        raise MappingError("evidence_refs must be an array of non-empty source references")
    if len(evidence) > 100:
        raise MappingError("evidence_refs cannot contain more than 100 references")

    payload = {
        "text": f"{title}\n\n{summary}",
        "aaps_review": {
            "schema": "aaps.review-event.v0.1",
            "event_id": event_id,
            "review_state": review_state,
            "source_ref": source_ref,
            "evidence_refs": list(evidence),
            "approval_semantics": "observation_only_human_decision_not_implied",
        },
    }
    # Consent is intentionally absent. A caller cannot turn this mapper into consent.
    return {
        "schema": SINGULYAR_SCHEMA,
        "id": f"aaps-review:{event_id}",
        "kind": "text",
        "createdAt": created_at,
        "sender": sender,
        "recipient": recipient,
        "payload": payload,
        "delivery": {
            "state": "draft",
            "adapterVersion": ADAPTER_VERSION,
        },
    }
