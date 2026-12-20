"""GEN-PROD-063: structured assessment of a story concept's dramatic potential."""
from __future__ import annotations
import hashlib, json
from typing import Any

ITEM_ID = "GEN-PROD-063"
CRITERIA = ("central_conflict_strength", "plot_development_potential",
            "character_arc_potential", "turning_point_quality",
            "stakes_escalation", "climax_potential", "long_form_sustainability")
CHECKS = ("story_premise_confirmed", "causal_logic_reviewed",
          "character_arcs_reviewed", "stakes_and_escalation_reviewed",
          "format_and_length_reviewed")

def _text(v: Any) -> bool:
    return isinstance(v, str) and bool(v.strip())

def assess_dramatic_potential(data: dict[str, Any]) -> dict[str, Any]:
    errors, warnings = [], []
    if not isinstance(data, dict):
        data = {}; errors.append("input must be an object")
    for field in ("project_id", "work_title", "concept_id", "format", "intended_length",
                  "facilitator_id", "prepared_on"):
        if not _text(data.get(field)): errors.append(f"{field} is required")
    team = data.get("team_member_ids")
    if not isinstance(team, list) or not team or any(not _text(x) for x in team):
        errors.append("team_member_ids must be a non-empty list"); team = []
    if data.get("facilitator_id") not in team: errors.append("facilitator_id must belong to team_member_ids")
    story = data.get("story_engine")
    if not isinstance(story, dict): errors.append("story_engine must be an object"); story = {}
    for key in ("protagonist", "dramatic_goal", "opposing_force", "central_conflict",
                "stakes", "resolution_direction"):
        if not _text(story.get(key)): errors.append(f"story_engine.{key} is required")
    events = data.get("turning_points")
    if not isinstance(events, list) or len(events) < 3:
        errors.append("turning_points must contain at least three ordered events"); events = []
    event_ids = []
    for i, event in enumerate(events):
        if not isinstance(event, dict):
            errors.append(f"turning_points[{i}] must be an object"); continue
        if not _text(event.get("event_id")): errors.append(f"turning_points[{i}].event_id is required")
        else: event_ids.append(event["event_id"])
        for key in ("position", "event", "consequence", "stakes_change"):
            if not _text(event.get(key)): errors.append(f"turning_points[{i}].{key} is required")
        if not isinstance(event.get("causal_link_refs"), list) or not event.get("causal_link_refs") or any(not _text(x) for x in event["causal_link_refs"]):
            errors.append(f"turning_points[{i}].causal_link_refs must contain references")
    if len(set(event_ids)) != len(event_ids): errors.append("turning point event_id values must be unique")
    arcs = data.get("character_arcs")
    if not isinstance(arcs, list) or not arcs:
        errors.append("character_arcs must contain at least one character arc"); arcs = []
    for i, arc in enumerate(arcs):
        if not isinstance(arc, dict):
            errors.append(f"character_arcs[{i}] must be an object"); continue
        for key in ("character_id", "starting_state", "pressure", "change", "arc_evidence_ref"):
            if not _text(arc.get(key)): errors.append(f"character_arcs[{i}].{key} is required")
    ratings = data.get("ratings")
    if not isinstance(ratings, dict): errors.append("ratings must be an object"); ratings = {}
    scored = {}
    for criterion in CRITERIA:
        row = ratings.get(criterion)
        if not isinstance(row, dict):
            errors.append(f"ratings.{criterion} must be an object"); continue
        score = row.get("score")
        if not isinstance(score, int) or isinstance(score, bool) or not 1 <= score <= 5:
            errors.append(f"ratings.{criterion}.score must be an integer from 1 to 5")
        else: scored[criterion] = score
        if not _text(row.get("rationale")): errors.append(f"ratings.{criterion}.rationale is required")
        refs = row.get("evidence_refs")
        if not isinstance(refs, list) or not refs or any(not _text(x) for x in refs):
            errors.append(f"ratings.{criterion}.evidence_refs must contain evidence IDs")
    checks = data.get("validation_checks")
    if not isinstance(checks, dict): errors.append("validation_checks must be an object"); checks = {}
    for key in CHECKS:
        if checks.get(key) not in {"pass", "revise", "not_assessed"}:
            errors.append(f"validation_checks.{key} must be pass, revise or not_assessed")
    decision = data.get("decision", {})
    if not isinstance(decision, dict): errors.append("decision must be an object"); decision = {}
    ready = not errors and len(scored) == len(CRITERIA) and all(checks.get(k) == "pass" for k in CHECKS)
    approved = decision.get("approved") is True and decision.get("approved_by") in team and _text(decision.get("decision_ref"))
    average = round(sum(scored.values()) / len(CRITERIA), 2) if len(scored) == len(CRITERIA) else None
    if average is not None and average < 3: warnings.append("overall dramatic-potential score is below 3; revisit the story engine")
    if len(events) >= 3 and len({e.get("stakes_change") for e in events if isinstance(e, dict)}) < 2:
        warnings.append("turning points show little stated variation in stakes escalation")
    status = "NEEDS_INPUT" if errors else "APPROVED" if ready and approved else "READY_FOR_REVIEW" if ready else "IN_DEVELOPMENT"
    result = {"item_id": ITEM_ID, "project_id": data.get("project_id"), "work_title": data.get("work_title"),
              "concept_id": data.get("concept_id"), "format": data.get("format"),
              "intended_length": data.get("intended_length"), "story_engine": story,
              "turning_points": events, "character_arcs": arcs, "ratings": ratings,
              "average_score": average, "validation_checks": checks, "decision": decision,
              "status": status, "errors": errors, "warnings": warnings}
    result["dramatic_potential_sha256"] = hashlib.sha256(json.dumps(result, ensure_ascii=False, sort_keys=True,
                 separators=(",", ":")).encode()).hexdigest()
    return result

def compile_dossier(data: dict[str, Any]) -> dict[str, Any]:
    return assess_dramatic_potential(data)
