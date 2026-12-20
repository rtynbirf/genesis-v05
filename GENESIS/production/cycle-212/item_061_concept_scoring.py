"""GEN-PROD-061: weighted, evidence-backed comparison of concept variants."""
from __future__ import annotations
import hashlib, json
from typing import Any

ITEM_ID = "GEN-PROD-061"
CRITERIA = ("originality", "expressiveness", "feasibility", "audience_potential")
SCALE_MIN, SCALE_MAX = 1, 5

def _text(v: Any) -> bool:
    return isinstance(v, str) and bool(v.strip())

def evaluate_concepts(data: dict[str, Any]) -> dict[str, Any]:
    errors, warnings = [], []
    if not isinstance(data, dict):
        data = {}; errors.append("input must be an object")
    for field in ("project_id", "work_title", "concept_variants_id", "facilitator_id", "prepared_on"):
        if not _text(data.get(field)): errors.append(f"{field} is required")
    team = data.get("team_member_ids")
    if not isinstance(team, list) or not team or any(not _text(x) for x in team):
        errors.append("team_member_ids must be a non-empty list"); team = []
    if data.get("facilitator_id") not in team: errors.append("facilitator_id must belong to team_member_ids")
    variants = data.get("variant_ids")
    if not isinstance(variants, list) or len(variants) < 3 or any(not _text(x) for x in variants):
        errors.append("variant_ids must contain at least three variant IDs"); variants = []
    if len(set(variants)) != len(variants): errors.append("variant_ids must be unique")
    raw_weights = data.get("weights")
    weights = {}
    if not isinstance(raw_weights, dict):
        errors.append("weights must be an object"); raw_weights = {}
    for key in CRITERIA:
        val = raw_weights.get(key)
        if not isinstance(val, (int, float)) or isinstance(val, bool) or val < 0:
            errors.append(f"weights.{key} must be a non-negative number")
        else: weights[key] = float(val)
    if len(weights) == len(CRITERIA) and abs(sum(weights.values()) - 1.0) > 0.000001:
        errors.append("criterion weights must sum to 1.0")
    ratings = data.get("ratings")
    if not isinstance(ratings, dict): errors.append("ratings must be an object"); ratings = {}
    results = []
    for variant in variants:
        row = ratings.get(variant)
        if not isinstance(row, dict):
            errors.append(f"ratings.{variant} must be an object"); continue
        scores, evidence = {}, {}
        for criterion in CRITERIA:
            score = row.get(criterion)
            if not isinstance(score, int) or isinstance(score, bool) or not SCALE_MIN <= score <= SCALE_MAX:
                errors.append(f"ratings.{variant}.{criterion} must be an integer from 1 to 5")
            else: scores[criterion] = score
            refs = row.get("evidence_refs", {}).get(criterion) if isinstance(row.get("evidence_refs"), dict) else None
            if not isinstance(refs, list) or not refs or any(not _text(x) for x in refs):
                errors.append(f"ratings.{variant}.evidence_refs.{criterion} must contain evidence IDs")
            else: evidence[criterion] = refs
        if len(scores) == len(CRITERIA) and len(weights) == len(CRITERIA):
            results.append({"variant_id": variant, "scores": scores, "evidence_refs": evidence,
                            "weighted_score": round(sum(scores[k] * weights[k] for k in CRITERIA), 4)})
    if len(results) != len(variants): warnings.append("one or more variants lack a complete evidence-backed score")
    ranking = sorted(results, key=lambda x: (-x["weighted_score"], x["variant_id"]))
    if len(ranking) > 1 and ranking[0]["weighted_score"] == ranking[1]["weighted_score"]:
        warnings.append("top-ranked variants are tied; human deliberation is required")
    decision = data.get("decision", {})
    if not isinstance(decision, dict): errors.append("decision must be an object"); decision = {}
    selected = decision.get("selected_variant_id")
    if selected is not None and selected not in variants: errors.append("selected_variant_id must match a submitted variant")
    checks = decision.get("validation_checks", {})
    if not isinstance(checks, dict): errors.append("decision.validation_checks must be an object"); checks = {}
    for key in ("scoring_method_approved", "evidence_reviewed", "weights_approved", "ranking_discussed"):
        if checks.get(key) not in {"pass", "revise", "not_assessed"}:
            errors.append(f"decision.validation_checks.{key} must be pass, revise or not_assessed")
    ready = not errors and len(results) == len(variants) and all(checks.get(k) == "pass" for k in
             ("scoring_method_approved", "evidence_reviewed", "weights_approved", "ranking_discussed"))
    approved = (decision.get("approved") is True and selected in variants
                and decision.get("approved_by") in team and _text(decision.get("decision_ref")))
    status = "NEEDS_INPUT" if errors else "APPROVED" if ready and approved else "READY_FOR_REVIEW" if ready else "IN_DEVELOPMENT"
    if not selected: warnings.append("no final concept selected")
    output = {"item_id": ITEM_ID, "project_id": data.get("project_id"), "work_title": data.get("work_title"),
              "concept_variants_id": data.get("concept_variants_id"), "criterion_scale": {"min": 1, "max": 5},
              "weights": weights, "variant_results": results, "ranking": ranking,
              "decision": decision, "status": status, "errors": errors, "warnings": warnings}
    output["evaluation_sha256"] = hashlib.sha256(json.dumps(output, ensure_ascii=False, sort_keys=True,
                 separators=(",", ":")).encode()).hexdigest()
    return output

def compile_dossier(data: dict[str, Any]) -> dict[str, Any]:
    return evaluate_concepts(data)
