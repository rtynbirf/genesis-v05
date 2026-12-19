"""GEN-PROD-052: structure and validate the central idea of a creative work."""
from __future__ import annotations
import hashlib
import json
from typing import Any

ITEM_ID = "GEN-PROD-052"
REQUIRED_TEXT = (
    "project_id", "work_title", "research_package_id", "creative_brief_id",
    "facilitator_id", "prepared_on", "central_idea", "thematic_question",
    "intended_audience_takeaway", "why_now",
)
def _text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())

def compile_central_idea(data: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(data, dict):
        data = {}
        errors.append("input must be an object")
    for field in REQUIRED_TEXT:
        if not _text(data.get(field)):
            errors.append(f"{field} is required")
    team = data.get("team_member_ids")
    if not isinstance(team, list) or not team or any(not _text(x) for x in team):
        errors.append("team_member_ids must be a non-empty list of member IDs")
        team = []
    if data.get("facilitator_id") not in team:
        errors.append("facilitator_id must belong to team_member_ids")
    components = data.get("dramatic_engine")
    if not isinstance(components, dict):
        components = {}
        errors.append("dramatic_engine must be an object")
    for field in ("protagonist_or_subject", "desire_or_goal", "obstacle_or_tension", "stakes", "transformation_or_discovery"):
        if not _text(components.get(field)):
            errors.append(f"dramatic_engine.{field} is required")
    evidence = data.get("research_links", [])
    if not isinstance(evidence, list) or any(not _text(x) for x in evidence):
        errors.append("research_links must be a list of non-empty reference IDs")
        evidence = []
    if not evidence:
        warnings.append("no research links supplied; verify the idea against the approved research package")
    boundaries = data.get("creative_boundaries", [])
    if not isinstance(boundaries, list) or any(not _text(x) for x in boundaries):
        errors.append("creative_boundaries must be a list of non-empty strings")
        boundaries = []
    checks = data.get("validation_checks")
    if not isinstance(checks, dict):
        checks = {}
        errors.append("validation_checks must be an object")
    for field in ("clarity", "cohesion", "audience_relevance", "distinctiveness", "dramatic_potential"):
        if checks.get(field) not in {"pass", "revise", "not_assessed"}:
            errors.append(f"validation_checks.{field} must be pass, revise, or not_assessed")
    if any(v == "revise" for v in checks.values() if isinstance(v, str)):
        warnings.append("one or more central-idea validation checks require revision")
    if any(v == "not_assessed" for v in checks.values() if isinstance(v, str)):
        warnings.append("one or more central-idea validation checks remain unassessed")
    decision = data.get("decision", {})
    if not isinstance(decision, dict):
        decision = {}
        errors.append("decision must be an object")
    ready = not errors and all(checks.get(k) == "pass" for k in ("clarity", "cohesion", "audience_relevance", "distinctiveness", "dramatic_potential"))
    approved = decision.get("approved") is True and decision.get("approved_by") in team and _text(decision.get("decision_ref"))
    status = "NEEDS_INPUT" if errors else "APPROVED" if ready and approved else "READY_FOR_REVIEW" if ready else "IN_DEVELOPMENT"
    result = {
        "item_id": ITEM_ID, "project_id": data.get("project_id"),
        "work_title": data.get("work_title"), "research_package_id": data.get("research_package_id"),
        "creative_brief_id": data.get("creative_brief_id"), "central_idea": data.get("central_idea"),
        "thematic_question": data.get("thematic_question"),
        "intended_audience_takeaway": data.get("intended_audience_takeaway"),
        "why_now": data.get("why_now"), "dramatic_engine": components,
        "research_links": evidence, "creative_boundaries": boundaries,
        "validation_checks": checks, "decision": decision,
        "status": status, "errors": errors, "warnings": warnings,
    }
    result["central_idea_sha256"] = hashlib.sha256(
        json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return result

def compile_dossier(data: dict[str, Any]) -> dict[str, Any]:
    return compile_central_idea(data)
