"""Read-only AAPS observation of GENESIS WTIE purpose/audience proposals.

Validation is not approval. This adapter preserves proposal state and validator
findings; it cannot authorize research, approve objectives, or mutate GENESIS.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
from typing import Any

REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
WTIE_ROOT = REPOSITORY_ROOT / "GENESIS" / "wtie"
if str(WTIE_ROOT) not in sys.path:
    sys.path.insert(0, str(WTIE_ROOT))

from purpose_engine import validate_purpose_charter
from audience_engine import validate_audience_profile

PURPOSE_PATH = Path("GENESIS/production/apo-chemu/PURPOSE_CHARTER_PROPOSAL.json")
AUDIENCE_PATH = Path("GENESIS/production/apo-chemu/AUDIENCE_PROFILE_PROPOSAL.json")


class WTIEProposalAdapterError(ValueError):
    """Raised when a WTIE proposal cannot be safely observed."""


def _observe_artifact(root: Path, relative_path: Path, validator, kind: str) -> dict[str, Any]:
    path = (root / relative_path).resolve()
    if not path.is_relative_to(root):
        raise WTIEProposalAdapterError(f"{kind}: proposal path escapes repository root")
    if not path.is_file():
        return {
            "status": "NOT_PROVIDED",
            "artifact_path": relative_path.as_posix(),
            "artifact_sha256": None,
            "decision_state": "NOT_PROVIDED",
            "research_authorization": "NOT_PROVIDED",
            "validation_status": "NOT_RUN",
            "errors": [],
            "warnings": [],
            "requires_human_approval": True,
            "primary_ids": [],
            "segment_roles": [],
        }

    raw = path.read_bytes()
    try:
        payload = json.loads(raw)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise WTIEProposalAdapterError(f"{kind}: invalid JSON proposal: {exc}") from exc
    if not isinstance(payload, dict):
        raise WTIEProposalAdapterError(f"{kind}: proposal root must be an object")

    try:
        result = validator(payload)
    except (TypeError, ValueError) as exc:
        raise WTIEProposalAdapterError(f"{kind}: validator rejected proposal: {exc}") from exc

    return {
        "status": "PRESENT",
        "artifact_path": relative_path.as_posix(),
        "artifact_sha256": hashlib.sha256(raw).hexdigest(),
        "decision_state": str(payload.get("decision_state", "UNSPECIFIED")),
        "research_authorization": str(payload.get("research_authorization", "NOT_APPLICABLE")),
        "validation_status": result["status"],
        "errors": list(result["errors"]),
        "warnings": list(result["warnings"]),
        "requires_human_approval": bool(result["requires_human_approval"]),
        "primary_ids": list(
            result.get("primary_objective_ids", result.get("primary_viewer_segment_ids", []))
        ),
        "segment_roles": [
            {
                "segment_id": segment.get("segment_id"),
                "role": segment.get("role"),
                "priority": segment.get("priority"),
            }
            for segment in result.get("segments", [])
        ],
    }


def build_wtie_proposal_observation(repository_root: Path, *, source_ref: str) -> dict[str, Any]:
    root = repository_root.resolve()
    if not isinstance(source_ref, str) or not source_ref.strip():
        raise WTIEProposalAdapterError("source_ref must be a non-empty string")

    purpose = _observe_artifact(root, PURPOSE_PATH, validate_purpose_charter, "PPIE")
    audience = _observe_artifact(root, AUDIENCE_PATH, validate_audience_profile, "ACIE")
    states = [purpose["validation_status"], audience["validation_status"]]

    if any(state == "NEEDS_HUMAN_REVIEW" for state in states):
        overall = "NEEDS_HUMAN_REVIEW"
    elif any(state == "NOT_RUN" for state in states):
        overall = "NOT_PROVIDED"
    elif any(state == "NEEDS_RESEARCH" for state in states):
        overall = "NEEDS_RESEARCH"
    else:
        overall = "READY_FOR_APPROVAL"

    return {
        "schema": "aaps.genesis-wtie-proposal-observation",
        "schema_version": "0.1.0",
        "mode": "read_only",
        "source_ref": source_ref,
        "overall_validation_status": overall,
        "purpose_charter": purpose,
        "audience_profile": audience,
        "policy": {
            "validation_is_not_approval": True,
            "human_signoff_not_inferred": True,
            "research_authorization_not_inferred": True,
            "aaps_has_no_decision_authority": True,
            "source_artifacts_not_mutated": True,
        },
    }
