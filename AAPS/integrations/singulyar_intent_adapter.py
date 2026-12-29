"""AAPS bridge to SINGULYAR Contracts V1: fail-closed review handoff.

A local reviewer label and public binding digest are declarations, not
identity authentication. This adapter preserves the decision but never emits
GENESIS approval evidence. A separately trusted attestation verifier is
required before a review can authorize execution.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime
import hashlib
import json
from typing import Any

SCHEMA = "aaps.singulyar-review-intent"
SCHEMA_VERSION = "0.3.0"
ENVELOPE_STATES = {"не готово", "готово", "отказано"}
DECISIONS = {"APPROVED", "REJECTED"}


class SingulyarAdapterError(ValueError):
    """Invalid AAPS-to-SINGULYAR review contract."""


def _canonical_sha256(value: Any) -> str:
    payload = json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _binding_payload(request: dict[str, Any]) -> dict[str, str]:
    try:
        envelope = request["envelope"]
        inputs = envelope["вход"]
        values = {
            "intent_id": envelope["ид"],
            "intent": envelope["намерение"],
            "artifact_id": inputs["artifact_id"],
            "artifact_ref": inputs["artifact_ref"],
            "reviewer_id": inputs["reviewer_id"],
            "rationale": inputs["rationale"],
        }
    except (KeyError, TypeError) as exc:
        raise SingulyarAdapterError("review request is missing binding fields") from exc
    if any(not isinstance(value, str) or not value.strip() for value in values.values()):
        raise SingulyarAdapterError("review binding fields must be non-empty strings")
    review = request.get("review")
    if not isinstance(review, dict) or review.get("reviewer_id") != values["reviewer_id"]:
        raise SingulyarAdapterError("assigned reviewer does not match bound reviewer")
    return values


def _validate_binding(request: dict[str, Any]) -> str:
    if not isinstance(request, dict) or request.get("schema") != SCHEMA:
        raise SingulyarAdapterError("unsupported review request schema")
    expected = request.get("binding_sha256")
    actual = _canonical_sha256(_binding_payload(request))
    if not isinstance(expected, str) or expected != actual:
        raise SingulyarAdapterError("review request binding integrity failure")
    return actual


def approval_requirement_for(request: dict[str, Any]) -> str:
    """Return a correlation identifier, never an authorization credential.

    The value binds the review tuple but is publicly reproducible. GENESIS must
    not accept it as approval evidence without a trusted attestation verifier.
    """
    binding = _validate_binding(request)
    return "singulyar-review:" + binding


def build_review_intent(
    *,
    intent_id: str,
    artifact_id: str,
    artifact_ref: str,
    requested_action: str,
    reviewer_id: str,
    rationale: str,
) -> dict[str, Any]:
    """Create a pending, locally reviewable envelope; never transmit it."""
    fields = {
        "intent_id": intent_id,
        "artifact_id": artifact_id,
        "artifact_ref": artifact_ref,
        "requested_action": requested_action,
        "reviewer_id": reviewer_id,
        "rationale": rationale,
    }
    for name, value in fields.items():
        if not isinstance(value, str) or not value.strip():
            raise SingulyarAdapterError(f"{name} must be a non-empty string")

    binding = {
        "intent_id": intent_id,
        "intent": "human_review:" + requested_action,
        "artifact_id": artifact_id,
        "artifact_ref": artifact_ref,
        "reviewer_id": reviewer_id,
        "rationale": rationale,
    }
    return {
        "schema": SCHEMA,
        "schema_version": SCHEMA_VERSION,
        "source_contract": "SINGULYAR контракты/0.1",
        "source_repository": "rtynbirf/singulyar",
        "source_ref": "rumu",
        "source_path": "js/контракты.js",
        "binding_sha256": _canonical_sha256(binding),
        "envelope": {
            "ид": intent_id,
            "намерение": "human_review:" + requested_action,
            "вход": {
                "artifact_id": artifact_id,
                "artifact_ref": artifact_ref,
                "reviewer_id": reviewer_id,
                "rationale": rationale,
            },
            "состояние": "не готово",
            "выход": None,
            "причина": None,
            "произведено": None,
        },
        "review": {
            "status": "PENDING",
            "decision": None,
            "reviewer_id": reviewer_id,
            "decided_at": None,
            "evidence_refs": [],
            "approval_evidence": [],
        },
        "transport": {
            "status": "NOT_CONFIGURED",
            "channel": None,
            "consent": False,
            "sent": False,
        },
        "release_authority": False,
        "policy": {
            "reviewer_identity_authenticated": False,
            "approval_requires_trusted_attestation": True,
            "request_is_not_consent": True,
            "approval_is_not_execution": True,
            "approval_is_not_release": True,
            "unknown_states_fail_closed": True,
            "binding_is_not_authentication": True,
        },
    }


def record_review_decision(
    request: dict[str, Any],
    *,
    decision: str,
    reviewer_id: str,
    decided_at: str,
    evidence_refs: list[str] | None = None,
) -> dict[str, Any]:
    """Return a new request with one reviewer-bound decision; never mutate input."""
    binding = _validate_binding(request)
    review = request.get("review")
    if not isinstance(review, dict) or review.get("status") != "PENDING":
        raise SingulyarAdapterError("review request is already closed or malformed")
    if not isinstance(decision, str) or decision not in DECISIONS:
        raise SingulyarAdapterError("decision must be APPROVED or REJECTED")
    if not isinstance(reviewer_id, str) or not reviewer_id.strip():
        raise SingulyarAdapterError("reviewer_id is required")
    if reviewer_id != review.get("reviewer_id"):
        raise SingulyarAdapterError("decision reviewer does not match assigned reviewer")
    if not isinstance(decided_at, str) or not decided_at.strip():
        raise SingulyarAdapterError("decided_at is required")
    try:
        parsed_time = datetime.fromisoformat(decided_at.replace("Z", "+00:00"))
    except ValueError as exc:
        raise SingulyarAdapterError("decided_at must be an ISO-8601 timestamp") from exc
    if parsed_time.tzinfo is None or parsed_time.utcoffset() is None:
        raise SingulyarAdapterError("decided_at must include an explicit timezone")

    refs = [] if evidence_refs is None else evidence_refs
    if (not isinstance(refs, list)
            or not all(isinstance(item, str) and item.strip() for item in refs)):
        raise SingulyarAdapterError("evidence_refs must be a list of non-empty strings")
    if len(set(refs)) != len(refs):
        raise SingulyarAdapterError("evidence_refs must be unique")

    result = deepcopy(request)
    # Preserve the human-facing declaration without converting it into a
    # credential. A caller can reproduce the binding hash and choose reviewer_id.
    # Only a separately authenticated trust-root verifier may mint approval evidence.
    approval = []
    result["review"].update({
        "status": "UNAUTHENTICATED_DECLARATION" if decision == "APPROVED" else decision,
        "reviewer_identity_authenticated": False,
        "approval_requires_trusted_attestation": True,
        "decision": decision,
        "decided_at": decided_at,
        "evidence_refs": list(refs),
        "approval_evidence": approval,
    })
    result["envelope"]["состояние"] = "готово" if decision == "APPROVED" else "отказано"
    result["envelope"]["выход"] = {
        "review_decision": decision,
        "reviewer_id": reviewer_id,
        "reviewer_identity_authenticated": False,
        "approval_requires_trusted_attestation": True,
        "evidence_refs": list(refs),
        "approval_evidence": [],
    }
    result["envelope"]["произведено"] = decided_at
    if decision == "REJECTED":
        result["envelope"]["причина"] = "human reviewer rejected the request"

    # The binding is correlation only. This adapter cannot authenticate the
    # reviewer, authorize execution, grant consent, configure transport or release.
    result["transport"]["consent"] = False
    result["transport"]["sent"] = False
    result["release_authority"] = False
    return result
