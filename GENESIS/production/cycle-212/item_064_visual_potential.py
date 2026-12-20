"""GEN-PROD-064: evidence-backed assessment of visual potential."""
from __future__ import annotations
import hashlib, json
from typing import Any

ITEM_ID = "GEN-PROD-064"
CRITERIA = ("visual_identity", "style_coherence", "visual_storytelling",
            "character_environment_design", "color_and_composition",
            "recognizability", "animation_realizability")
CHECKS = ("visual_references_reviewed", "style_direction_defined",
          "design_language_reviewed", "production_constraints_assessed",
          "visual_risks_reviewed")

def _text(v: Any) -> bool:
    return isinstance(v, str) and bool(v.strip())

def assess_visual_potential(data: dict[str, Any]) -> dict[str, Any]:
    errors, warnings = [], []
    if not isinstance(data, dict):
        data = {}; errors.append("input must be an object")
    for field in ("project_id", "work_title", "concept_id", "visual_direction_id",
                  "format", "facilitator_id", "prepared_on"):
        if not _text(data.get(field)): errors.append(f"{field} is required")
    team = data.get("team_member_ids")
    if not isinstance(team, list) or not team or any(not _text(x) for x in team):
        errors.append("team_member_ids must be a non-empty list"); team = []
    if data.get("facilitator_id") not in team: errors.append("facilitator_id must belong to team_member_ids")
    direction = data.get("visual_direction")
    if not isinstance(direction, dict): errors.append("visual_direction must be an object"); direction = {}
    for key in ("style_description", "visual_world", "palette_direction",
                "composition_principles", "reference_summary"):
        if not _text(direction.get(key)): errors.append(f"visual_direction.{key} is required")
    assets = data.get("design_targets")
    if not isinstance(assets, list) or not assets:
        errors.append("design_targets must contain at least one target"); assets = []
    target_ids = []
    for i, target in enumerate(assets):
        if not isinstance(target, dict):
            errors.append(f"design_targets[{i}] must be an object"); continue
        for key in ("target_id", "target_type", "visual_description", "design_evidence_ref"):
            if not _text(target.get(key)): errors.append(f"design_targets[{i}].{key} is required")
        if _text(target.get("target_id")): target_ids.append(target["target_id"])
    if len(set(target_ids)) != len(target_ids): errors.append("design target IDs must be unique")
    scenes = data.get("visual_scenes")
    if not isinstance(scenes, list) or not scenes:
        errors.append("visual_scenes must contain at least one scene"); scenes = []
    scene_ids = []
    for i, scene in enumerate(scenes):
        if not isinstance(scene, dict):
            errors.append(f"visual_scenes[{i}] must be an object"); continue
        for key in ("scene_id", "dramatic_purpose", "visual_action", "audience_read",
                    "visual_evidence_ref"):
            if not _text(scene.get(key)): errors.append(f"visual_scenes[{i}].{key} is required")
        if _text(scene.get("scene_id")): scene_ids.append(scene["scene_id"])
    if len(set(scene_ids)) != len(scene_ids): errors.append("visual scene IDs must be unique")
    ratings = data.get("ratings")
    if not isinstance(ratings, dict): errors.append("ratings must be an object"); ratings = {}
    scores = {}
    for criterion in CRITERIA:
        row = ratings.get(criterion)
        if not isinstance(row, dict):
            errors.append(f"ratings.{criterion} must be an object"); continue
        score = row.get("score")
        if not isinstance(score, int) or isinstance(score, bool) or not 1 <= score <= 5:
            errors.append(f"ratings.{criterion}.score must be an integer from 1 to 5")
        else: scores[criterion] = score
        if not _text(row.get("rationale")): errors.append(f"ratings.{criterion}.rationale is required")
        refs = row.get("evidence_refs")
        if not isinstance(refs, list) or not refs or any(not _text(x) for x in refs):
            errors.append(f"ratings.{criterion}.evidence_refs must contain evidence IDs")
    constraints = data.get("production_constraints")
    if not isinstance(constraints, list) or not constraints or any(not _text(x) for x in constraints):
        errors.append("production_constraints must be a non-empty list")
        constraints = []
    checks = data.get("validation_checks")
    if not isinstance(checks, dict): errors.append("validation_checks must be an object"); checks = {}
    for key in CHECKS:
        if checks.get(key) not in {"pass", "revise", "not_assessed"}:
            errors.append(f"validation_checks.{key} must be pass, revise or not_assessed")
    decision = data.get("decision", {})
    if not isinstance(decision, dict): errors.append("decision must be an object"); decision = {}
    ready = not errors and len(scores) == len(CRITERIA) and all(checks.get(k) == "pass" for k in CHECKS)
    approved = decision.get("approved") is True and decision.get("approved_by") in team and _text(decision.get("decision_ref"))
    average = round(sum(scores.values()) / len(CRITERIA), 2) if len(scores) == len(CRITERIA) else None
    if average is not None and average < 3: warnings.append("visual potential score is below 3; revisit the visual direction")
    if not scenes: warnings.append("no visual storytelling scenes supplied")
    status = "NEEDS_INPUT" if errors else "APPROVED" if ready and approved else "READY_FOR_REVIEW" if ready else "IN_DEVELOPMENT"
    result = {"item_id": ITEM_ID, "project_id": data.get("project_id"),
              "work_title": data.get("work_title"), "concept_id": data.get("concept_id"),
              "visual_direction_id": data.get("visual_direction_id"), "format": data.get("format"),
              "visual_direction": direction, "design_targets": assets, "visual_scenes": scenes,
              "ratings": ratings, "average_score": average, "production_constraints": constraints,
              "validation_checks": checks, "decision": decision, "status": status,
              "errors": errors, "warnings": warnings}
    result["visual_potential_sha256"] = hashlib.sha256(json.dumps(result, ensure_ascii=False,
        sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return result

def compile_dossier(data: dict[str, Any]) -> dict[str, Any]:
    return assess_visual_potential(data)
