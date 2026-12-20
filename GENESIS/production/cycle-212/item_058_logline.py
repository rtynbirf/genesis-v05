"""GEN-PROD-058: compile and validate a concise, traceable story logline."""
from __future__ import annotations
import hashlib
import json
from typing import Any

ITEM_ID = "GEN-PROD-058"
REQUIRED = (
    "project_id", "work_title", "genre", "intended_audience",
    "concept_id", "central_idea_id", "theme_id", "conflict_id",
    "differentiator_id", "facilitator_id", "prepared_on",
    "protagonist", "protagonist_goal", "inciting_situation",
    "opposing_force", "stakes", "distinctive_hook", "logline",
)
CRITERIA = (
    "protagonist_agency", "goal_clarity", "conflict_clarity",
    "stakes_clarity", "distinctiveness", "genre_and_audience_fit",
    "brevity_and_cohesion",
)

def _text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())

def compile_logline(data: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(data, dict):
        data = {}
        errors.append("input must be an object")
    for field in REQUIRED:
        if not _text(data.get(field)):
            errors.append(f"{field} is required")
    members = data.get("team_member_ids")
    if not isinstance(members, list) or not members or any(not _text(x) for x in members):
        errors.append("team_member_ids must be a non-empty list of member IDs")
        members = []
    if data.get("facilitator_id") not in members:
        errors.append("facilitator_id must belong to team_member_ids")
    word_limit = data.get("word_limit", 40)
    if not isinstance(word_limit, int) or isinstance(word_limit, bool) or not 10 <= word_limit <= 100:
        errors.append("word_limit must be an integer between 10 and 100")
        word_limit = 40
    logline = data.get("logline")
    word_count = len(logline.split()) if _text(logline) else 0
    if _text(logline) and word_count > word_limit:
        warnings.append(f"logline has {word_count} words; configured limit is {word_limit}")
    if _text(logline) and word_count < 10:
        warnings.append("logline may be too short to communicate the complete dramatic premise")
    links = data.get("source_artifact_ids")
    if not isinstance(links, list) or any(not _text(x) for x in links):
        errors.append("source_artifact_ids must be a list of non-empty artifact IDs")
        links = []
    if not links:
        warnings.append("no upstream artifact references supplied; traceability is incomplete")
    variants = data.get("alternate_loglines", [])
    if not isinstance(variants, list) or any(not _text(x) for x in variants):
        errors.append("alternate_loglines must be a list of non-empty strings")
        variants = []
    checks = data.get("validation_checks")
    if not isinstance(checks, dict):
        checks = {}
        errors.append("validation_checks must be an object")
    for field in CRITERIA:
        if checks.get(field) not in {"pass", "revise", "not_assessed"}:
            errors.append(f"validation_checks.{field} must be pass, revise, or not_assessed")
    if any(checks.get(k) != "pass" for k in CRITERIA):
        warnings.append("logline requires revision or human assessment")
    decision = data.get("decision", {})
    if not isinstance(decision, dict):
        decision = {}
        errors.append("decision must be an object")
    ready = not errors and all(checks.get(k) == "pass" for k in CRITERIA) and word_count <= word_limit
    approved = (
        decision.get("approved") is True
        and decision.get("approved_by") in members
        and _text(decision.get("decision_ref"))
    )
    status = (
        "NEEDS_INPUT" if errors else
        "APPROVED" if ready and approved else
        "READY_FOR_REVIEW" if ready else "IN_DEVELOPMENT"
    )
    result = {
        "item_id": ITEM_ID, "project_id": data.get("project_id"),
        "work_title": data.get("work_title"), "genre": data.get("genre"),
        "intended_audience": data.get("intended_audience"),
        "concept_id": data.get("concept_id"), "central_idea_id": data.get("central_idea_id"),
        "theme_id": data.get("theme_id"), "conflict_id": data.get("conflict_id"),
        "differentiator_id": data.get("differentiator_id"),
        "protagonist": data.get("protagonist"), "protagonist_goal": data.get("protagonist_goal"),
        "inciting_situation": data.get("inciting_situation"),
        "opposing_force": data.get("opposing_force"), "stakes": data.get("stakes"),
        "distinctive_hook": data.get("distinctive_hook"), "logline": logline,
        "word_limit": word_limit, "word_count": word_count,
        "alternate_loglines": variants, "source_artifact_ids": links,
        "validation_checks": checks, "decision": decision,
        "status": status, "errors": errors, "warnings": warnings,
    }
    result["logline_sha256"] = hashlib.sha256(
        json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return result

def compile_dossier(data: dict[str, Any]) -> dict[str, Any]:
    return compile_logline(data)
