"""GEN-PROD-065: assess whether planned scenes can be expressed effectively through animation."""
from __future__ import annotations
import hashlib, json
from typing import Any

ITEM_ID = "GEN-PROD-065"
CRITERIA = ("motion_readability", "acting_and_performance", "staging_and_screen_direction",
            "timing_and_rhythm", "emotional_expression", "technical_feasibility",
            "sequence_continuity")
CHECKS = ("scene_intent_reviewed", "motion_and_staging_reviewed",
          "animation_method_selected", "technical_risks_assessed",
          "animatic_or_motion_test_reviewed")

def _text(v: Any) -> bool:
    return isinstance(v, str) and bool(v.strip())

def assess_animation_scenes(data: dict[str, Any]) -> dict[str, Any]:
    errors, warnings = [], []
    if not isinstance(data, dict):
        data = {}; errors.append("input must be an object")
    for field in ("project_id", "work_title", "concept_id", "sequence_id",
                  "animation_format", "facilitator_id", "prepared_on"):
        if not _text(data.get(field)): errors.append(f"{field} is required")
    team = data.get("team_member_ids")
    if not isinstance(team, list) or not team or any(not _text(x) for x in team):
        errors.append("team_member_ids must be a non-empty list"); team = []
    if data.get("facilitator_id") not in team: errors.append("facilitator_id must belong to team_member_ids")
    scenes = data.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        errors.append("scenes must contain at least one scene"); scenes = []
    scene_ids = []
    outputs = []
    for i, scene in enumerate(scenes):
        if not isinstance(scene, dict):
            errors.append(f"scenes[{i}] must be an object"); continue
        for key in ("scene_id", "dramatic_intent", "animated_action", "character_performance",
                    "staging", "timing_plan", "transition_in", "transition_out",
                    "animation_method", "production_estimate_ref"):
            if not _text(scene.get(key)): errors.append(f"scenes[{i}].{key} is required")
        if _text(scene.get("scene_id")): scene_ids.append(scene["scene_id"])
        refs = scene.get("reference_refs")
        if not isinstance(refs, list) or not refs or any(not _text(x) for x in refs):
            errors.append(f"scenes[{i}].reference_refs must contain evidence IDs")
        risks = scene.get("technical_risks")
        if not isinstance(risks, list) or any(not _text(x) for x in risks):
            errors.append(f"scenes[{i}].technical_risks must be a list of descriptions")
        outputs.append(scene)
    if len(set(scene_ids)) != len(scene_ids): errors.append("scene IDs must be unique")
    if scenes and all(isinstance(s, dict) and _text(s.get("scene_id")) for s in scenes):
        if [s["scene_id"] for s in scenes] != scene_ids: warnings.append("scene ordering could not be fully validated")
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
        errors.append("production_constraints must be a non-empty list"); constraints = []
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
    if average is not None and average < 3: warnings.append("animation-scene potential is below 3; revise staging, performance or method")
    if any(isinstance(s, dict) and s.get("technical_risks") for s in scenes):
        warnings.append("scene technical risks are recorded and must be dispositioned by production")
    result = {"item_id": ITEM_ID, "project_id": data.get("project_id"),
              "work_title": data.get("work_title"), "concept_id": data.get("concept_id"),
              "sequence_id": data.get("sequence_id"), "animation_format": data.get("animation_format"),
              "scenes": outputs, "ratings": ratings, "average_score": average,
              "production_constraints": constraints, "validation_checks": checks,
              "decision": decision, "status": "NEEDS_INPUT" if errors else
              "APPROVED" if ready and approved else "READY_FOR_REVIEW" if ready else "IN_DEVELOPMENT",
              "errors": errors, "warnings": warnings}
    result["animation_scenes_sha256"] = hashlib.sha256(json.dumps(result, ensure_ascii=False,
        sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return result

def compile_dossier(data: dict[str, Any]) -> dict[str, Any]:
    return assess_animation_scenes(data)
