"""GEN-PROD-066: assess sequel, series and franchise expansion potential."""
from __future__ import annotations
import hashlib, json
from typing import Any

ITEM_ID = "GEN-PROD-066"
CRITERIA = ("world_expansion", "character_longevity", "story_engine_repeatability",
            "thematic_sustainability", "format_flexibility", "audience_promise_clarity",
            "creative_distinctiveness")
CHECKS = ("core_story_stands_alone", "expansion_paths_documented",
          "character_and_world_bible_reviewed", "rights_and_ownership_checked",
          "production_and_market_assumptions_reviewed")

def _text(v: Any) -> bool:
    return isinstance(v, str) and bool(v.strip())

def assess_franchise_potential(data: dict[str, Any]) -> dict[str, Any]:
    errors, warnings = [], []
    if not isinstance(data, dict):
        data = {}; errors.append("input must be an object")
    for field in ("project_id", "work_title", "concept_id", "expansion_intent",
                  "facilitator_id", "prepared_on"):
        if not _text(data.get(field)): errors.append(f"{field} is required")
    team = data.get("team_member_ids")
    if not isinstance(team, list) or not team or any(not _text(x) for x in team):
        errors.append("team_member_ids must be a non-empty list"); team = []
    if data.get("facilitator_id") not in team: errors.append("facilitator_id must belong to team_member_ids")
    standalone = data.get("standalone_story")
    if not isinstance(standalone, dict): errors.append("standalone_story must be an object"); standalone = {}
    for key in ("central_resolution", "emotional_payoff", "closure_evidence_ref"):
        if not _text(standalone.get(key)): errors.append(f"standalone_story.{key} is required")
    paths = data.get("expansion_paths")
    if not isinstance(paths, list) or not paths:
        errors.append("expansion_paths must contain at least one path"); paths = []
    ids = []
    for i, path in enumerate(paths):
        if not isinstance(path, dict):
            errors.append(f"expansion_paths[{i}] must be an object"); continue
        for key in ("path_id", "format", "premise", "new_value", "continuity_link",
                    "creative_owner_id", "feasibility_evidence_ref"):
            if not _text(path.get(key)): errors.append(f"expansion_paths[{i}].{key} is required")
        if _text(path.get("path_id")): ids.append(path["path_id"])
        if path.get("format") not in {"sequel", "series", "prequel", "spin_off", "special", "game", "other"}:
            errors.append(f"expansion_paths[{i}].format is not supported")
        if path.get("creative_owner_id") and path["creative_owner_id"] not in team:
            errors.append(f"expansion_paths[{i}].creative_owner_id must belong to team_member_ids")
    if len(set(ids)) != len(ids): errors.append("expansion path IDs must be unique")
    assets = data.get("franchise_assets")
    if not isinstance(assets, list) or not assets:
        errors.append("franchise_assets must contain at least one asset"); assets = []
    for i, asset in enumerate(assets):
        if not isinstance(asset, dict):
            errors.append(f"franchise_assets[{i}] must be an object"); continue
        for key in ("asset_id", "asset_type", "description", "ownership_status", "evidence_ref"):
            if not _text(asset.get(key)): errors.append(f"franchise_assets[{i}].{key} is required")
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
    assumptions = data.get("assumptions_and_risks")
    if not isinstance(assumptions, list) or not assumptions or any(not _text(x) for x in assumptions):
        errors.append("assumptions_and_risks must be a non-empty list")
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
    if average is not None and average < 3: warnings.append("expansion potential score is below 3; reconsider expansion strategy")
    if len(paths) < 2: warnings.append("only one expansion path documented; diversification has not been demonstrated")
    if standalone.get("central_resolution") and paths and any(isinstance(p, dict) and p.get("premise") == standalone.get("central_resolution") for p in paths):
        warnings.append("an expansion premise duplicates the original resolution; protect standalone closure")
    result = {"item_id": ITEM_ID, "project_id": data.get("project_id"),
        "work_title": data.get("work_title"), "concept_id": data.get("concept_id"),
        "expansion_intent": data.get("expansion_intent"), "standalone_story": standalone,
        "expansion_paths": paths, "franchise_assets": assets, "ratings": ratings,
        "average_score": average, "assumptions_and_risks": data.get("assumptions_and_risks"),
        "validation_checks": checks, "decision": decision,
        "status": "NOT_APPLICABLE" if data.get("expansion_intent") == "no" and not errors else
        "NEEDS_INPUT" if errors else "APPROVED" if ready and approved else
        "READY_FOR_REVIEW" if ready else "IN_DEVELOPMENT",
        "errors": errors, "warnings": warnings}
    result["franchise_potential_sha256"] = hashlib.sha256(json.dumps(result, ensure_ascii=False,
        sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return result

def compile_dossier(data: dict[str, Any]) -> dict[str, Any]:
    return assess_franchise_potential(data)
