"""GEN-PROD-054: define and validate the main theme of a creative work."""
from __future__ import annotations
import hashlib
import json
from typing import Any

ITEM_ID = "GEN-PROD-054"
REQUIRED = ("project_id", "work_title", "concept_id", "central_idea_id",
            "research_package_id", "creative_brief_id", "facilitator_id",
            "prepared_on", "main_theme", "theme_statement",
            "thematic_scope", "audience_relevance")
CRITERIA = ("clarity", "alignment_with_concept", "depth", "audience_relevance",
            "dramatic_expressibility")

def _text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())

def compile_main_theme(data: dict[str, Any]) -> dict[str, Any]:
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
    dimensions = data.get("theme_dimensions")
    if not isinstance(dimensions, dict):
        dimensions = {}
        errors.append("theme_dimensions must be an object")
    for field in ("human_or_social_concern", "value_or_tension",
                  "story_world_expression", "recurring_motifs"):
        value = dimensions.get(field)
        if field == "recurring_motifs":
            if not isinstance(value, list) or any(not _text(x) for x in value):
                errors.append("theme_dimensions.recurring_motifs must be a list of non-empty strings")
        elif not _text(value):
            errors.append(f"theme_dimensions.{field} is required")
    references = data.get("research_links", [])
    if not isinstance(references, list) or any(not _text(x) for x in references):
        errors.append("research_links must be a list of non-empty reference IDs")
        references = []
    if not references:
        warnings.append("no research links supplied; verify thematic grounding against the research package")
    distinctions = data.get("related_elements")
    if not isinstance(distinctions, dict):
        distinctions = {}
        errors.append("related_elements must be an object")
    for field in ("central_idea_difference", "thesis_difference", "concept_connection"):
        if not _text(distinctions.get(field)):
            errors.append(f"related_elements.{field} is required")
    criteria = data.get("validation_checks")
    if not isinstance(criteria, dict):
        criteria = {}
        errors.append("validation_checks must be an object")
    for field in CRITERIA:
        if criteria.get(field) not in {"pass", "revise", "not_assessed"}:
            errors.append(f"validation_checks.{field} must be pass, revise, or not_assessed")
    if any(criteria.get(k) != "pass" for k in CRITERIA):
        warnings.append("theme needs further development or human assessment")
    decision = data.get("decision", {})
    if not isinstance(decision, dict):
        decision = {}
        errors.append("decision must be an object")
    ready = not errors and all(criteria.get(k) == "pass" for k in CRITERIA)
    approved = (decision.get("approved") is True
                and decision.get("approved_by") in members
                and _text(decision.get("decision_ref")))
    status = ("NEEDS_INPUT" if errors else "APPROVED" if ready and approved
              else "READY_FOR_REVIEW" if ready else "IN_DEVELOPMENT")
    result = {
        "item_id": ITEM_ID, "project_id": data.get("project_id"),
        "work_title": data.get("work_title"), "concept_id": data.get("concept_id"),
        "central_idea_id": data.get("central_idea_id"),
        "research_package_id": data.get("research_package_id"),
        "creative_brief_id": data.get("creative_brief_id"),
        "main_theme": data.get("main_theme"), "theme_statement": data.get("theme_statement"),
        "thematic_scope": data.get("thematic_scope"),
        "audience_relevance": data.get("audience_relevance"),
        "theme_dimensions": dimensions, "related_elements": distinctions,
        "research_links": references, "validation_checks": criteria,
        "decision": decision, "status": status, "errors": errors, "warnings": warnings,
    }
    result["theme_sha256"] = hashlib.sha256(
        json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return result

def compile_dossier(data: dict[str, Any]) -> dict[str, Any]:
    return compile_main_theme(data)
