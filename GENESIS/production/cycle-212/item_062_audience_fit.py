"""GEN-PROD-062: assess concept alignment with a defined target audience."""
from __future__ import annotations
import hashlib, json
from typing import Any

ITEM_ID = "GEN-PROD-062"
CRITERIA = ("needs_alignment", "interest_and_appeal", "age_suitability",
            "cultural_accessibility", "representation_and_inclusion",
            "format_and_channel_fit")
CHECKS = ("audience_profile_validated", "evidence_reviewed", "risks_assessed",
          "recommendations_agreed")

def _text(v: Any) -> bool:
    return isinstance(v, str) and bool(v.strip())

def assess_audience_fit(data: dict[str, Any]) -> dict[str, Any]:
    errors, warnings = [], []
    if not isinstance(data, dict):
        data = {}; errors.append("input must be an object")
    for field in ("project_id", "work_title", "concept_id", "audience_profile_id",
                  "primary_segment", "facilitator_id", "prepared_on"):
        if not _text(data.get(field)): errors.append(f"{field} is required")
    team = data.get("team_member_ids")
    if not isinstance(team, list) or not team or any(not _text(x) for x in team):
        errors.append("team_member_ids must be a non-empty list"); team = []
    if data.get("facilitator_id") not in team: errors.append("facilitator_id must belong to team_member_ids")
    profile = data.get("audience_profile")
    if not isinstance(profile, dict): errors.append("audience_profile must be an object"); profile = {}
    for key in ("needs", "interests", "age_range", "viewing_context", "accessibility_needs"):
        value = profile.get(key)
        if not isinstance(value, list) or not value or any(not _text(x) for x in value):
            errors.append(f"audience_profile.{key} must be a non-empty list of descriptions")
    secondary = data.get("secondary_segments", [])
    if not isinstance(secondary, list) or any(not _text(x) for x in secondary):
        errors.append("secondary_segments must be a list of segment descriptions"); secondary = []
    assessments = data.get("assessments")
    if not isinstance(assessments, list) or not assessments:
        errors.append("assessments must contain at least one segment assessment"); assessments = []
    outputs = []
    seen = set()
    for i, row in enumerate(assessments):
        if not isinstance(row, dict):
            errors.append(f"assessments[{i}] must be an object"); continue
        segment = row.get("segment_id")
        if not _text(segment): errors.append(f"assessments[{i}].segment_id is required")
        elif segment in seen: errors.append(f"duplicate segment_id: {segment}")
        else: seen.add(segment)
        scores, refs = {}, {}
        for criterion in CRITERIA:
            score = row.get("scores", {}).get(criterion) if isinstance(row.get("scores"), dict) else None
            if not isinstance(score, int) or isinstance(score, bool) or not 1 <= score <= 5:
                errors.append(f"assessments[{i}].scores.{criterion} must be an integer from 1 to 5")
            else: scores[criterion] = score
            evidence = row.get("evidence_refs", {}).get(criterion) if isinstance(row.get("evidence_refs"), dict) else None
            if not isinstance(evidence, list) or not evidence or any(not _text(x) for x in evidence):
                errors.append(f"assessments[{i}].evidence_refs.{criterion} must contain evidence IDs")
            else: refs[criterion] = evidence
        risks = row.get("risks", [])
        recs = row.get("recommendations", [])
        for name, value in (("risks", risks), ("recommendations", recs)):
            if not isinstance(value, list) or any(not _text(x) for x in value):
                errors.append(f"assessments[{i}].{name} must be a list of descriptions")
        if len(scores) == len(CRITERIA):
            outputs.append({"segment_id": segment, "scores": scores,
                            "average_score": round(sum(scores.values()) / len(CRITERIA), 2),
                            "evidence_refs": refs, "risks": risks, "recommendations": recs})
    if len(outputs) != len(assessments): warnings.append("one or more segment assessments are incomplete")
    if not secondary: warnings.append("no secondary audience segments specified")
    checks = data.get("validation_checks")
    if not isinstance(checks, dict): errors.append("validation_checks must be an object"); checks = {}
    for key in CHECKS:
        if checks.get(key) not in {"pass", "revise", "not_assessed"}:
            errors.append(f"validation_checks.{key} must be pass, revise or not_assessed")
    decision = data.get("decision", {})
    if not isinstance(decision, dict): errors.append("decision must be an object"); decision = {}
    ready = not errors and len(outputs) == len(assessments) and all(checks.get(k) == "pass" for k in CHECKS)
    approved = decision.get("approved") is True and decision.get("approved_by") in team and _text(decision.get("decision_ref"))
    status = "NEEDS_INPUT" if errors else "APPROVED" if ready and approved else "READY_FOR_REVIEW" if ready else "IN_DEVELOPMENT"
    result = {"item_id": ITEM_ID, "project_id": data.get("project_id"), "work_title": data.get("work_title"),
              "concept_id": data.get("concept_id"), "audience_profile_id": data.get("audience_profile_id"),
              "primary_segment": data.get("primary_segment"), "secondary_segments": secondary,
              "assessments": outputs, "validation_checks": checks, "decision": decision,
              "status": status, "errors": errors, "warnings": warnings}
    result["audience_fit_sha256"] = hashlib.sha256(json.dumps(result, ensure_ascii=False, sort_keys=True,
                 separators=(",", ":")).encode()).hexdigest()
    return result

def compile_dossier(data: dict[str, Any]) -> dict[str, Any]:
    return assess_audience_fit(data)
