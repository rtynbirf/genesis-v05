"""GEN-PROD-057: document and validate a work's distinctive differentiator."""
from __future__ import annotations
import hashlib
import json
from typing import Any

ITEM_ID = "GEN-PROD-057"
REQUIRED = (
    "project_id", "work_title", "concept_id", "central_idea_id", "theme_id",
    "conflict_id", "research_package_id", "creative_brief_id", "facilitator_id",
    "prepared_on", "distinctive_claim", "audience_perceived_difference",
    "creative_mechanism", "category_or_comparison_frame", "why_it_matters",
)
CRITERIA = (
    "specificity", "traceability_to_concept", "audience_legibility",
    "meaningful_difference", "feasibility", "evidence_quality",
)
DIMENSIONS = ("narrative", "character_or_subject", "world", "visual_language",
              "sound_or_music", "format_or_structure", "audience_experience")

def _text(v: Any) -> bool:
    return isinstance(v, str) and bool(v.strip())

def compile_differentiator(data: dict[str, Any]) -> dict[str, Any]:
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
    dimensions = data.get("differentiator_dimensions")
    if not isinstance(dimensions, dict):
        dimensions = {}
        errors.append("differentiator_dimensions must be an object")
    for field in DIMENSIONS:
        value = dimensions.get(field, "")
        if value is not None and not isinstance(value, str):
            errors.append(f"differentiator_dimensions.{field} must be a string")
    selected = data.get("primary_dimensions")
    if not isinstance(selected, list) or not selected or any(x not in DIMENSIONS for x in selected):
        errors.append("primary_dimensions must be a non-empty list of supported dimensions")
        selected = []
    if len(set(selected)) != len(selected):
        errors.append("primary_dimensions must not contain duplicates")
    comparables = data.get("comparison_references")
    if not isinstance(comparables, list):
        errors.append("comparison_references must be a list")
        comparables = []
    for i, ref in enumerate(comparables):
        if not isinstance(ref, dict) or not _text(ref.get("work_or_reference")) or not _text(ref.get("comparison_basis")):
            errors.append(f"comparison_references[{i}] requires work_or_reference and comparison_basis")
    evidence = data.get("evidence_links", [])
    if not isinstance(evidence, list) or any(not _text(x) for x in evidence):
        errors.append("evidence_links must be a list of non-empty reference IDs")
        evidence = []
    if not evidence:
        warnings.append("no evidence links supplied; differentiator remains an unverified hypothesis")
    if not comparables:
        warnings.append("no comparison references supplied; do not claim market-wide uniqueness")
    risks = data.get("similarity_risks", [])
    if not isinstance(risks, list) or any(not _text(x) for x in risks):
        errors.append("similarity_risks must be a list of non-empty strings")
        risks = []
    mitigations = data.get("risk_responses", [])
    if not isinstance(mitigations, list) or any(not _text(x) for x in mitigations):
        errors.append("risk_responses must be a list of non-empty strings")
        mitigations = []
    checks = data.get("validation_checks")
    if not isinstance(checks, dict):
        checks = {}
        errors.append("validation_checks must be an object")
    for field in CRITERIA:
        if checks.get(field) not in {"pass", "revise", "not_assessed"}:
            errors.append(f"validation_checks.{field} must be pass, revise, or not_assessed")
    if any(checks.get(k) != "pass" for k in CRITERIA):
        warnings.append("differentiator requires further development or human assessment")
    decision = data.get("decision", {})
    if not isinstance(decision, dict):
        decision = {}
        errors.append("decision must be an object")
    ready = not errors and all(checks.get(k) == "pass" for k in CRITERIA)
    approved = (decision.get("approved") is True
                and decision.get("approved_by") in members
                and _text(decision.get("decision_ref")))
    status = ("NEEDS_INPUT" if errors else "APPROVED" if ready and approved
              else "READY_FOR_REVIEW" if ready else "IN_DEVELOPMENT")
    result = {
        "item_id": ITEM_ID, "project_id": data.get("project_id"),
        "work_title": data.get("work_title"), "concept_id": data.get("concept_id"),
        "central_idea_id": data.get("central_idea_id"), "theme_id": data.get("theme_id"),
        "conflict_id": data.get("conflict_id"), "research_package_id": data.get("research_package_id"),
        "creative_brief_id": data.get("creative_brief_id"),
        "distinctive_claim": data.get("distinctive_claim"),
        "audience_perceived_difference": data.get("audience_perceived_difference"),
        "creative_mechanism": data.get("creative_mechanism"),
        "category_or_comparison_frame": data.get("category_or_comparison_frame"),
        "why_it_matters": data.get("why_it_matters"),
        "differentiator_dimensions": dimensions, "primary_dimensions": selected,
        "comparison_references": comparables, "evidence_links": evidence,
        "similarity_risks": risks, "risk_responses": mitigations,
        "validation_checks": checks, "decision": decision,
        "status": status, "errors": errors, "warnings": warnings,
    }
    result["differentiator_sha256"] = hashlib.sha256(
        json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return result

def compile_dossier(data: dict[str, Any]) -> dict[str, Any]:
    return compile_differentiator(data)
