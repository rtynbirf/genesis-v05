"""GEN-PROD-071: validate the dramatic function of the four story phases.

This is a deterministic structural diagnostic, not an authoring or approval agent.
It checks supplied human-authored evidence and transitions; it never invents plot.
"""
from __future__ import annotations
import hashlib
import json
from typing import Any

SOURCE_ID = 71
SOURCE_TITLE = "Определение начала, развития, кульминации и завершения."
ALGORITHM_VERSION = "1.0.0"
PHASES = ("beginning", "development", "climax", "resolution")
REQUIRED_TOP = ("project_id", "story_structure_ref", "version", "phases", "human_review")
MAX_PHASES = 4
MAX_EVIDENCE_PER_PHASE = 50
MAX_RETRIES = 2


def canonical_sha256(value: Any) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True,
                     separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _nonempty(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def evaluate_four_phase_arc(data: dict[str, Any]) -> dict[str, Any]:
    """Evaluate four human-authored phase cards and their state transitions.

    Each phase card supplies: summary, dramatic_function, entry_state,
    exit_state, turning_point, stakes, evidence_refs. Climax additionally
    supplies irreversible_choice and consequence. Resolution supplies
    outcome, open_threads, and closure_evidence_refs.

    A transition is supported when the next phase's entry_state exactly
    matches the prior phase's exit_state OR an explicit transition_ref is
    supplied. This deliberately avoids fuzzy semantic claims.
    """
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(data, dict):
        data = {}
        errors.append("input must be an object")
    for key in REQUIRED_TOP:
        if key not in data:
            errors.append(f"{key} is required")
    for key in ("project_id", "story_structure_ref", "version"):
        if not _nonempty(data.get(key)):
            errors.append(f"{key} must be a non-empty string")

    phases = data.get("phases")
    if not isinstance(phases, dict):
        errors.append("phases must be an object")
        phases = {}
    if set(phases) != set(PHASES):
        errors.append("phases must contain exactly beginning, development, climax, resolution")

    normalized: dict[str, Any] = {}
    for name in PHASES:
        card = phases.get(name)
        if not isinstance(card, dict):
            errors.append(f"phases.{name} must be an object")
            continue
        required = ["summary", "dramatic_function", "entry_state", "exit_state",
                    "turning_point", "stakes", "evidence_refs"]
        if name == "climax":
            required += ["irreversible_choice", "consequence"]
        if name == "resolution":
            required += ["outcome", "open_threads", "closure_evidence_refs"]
        for field in required:
            if field not in card:
                errors.append(f"phases.{name}.{field} is required")
        for field in ("summary", "dramatic_function", "entry_state", "exit_state",
                      "turning_point", "stakes"):
            if not _nonempty(card.get(field)):
                errors.append(f"phases.{name}.{field} must be non-empty text")
        refs = card.get("evidence_refs")
        if (not isinstance(refs, list) or not refs or len(refs) > MAX_EVIDENCE_PER_PHASE
                or any(not _nonempty(x) for x in refs)):
            errors.append(f"phases.{name}.evidence_refs must contain 1..{MAX_EVIDENCE_PER_PHASE} non-empty refs")
        if name == "climax":
            for field in ("irreversible_choice", "consequence"):
                if not _nonempty(card.get(field)):
                    errors.append(f"phases.climax.{field} must be non-empty text")
        if name == "resolution":
            if not _nonempty(card.get("outcome")):
                errors.append("phases.resolution.outcome must be non-empty text")
            threads = card.get("open_threads")
            if not isinstance(threads, list) or any(not _nonempty(x) for x in threads):
                errors.append("phases.resolution.open_threads must be a list of non-empty strings")
            closure = card.get("closure_evidence_refs")
            if not isinstance(closure, list) or not closure or any(not _nonempty(x) for x in closure):
                errors.append("phases.resolution.closure_evidence_refs must be a non-empty list")
        normalized[name] = card

    transitions = []
    for left, right in zip(PHASES, PHASES[1:]):
        a, b = normalized.get(left), normalized.get(right)
        if not isinstance(a, dict) or not isinstance(b, dict):
            continue
        exit_state, entry_state = a.get("exit_state"), b.get("entry_state")
        explicit_ref = b.get("transition_ref")
        supported = _nonempty(exit_state) and exit_state == entry_state
        if not supported and not _nonempty(explicit_ref):
            errors.append(f"transition {left}->{right} lacks matching state or transition_ref")
        transitions.append({"from": left, "to": right, "state_match": supported,
                            "transition_ref": explicit_ref if _nonempty(explicit_ref) else None})

    beginning = normalized.get("beginning", {})
    development = normalized.get("development", {})
    climax = normalized.get("climax", {})
    resolution = normalized.get("resolution", {})
    if isinstance(beginning, dict) and isinstance(development, dict):
        if beginning.get("turning_point") == development.get("turning_point"):
            warnings.append("beginning and development reuse the same turning_point; verify escalation")
    if isinstance(development, dict) and isinstance(climax, dict):
        if development.get("stakes") == climax.get("stakes"):
            warnings.append("climax stakes are unchanged from development; verify escalation")
    if isinstance(climax, dict) and isinstance(resolution, dict):
        if climax.get("consequence") and resolution.get("outcome") == climax.get("consequence"):
            warnings.append("resolution outcome repeats the climax consequence verbatim; verify aftermath")
    review = data.get("human_review")
    if not isinstance(review, dict):
        errors.append("human_review must be an object")
        review = {}
    status_value = review.get("status")
    if status_value not in {"not_reviewed", "revise", "approved"}:
        errors.append("human_review.status must be not_reviewed, revise or approved")
    if status_value == "approved":
        for key in ("reviewer_id", "decision_ref", "reviewed_at"):
            if not _nonempty(review.get(key)):
                errors.append(f"human_review.{key} required for approval")
    if status_value == "revise":
        warnings.append("human review requests revision")

    result = {
        "source_id": SOURCE_ID,
        "source_title": SOURCE_TITLE,
        "algorithm_version": ALGORITHM_VERSION,
        "status": "BLOCKED_WITH_EVIDENCE" if errors else (
            "HUMAN_APPROVAL_REQUIRED" if status_value != "approved" else "IMPLEMENTED"),
        "project_id": data.get("project_id"),
        "story_structure_ref": data.get("story_structure_ref"),
        "version": data.get("version"),
        "phase_order": list(PHASES),
        "transitions": transitions,
        "phase_cards": normalized,
        "errors": errors,
        "warnings": warnings,
        "human_review": review,
    }
    result["output_sha256"] = canonical_sha256(result)
    return result


def validate_four_phase_arc(data: dict[str, Any]) -> dict[str, Any]:
    """Pure adapter. No external writes; callers may safely retry up to 2 times."""
    return evaluate_four_phase_arc(data)
