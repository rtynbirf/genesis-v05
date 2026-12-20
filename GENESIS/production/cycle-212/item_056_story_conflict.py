"""GEN-PROD-056: capture and validate the central problem / dramatic conflict."""
from __future__ import annotations
import hashlib
import json
from typing import Any

ITEM_ID = "GEN-PROD-056"
REQUIRED = (
    "project_id", "work_title", "concept_id", "central_idea_id", "theme_id",
    "main_thought_id", "research_package_id", "creative_brief_id",
    "facilitator_id", "prepared_on", "problem_statement", "conflict_statement",
    "protagonist_or_subject", "protagonist_goal", "opposing_force",
    "stakes", "irreconcilable_pressure", "dramatic_question",
)
CRITERIA = (
    "clarity", "goal_obstacle_alignment", "stakes_significance",
    "causal_coherence", "theme_integration", "dramatic_potential",
)
CONFLICT_TYPES = {
    "person_vs_person", "person_vs_self", "person_vs_society",
    "person_vs_nature", "person_vs_technology", "person_vs_fate",
    "group_vs_group", "systemic", "mixed",
}

def _text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())

def compile_conflict(data: dict[str, Any]) -> dict[str, Any]:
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
    conflict_type = data.get("conflict_type")
    if conflict_type not in CONFLICT_TYPES:
        errors.append("conflict_type is invalid")
    progression = data.get("escalation_and_turning_points")
    if not isinstance(progression, list) or not progression or any(not _text(x) for x in progression):
        errors.append("escalation_and_turning_points must be a non-empty list of strings")
        progression = []
    choices = data.get("difficult_choices", [])
    if not isinstance(choices, list) or any(not isinstance(x, dict) or not _text(x.get("choice")) or not _text(x.get("cost")) for x in choices):
        errors.append("difficult_choices entries require choice and cost")
        choices = []
    if not choices:
        warnings.append("no difficult choices recorded; identify consequential decisions for the protagonist")
    outcomes = data.get("possible_outcomes")
    if not isinstance(outcomes, list) or not outcomes or any(not _text(x) for x in outcomes):
        errors.append("possible_outcomes must be a non-empty list of strings")
        outcomes = []
    links = data.get("research_links", [])
    if not isinstance(links, list) or any(not _text(x) for x in links):
        errors.append("research_links must be a list of non-empty reference IDs")
        links = []
    if not links:
        warnings.append("no research links supplied; validate factual conflict elements against research")
    relationships = data.get("narrative_links")
    if not isinstance(relationships, dict):
        relationships = {}
        errors.append("narrative_links must be an object")
    for field in ("theme_connection", "main_thought_connection", "concept_connection"):
        if not _text(relationships.get(field)):
            errors.append(f"narrative_links.{field} is required")
    checks = data.get("validation_checks")
    if not isinstance(checks, dict):
        checks = {}
        errors.append("validation_checks must be an object")
    for field in CRITERIA:
        if checks.get(field) not in {"pass", "revise", "not_assessed"}:
            errors.append(f"validation_checks.{field} must be pass, revise, or not_assessed")
    if any(checks.get(k) != "pass" for k in CRITERIA):
        warnings.append("conflict requires further development or human assessment")
    decision = data.get("decision", {})
    if not isinstance(decision, dict):
        decision = {}
        errors.append("decision must be an object")
    ready = not errors and all(checks.get(k) == "pass" for k in CRITERIA)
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
        "item_id": ITEM_ID,
        "project_id": data.get("project_id"),
        "work_title": data.get("work_title"),
        "concept_id": data.get("concept_id"),
        "central_idea_id": data.get("central_idea_id"),
        "theme_id": data.get("theme_id"),
        "main_thought_id": data.get("main_thought_id"),
        "research_package_id": data.get("research_package_id"),
        "creative_brief_id": data.get("creative_brief_id"),
        "problem_statement": data.get("problem_statement"),
        "conflict_statement": data.get("conflict_statement"),
        "conflict_type": conflict_type,
        "protagonist_or_subject": data.get("protagonist_or_subject"),
        "protagonist_goal": data.get("protagonist_goal"),
        "opposing_force": data.get("opposing_force"),
        "stakes": data.get("stakes"),
        "irreconcilable_pressure": data.get("irreconcilable_pressure"),
        "dramatic_question": data.get("dramatic_question"),
        "escalation_and_turning_points": progression,
        "difficult_choices": choices,
        "possible_outcomes": outcomes,
        "narrative_links": relationships,
        "research_links": links,
        "validation_checks": checks,
        "decision": decision,
        "status": status,
        "errors": errors,
        "warnings": warnings,
    }
    result["conflict_sha256"] = hashlib.sha256(
        json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return result

def compile_dossier(data: dict[str, Any]) -> dict[str, Any]:
    return compile_conflict(data)
