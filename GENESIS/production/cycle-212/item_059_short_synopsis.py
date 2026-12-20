"""GEN-PROD-059: validate a concise, causally coherent story synopsis."""
from __future__ import annotations
import hashlib
import json
from typing import Any

ITEM_ID = "GEN-PROD-059"
REQUIRED = (
    "project_id", "work_title", "genre", "intended_audience",
    "concept_id", "logline_id", "conflict_id", "differentiator_id",
    "facilitator_id", "prepared_on", "protagonist", "initial_situation",
    "inciting_incident", "protagonist_goal", "central_conflict",
    "major_turning_points", "climax", "resolution", "synopsis",
)
CHECKS = (
    "logline_alignment", "causal_progression", "protagonist_agency",
    "conflict_escalation", "character_arc", "climax_resolves_central_conflict",
    "resolution_follows_climax", "genre_and_audience_fit", "clarity_and_concision",
)

def _text(v: Any) -> bool:
    return isinstance(v, str) and bool(v.strip())

def compile_synopsis(data: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(data, dict):
        data = {}
        errors.append("input must be an object")
    for field in REQUIRED:
        if field in {"major_turning_points"}:
            continue
        if not _text(data.get(field)):
            errors.append(f"{field} is required")
    members = data.get("team_member_ids")
    if not isinstance(members, list) or not members or any(not _text(x) for x in members):
        errors.append("team_member_ids must be a non-empty list of member IDs")
        members = []
    if data.get("facilitator_id") not in members:
        errors.append("facilitator_id must belong to team_member_ids")
    turns = data.get("major_turning_points")
    if not isinstance(turns, list) or len(turns) < 2 or any(not _text(x) for x in turns):
        errors.append("major_turning_points must contain at least two non-empty turning points")
        turns = []
    word_limit = data.get("word_limit", 500)
    if not isinstance(word_limit, int) or isinstance(word_limit, bool) or not 100 <= word_limit <= 1500:
        errors.append("word_limit must be an integer between 100 and 1500")
        word_limit = 500
    synopsis = data.get("synopsis")
    word_count = len(synopsis.split()) if _text(synopsis) else 0
    if _text(synopsis) and word_count > word_limit:
        warnings.append(f"synopsis has {word_count} words; configured limit is {word_limit}")
    sources = data.get("source_artifact_ids")
    if not isinstance(sources, list) or any(not _text(x) for x in sources):
        errors.append("source_artifact_ids must be a list of non-empty artifact IDs")
        sources = []
    if not sources:
        warnings.append("no upstream artifact references supplied; traceability is incomplete")
    checks = data.get("validation_checks")
    if not isinstance(checks, dict):
        checks = {}
        errors.append("validation_checks must be an object")
    for key in CHECKS:
        if checks.get(key) not in {"pass", "revise", "not_assessed"}:
            errors.append(f"validation_checks.{key} must be pass, revise, or not_assessed")
    if any(checks.get(k) != "pass" for k in CHECKS):
        warnings.append("synopsis requires revision or human assessment")
    decision = data.get("decision", {})
    if not isinstance(decision, dict):
        decision = {}
        errors.append("decision must be an object")
    ready = not errors and word_count <= word_limit and all(checks.get(k) == "pass" for k in CHECKS)
    approved = (decision.get("approved") is True
                and decision.get("approved_by") in members
                and _text(decision.get("decision_ref")))
    status = ("NEEDS_INPUT" if errors else "APPROVED" if ready and approved
              else "READY_FOR_REVIEW" if ready else "IN_DEVELOPMENT")
    result = {
        "item_id": ITEM_ID, "project_id": data.get("project_id"),
        "work_title": data.get("work_title"), "genre": data.get("genre"),
        "intended_audience": data.get("intended_audience"),
        "concept_id": data.get("concept_id"), "logline_id": data.get("logline_id"),
        "conflict_id": data.get("conflict_id"), "differentiator_id": data.get("differentiator_id"),
        "protagonist": data.get("protagonist"), "initial_situation": data.get("initial_situation"),
        "inciting_incident": data.get("inciting_incident"), "protagonist_goal": data.get("protagonist_goal"),
        "central_conflict": data.get("central_conflict"), "major_turning_points": turns,
        "climax": data.get("climax"), "resolution": data.get("resolution"),
        "synopsis": synopsis, "word_limit": word_limit, "word_count": word_count,
        "source_artifact_ids": sources, "validation_checks": checks, "decision": decision,
        "status": status, "errors": errors, "warnings": warnings,
    }
    result["synopsis_sha256"] = hashlib.sha256(
        json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return result

def compile_dossier(data: dict[str, Any]) -> dict[str, Any]:
    return compile_synopsis(data)
