"""AAPS bridge to SINGULYAR Contracts V1: human review intent only.

This adapter reuses the SINGULYAR envelope/evidence vocabulary. It does not
send messages, grant capabilities, execute production actions or approve
artifacts. Transport remains a separate, consent-gated adapter.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any

SCHEMA = "aaps.singulyar-review-intent"
SCHEMA_VERSION = "0.1.0"
ENVELOPE_STATES = {"не готово", "готово", "отказано"}
DECISIONS = {"APPROVED", "REJECTED"}


class SingulyarAdapterError(ValueError):
    """Invalid AAPS-to-SINGULYAR review contract."""


def build_review_intent(
    *,
    intent_id: str,
    artifact_id: str,
    artifact_ref: str,
    requested_action: str,
    reviewer_id: str,
    rationale: str,
) -> dict[str, Any]:
    """Create an immutable-by-convention pending review envelope.

    No channel is selected and no data is transmitted. A request is not
    consent, delivery, acknowledgement, approval or release.
    """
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

    return {
        "schema": SCHEMA,
        "schema_version": SCHEMA_VERSION,
        "source_contract": "SINGULYAR контракты/0.1",
        "source_repository": "rtynbirf/singulyar",
        "source_ref": "rumu",
        "source_path": "js/контракты.js",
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
        },
        "transport": {
            "status": "NOT_CONFIGURED",
            "channel": None,
            "consent": False,
            "sent": False,
        },
        "release_authority": False,
        "policy": {
            "request_is_not_consent": True,
            "approval_is_not_execution": True,
            "approval_is_not_release": True,
            "unknown_states_fail_closed": True,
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
    """Return a new request with an explicit human decision; never mutate input."""
    if not isinstance(request, dict) or request.get("schema") != SCHEMA:
        raise SingulyarAdapterError("unsupported review request schema")
    if request.get("review", {}).get("status") != "PENDING":
        raise SingulyarAdapterError("review request is already closed")
    if decision not in DECISIONS:
        raise SingulyarAdapterError("decision must be APPROVED or REJECTED")
    if not isinstance(reviewer_id, str) or not reviewer_id.strip():
        raise SingulyarAdapterError("reviewer_id is required")
    if reviewer_id != request["review"]["reviewer_id"]:
        raise SingulyarAdapterError("decision reviewer does not match assigned reviewer")
    if not isinstance(decided_at, str) or not decided_at.strip():
        raise SingulyarAdapterError("decided_at is required")
    refs = evidence_refs or []
    if not isinstance(refs, list) or not all(isinstance(x, str) and x.strip() for x in refs):
        raise SingulyarAdapterError("evidence_refs must be a list of non-empty strings")

    result = deepcopy(request)
    result["review"].update({
        "status": decision,
        "decision": decision,
        "decided_at": decided_at,
        "evidence_refs": list(refs),
    })
    result["envelope"]["состояние"] = "готово" if decision == "APPROVED" else "отказано"
    result["envelope"]["выход"] = {
        "review_decision": decision,
        "reviewer_id": reviewer_id,
        "evidence_refs": list(refs),
    }
    result["envelope"]["произведено"] = decided_at
    if decision == "REJECTED":
        result["envelope"]["причина"] = "human reviewer rejected the request"
    # An approval only records a decision. It does not enable transport,
    # execute a task, change source verdicts, or authorize release.
    result["transport"]["consent"] = False
    result["transport"]["sent"] = False
    result["release_authority"] = False
    return result
