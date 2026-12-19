"""GEN-PROD-053: capture and validate a distinctive creative concept."""
from __future__ import annotations
import hashlib
import json
from typing import Any

ITEM_ID = "GEN-PROD-053"
TEXT_FIELDS = ("project_id", "work_title", "central_idea_id", "research_package_id",
              "creative_brief_id", "facilitator_id", "prepared_on",
              "concept_statement", "audience_promise", "creative_mechanism",
              "world_or_context", "protagonist_or_subject", "emotional_engine",
              "distinctive_difference")
CHECKS = ("clarity", "coherence_with_central_idea", "audience_fit",
          "distinctiveness_hypothesis", "production_plausibility")
def _text(v: Any) -> bool:
    return isinstance(v, str) and bool(v.strip())

def compile_concept(data: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(data, dict):
        data = {}
        errors.append("input must be an object")
    for field in TEXT_FIELDS:
        if not _text(data.get(field)):
            errors.append(f"{field} is required")
    team = data.get("team_member_ids")
    if not isinstance(team, list) or not team or any(not _text(x) for x in team):
        errors.append("team_member_ids must be a non-empty list of member IDs")
        team = []
    if data.get("facilitator_id") not in team:
        errors.append("facilitator_id must belong to team_member_ids")
    components = data.get("concept_components")
    if not isinstance(components, dict):
        components = {}
        errors.append("concept_components must be an object")
    for field in ("story_world_rule", "character_or_subject_hook",
                  "conflict_seed", "visual_signature", "viewer_experience"):
        if not _text(components.get(field)):
            errors.append(f"concept_components.{field} is required")
    influences = data.get("influences_and_references", [])
    if not isinstance(influences, list):
        errors.append("influences_and_references must be a list")
        influences = []
    for i, item in enumerate(influences):
        if not isinstance(item, dict) or not _text(item.get("description")):
            errors.append(f"influences_and_references[{i}] requires description")
        elif item.get("relationship") not in {"inspiration", "contrast", "genre_convention", "research"}:
            errors.append(f"influences_and_references[{i}].relationship is invalid")
    research_links = data.get("research_links", [])
    if not isinstance(research_links, list) or any(not _text(x) for x in research_links):
        errors.append("research_links must be a list of non-empty reference IDs")
        research_links = []
    if not research_links:
        warnings.append("no research links supplied; verify the concept against the research package")
    boundaries = data.get("creative_boundaries", [])
    if not isinstance(boundaries, list) or any(not _text(x) for x in boundaries):
        errors.append("creative_boundaries must be a list of non-empty strings")
        boundaries = []
    checks = data.get("validation_checks")
    if not isinstance(checks, dict):
        checks = {}
        errors.append("validation_checks must be an object")
    for field in CHECKS:
        if checks.get(field) not in {"pass", "revise", "not_assessed"}:
            errors.append(f"validation_checks.{field} must be pass, revise, or not_assessed")
    if any(checks.get(k) != "pass" for k in CHECKS):
        warnings.append("concept requires further development or human assessment")
    decision = data.get("decision", {})
    if not isinstance(decision, dict):
        decision = {}
        errors.append("decision must be an object")
    ready = not errors and all(checks.get(k) == "pass" for k in CHECKS)
    approved = (decision.get("approved") is True
                and decision.get("approved_by") in team
                and _text(decision.get("decision_ref")))
    status = ("NEEDS_INPUT" if errors else "APPROVED" if ready and approved
              else "READY_FOR_REVIEW" if ready else "IN_DEVELOPMENT")
    result = {
        "item_id": ITEM_ID, "project_id": data.get("project_id"),
        "work_title": data.get("work_title"), "central_idea_id": data.get("central_idea_id"),
        "research_package_id": data.get("research_package_id"),
        "creative_brief_id": data.get("creative_brief_id"),
        "concept_statement": data.get("concept_statement"),
        "audience_promise": data.get("audience_promise"),
        "creative_mechanism": data.get("creative_mechanism"),
        "world_or_context": data.get("world_or_context"),
        "protagonist_or_subject": data.get("protagonist_or_subject"),
        "emotional_engine": data.get("emotional_engine"),
        "distinctive_difference": data.get("distinctive_difference"),
        "concept_components": components, "influences_and_references": influences,
        "research_links": research_links, "creative_boundaries": boundaries,
        "validation_checks": checks, "decision": decision,
        "status": status, "errors": errors, "warnings": warnings,
    }
    result["concept_sha256"] = hashlib.sha256(
        json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return result

def compile_dossier(data: dict[str, Any]) -> dict[str, Any]:
    return compile_concept(data)
