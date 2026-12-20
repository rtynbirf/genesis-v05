#!/usr/bin/env python3
"""GEN-PROD-061: evidence-linked comparison of concept alternatives."""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

CRITERIA = ("originality", "expressiveness", "feasibility", "potential")
REQUIRED_EVIDENCE_KIND = {
    "originality": "COMPARATOR",
    "expressiveness": "CREATIVE_MATERIAL",
    "feasibility": "PRODUCTION_CONTEXT",
    "potential": "AUDIENCE_CONTEXT",
}
EVIDENCE_KINDS = frozenset({"COMPARATOR", "CREATIVE_MATERIAL", "PRODUCTION_CONTEXT", "AUDIENCE_CONTEXT", "OTHER"})
EVIDENCE_STATUSES = frozenset({"OBSERVED", "INFERRED", "ASSUMED", "UNKNOWN", "SYNTHETIC"})
CONFIDENCE = frozenset({"low", "medium", "high"})
TOP_FIELDS = {"concept_variants_package", "evaluation_brief", "evidence", "assessments", "evaluator", "reviewer"}
PACKAGE_FIELDS = {"item_id", "project_id", "upstream_synopsis_sha256", "source_synopsis_title", "variant_brief", "variant_count", "variants", "comparison_dimensions", "author", "independent_reviewer", "selection_status", "approval_status", "review_gates", "guardrails", "variants_sha256"}
UPSTREAM_BRIEF_FIELDS = {"creative_goal", "non_negotiable_elements", "permitted_change_space", "target_audience", "format", "constraints", "variant_count_rationale"}
BRIEF_FIELDS = {"target_audience", "format", "production_constraints", "resource_envelope", "evaluation_horizon", "weights"}
EVIDENCE_FIELDS = {"evidence_id", "kind", "source", "description", "status", "limitations"}
ASSESSMENT_FIELDS = {"variant_id", "criteria", "strengths", "weaknesses", "risks", "unresolved_questions", "tradeoffs"}
RATING_FIELDS = {"score", "rationale", "evidence_refs", "confidence", "limitations"}
VARIANT_FIELDS = {"variant_id", "working_title", "core_premise", "central_idea", "theme_expression", "protagonist", "protagonist_goal", "opposing_force", "central_conflict", "world_and_setting", "distinctive_mechanism", "emotional_promise", "visual_promise", "logline", "story_direction", "ending_direction", "tradeoffs", "departure_from_source"}

def _text(value):
    return isinstance(value, str) and bool(value.strip())

def _canonical_sha(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()

def validate_concept_evaluation(data):
    findings = []
    def add(code, path, message):
        findings.append({"code": code, "path": path, "message": message})
    if not isinstance(data, dict):
        return [{"code": "INPUT_TYPE", "path": "$", "message": "Input must be an object."}]
    if set(data) != TOP_FIELDS:
        add("INPUT_FIELDS", "$", f"Expected exactly: {sorted(TOP_FIELDS)}.")
    package = data.get("concept_variants_package")
    variants = []
    if not isinstance(package, dict):
        add("UPSTREAM_TYPE", "$.concept_variants_package", "GEN-PROD-060 package must be an object.")
    else:
        if set(package) != PACKAGE_FIELDS:
            add("UPSTREAM_FIELDS", "$.concept_variants_package", "Package must match the complete GEN-PROD-060 output contract.")
        upstream_brief = package.get("variant_brief")
        if not isinstance(upstream_brief, dict) or set(upstream_brief) != UPSTREAM_BRIEF_FIELDS:
            add("UPSTREAM_BRIEF", "$.concept_variants_package.variant_brief", "Upstream brief must match the GEN-PROD-060 contract.")
        else:
            for field in UPSTREAM_BRIEF_FIELDS:
                if not _text(upstream_brief.get(field)):
                    add("UPSTREAM_BRIEF_REQUIRED", "$.concept_variants_package.variant_brief." + field, "Upstream brief fields must be non-empty.")
        for field in ("project_id", "upstream_synopsis_sha256", "source_synopsis_title", "author", "independent_reviewer"):
            if not _text(package.get(field)):
                add("UPSTREAM_REQUIRED", "$.concept_variants_package." + field, "Upstream package field must be non-empty.")
        if _text(package.get("author")) and _text(package.get("independent_reviewer")) and package["author"].strip() == package["independent_reviewer"].strip():
            add("UPSTREAM_REVIEWER", "$.concept_variants_package.independent_reviewer", "Upstream author and independent reviewer must differ.")
        for field in ("comparison_dimensions", "review_gates", "guardrails"):
            values = package.get(field)
            if not isinstance(values, list) or not values or not all(_text(x) for x in values):
                add("UPSTREAM_LIST", "$.concept_variants_package." + field, "Upstream package list must contain non-empty entries.")
        if package.get("item_id") != "GEN-PROD-060":
            add("UPSTREAM_ID", "$.concept_variants_package.item_id", "Expected GEN-PROD-060.")
        if package.get("selection_status") != "NOT_SELECTED" or package.get("approval_status") != "NOT_APPROVED":
            add("UPSTREAM_STATE", "$.concept_variants_package", "Input must preserve unselected, unapproved alternatives.")
        declared = package.get("variants_sha256")
        if not isinstance(declared, str) or not re.fullmatch(r"[0-9a-f]{64}", declared):
            add("UPSTREAM_HASH_FORMAT", "$.concept_variants_package.variants_sha256", "A lowercase SHA-256 digest is required.")
        else:
            unhashed = dict(package)
            unhashed.pop("variants_sha256", None)
            if _canonical_sha(unhashed) != declared:
                add("UPSTREAM_HASH_MISMATCH", "$.concept_variants_package.variants_sha256", "GEN-PROD-060 package digest does not match its content.")
        variants = package.get("variants")
        if not isinstance(variants, list) or len(variants) < 3:
            add("VARIANTS_REQUIRED", "$.concept_variants_package.variants", "At least three concept alternatives are required.")
            variants = []
        if package.get("variant_count") != len(variants):
            add("VARIANT_COUNT", "$.concept_variants_package.variant_count", "variant_count must match the variants array.")
        ids = []
        for i, variant in enumerate(variants):
            vpath = "$.concept_variants_package.variants[" + str(i) + "]"
            if not isinstance(variant, dict) or set(variant) != VARIANT_FIELDS:
                add("VARIANT_FIELDS", vpath, "Upstream variant must contain the complete GEN-PROD-060 contract.")
                continue
            if not _text(variant.get("variant_id")):
                add("VARIANT_ID", vpath + ".variant_id", "Each variant needs a non-empty ID.")
            else:
                ids.append(variant["variant_id"])
            for field in VARIANT_FIELDS - {"variant_id"}:
                if not _text(variant.get(field)):
                    add("VARIANT_TEXT", vpath + "." + field, "Every concept field must be non-empty.")
        if len(ids) != len(set(ids)):
            add("VARIANT_ID_DUPLICATE", "$.concept_variants_package.variants", "Variant IDs must be unique.")
    brief = data.get("evaluation_brief")
    if not isinstance(brief, dict) or set(brief) != BRIEF_FIELDS:
        add("BRIEF_FIELDS", "$.evaluation_brief", f"Expected exactly: {sorted(BRIEF_FIELDS)}.")
        brief = {}
    for key in BRIEF_FIELDS - {"weights"}:
        if not _text(brief.get(key)):
            add("BRIEF_REQUIRED", f"$.evaluation_brief.{key}", "A non-empty evaluation context is required.")
    weights = brief.get("weights")
    if not isinstance(weights, dict) or set(weights) != set(CRITERIA):
        add("WEIGHTS_FIELDS", "$.evaluation_brief.weights", f"Weights must contain exactly: {list(CRITERIA)}.")
        weights = {}
    else:
        valid_weights = all(isinstance(weights[k], (int, float)) and not isinstance(weights[k], bool) and weights[k] > 0 for k in CRITERIA)
        if not valid_weights or abs(sum(weights.values()) - 100.0) > 1e-8:
            add("WEIGHTS_TOTAL", "$.evaluation_brief.weights", "Each weight must be positive and all four weights must sum to 100.")
    evidence = data.get("evidence")
    evidence_map = {}
    if not isinstance(evidence, list) or not evidence:
        add("EVIDENCE_REQUIRED", "$.evidence", "At least one evidence record is required.")
        evidence = []
    for i, item in enumerate(evidence):
        path = f"$.evidence[{i}]"
        if not isinstance(item, dict) or set(item) != EVIDENCE_FIELDS:
            add("EVIDENCE_FIELDS", path, f"Evidence record must contain exactly: {sorted(EVIDENCE_FIELDS)}.")
            continue
        eid = item.get("evidence_id")
        if not _text(eid):
            add("EVIDENCE_ID", path + ".evidence_id", "Evidence ID must be non-empty.")
            continue
        if eid in evidence_map:
            add("EVIDENCE_ID_DUPLICATE", path + ".evidence_id", "Evidence IDs must be unique.")
            continue
        evidence_map[eid] = item
        if not isinstance(item.get("kind"), str) or item.get("kind") not in EVIDENCE_KINDS:
            add("EVIDENCE_KIND", path + ".kind", "Unknown evidence kind.")
        if not isinstance(item.get("status"), str) or item.get("status") not in EVIDENCE_STATUSES:
            add("EVIDENCE_STATUS", path + ".status", "Unknown evidence status.")
        for field in ("source", "description"):
            if not _text(item.get(field)):
                add("EVIDENCE_TEXT", path + "." + field, f"{field} must be non-empty.")
        if not isinstance(item.get("limitations"), list) or not item["limitations"] or not all(_text(x) for x in item["limitations"]):
            add("EVIDENCE_LIMITATIONS", path + ".limitations", "Evidence limitations must be explicitly recorded.")
    assessments = data.get("assessments")
    if not isinstance(assessments, list) or len(assessments) != len(variants):
        add("ASSESSMENT_COVERAGE", "$.assessments", "Exactly one assessment is required for every input variant.")
        assessments = assessments if isinstance(assessments, list) else []
    variant_ids = {v.get("variant_id") for v in variants if isinstance(v, dict) and _text(v.get("variant_id"))}
    assessment_ids = []
    for i, item in enumerate(assessments):
        path = f"$.assessments[{i}]"
        if not isinstance(item, dict) or set(item) != ASSESSMENT_FIELDS:
            add("ASSESSMENT_FIELDS", path, f"Assessment must contain exactly: {sorted(ASSESSMENT_FIELDS)}.")
            continue
        vid = item.get("variant_id")
        if not _text(vid) or vid not in variant_ids:
            add("ASSESSMENT_VARIANT", path + ".variant_id", "Assessment must reference an input variant.")
        if _text(vid):
            assessment_ids.append(vid)
        criteria = item.get("criteria")
        if not isinstance(criteria, dict) or set(criteria) != set(CRITERIA):
            add("CRITERIA_FIELDS", path + ".criteria", f"Exactly these criteria are required: {list(CRITERIA)}.")
            criteria = {}
        for criterion in CRITERIA:
            rating = criteria.get(criterion)
            rpath = path + ".criteria." + criterion
            if not isinstance(rating, dict) or set(rating) != RATING_FIELDS:
                add("RATING_FIELDS", rpath, f"Rating must contain exactly: {sorted(RATING_FIELDS)}.")
                continue
            score = rating.get("score")
            if not isinstance(score, int) or isinstance(score, bool) or not 0 <= score <= 5:
                add("SCORE_RANGE", rpath + ".score", "Score must be an integer from 0 to 5.")
            if not _text(rating.get("rationale")):
                add("RATIONALE_REQUIRED", rpath + ".rationale", "A reasoned explanation is required.")
            if not isinstance(rating.get("confidence"), str) or rating.get("confidence") not in CONFIDENCE:
                add("CONFIDENCE_INVALID", rpath + ".confidence", "Confidence must be low, medium, or high.")
            refs = rating.get("evidence_refs")
            if not isinstance(refs, list) or not refs:
                add("RATING_EVIDENCE_REQUIRED", rpath + ".evidence_refs", "Every score needs at least one evidence reference.")
                refs = []
            resolved = []
            for j, ref in enumerate(refs):
                if not isinstance(ref, str) or ref not in evidence_map:
                    add("EVIDENCE_DANGLING", f"{rpath}.evidence_refs[{j}]", f"Unknown evidence ID: {ref!r}.")
                else:
                    resolved.append(evidence_map[ref])
            required_kind = REQUIRED_EVIDENCE_KIND[criterion]
            if resolved and not any(x.get("kind") == required_kind for x in resolved):
                add("CRITERION_EVIDENCE_KIND", rpath + ".evidence_refs", f"{criterion} requires at least one {required_kind} evidence record.")
            limits = rating.get("limitations")
            if not isinstance(limits, list) or not limits or not all(_text(x) for x in limits):
                add("RATING_LIMITATIONS", rpath + ".limitations", "Every rating must state its limitations.")
        for field in ("strengths", "weaknesses", "risks", "unresolved_questions", "tradeoffs"):
            values = item.get(field)
            if not isinstance(values, list) or not values or not all(_text(x) for x in values):
                add("ASSESSMENT_NOTES", path + "." + field, f"{field} must contain at least one explicit item.")
    if len(assessment_ids) != len(set(assessment_ids)):
        add("ASSESSMENT_DUPLICATE", "$.assessments", "A variant may be assessed only once.")
    if set(assessment_ids) != variant_ids:
        add("ASSESSMENT_SET", "$.assessments", "Assessment IDs must match the input variant IDs exactly.")
    if not _text(data.get("evaluator")) or not _text(data.get("reviewer")):
        add("EVALUATOR_REQUIRED", "$", "Evaluator and reviewer are required.")
    elif data["evaluator"].strip() == data["reviewer"].strip():
        add("REVIEWER_INDEPENDENCE", "$.reviewer", "Evaluator and independent reviewer must differ.")
    return findings

def compile_concept_evaluation(data):
    findings = validate_concept_evaluation(data)
    if findings:
        raise ValueError(json.dumps(findings, ensure_ascii=False, sort_keys=True))
    brief = data["evaluation_brief"]
    weights = brief["weights"]
    evidence_map = {x["evidence_id"]: x for x in data["evidence"]}
    rows = []
    for item in sorted(data["assessments"], key=lambda x: x["variant_id"]):
        criterion_rows = {}
        weighted = 0.0
        for criterion in CRITERIA:
            rating = item["criteria"][criterion]
            contribution = rating["score"] * weights[criterion] / 5.0
            weighted += contribution
            criterion_rows[criterion] = {
                "score_0_to_5": rating["score"],
                "weight_percent": weights[criterion],
                "weighted_points": round(contribution, 2),
                "rationale": rating["rationale"],
                "evidence_refs": list(rating["evidence_refs"]),
                "confidence": rating["confidence"],
                "limitations": list(rating["limitations"]),
            }
        rows.append({
            "variant_id": item["variant_id"],
            "criteria": criterion_rows,
            "weighted_score_0_to_100": round(weighted, 2),
            "strengths": list(item["strengths"]),
            "weaknesses": list(item["weaknesses"]),
            "risks": list(item["risks"]),
            "unresolved_questions": list(item["unresolved_questions"]),
            "tradeoffs": list(item["tradeoffs"]),
        })
    result = {
        "item_id": "GEN-PROD-061",
        "source_title": "Сравнение концепций по оригинальности, выразительности, реализуемости и потенциалу.",
        "upstream_item_id": "GEN-PROD-060",
        "upstream_variants_sha256": data["concept_variants_package"]["variants_sha256"],
        "evaluation_brief": brief,
        "rubric": {
            "scale": "0–5, evaluator-assigned; not a probability or objective truth",
            "anchors": {
                "0": "No usable support, or material contradiction.",
                "1": "Weak support; major gaps or severe tradeoffs.",
                "2": "Limited support; important unresolved weaknesses.",
                "3": "Adequate within the declared scope; material caveats remain.",
                "4": "Strong support within the declared scope; manageable caveats remain.",
                "5": "Exceptional relative to the declared comparison set; not a claim of universal superiority.",
            },
            "criteria": list(CRITERIA),
            "weights_percent": dict(weights),
        },
        "comparison_rows": rows,
        "evidence_register": [
            {"evidence_id": x["evidence_id"], "kind": x["kind"], "source": x["source"], "status": x["status"], "limitations": list(x["limitations"])}
            for x in sorted(data["evidence"], key=lambda x: x["evidence_id"])
        ],
        "evaluator": data["evaluator"],
        "independent_reviewer": data["reviewer"],
        "decision_support_only": True,
        "selection_status": "NOT_SELECTED",
        "approval_status": "NOT_APPROVED",
        "review_status": "DRAFT_FOR_INDEPENDENT_REVIEW",
        "guardrails": [
            "Scores summarize evaluator judgments against this brief and comparator set; they do not prove originality, audience success, artistic quality, or production feasibility.",
            "Originality is scoped to the supplied comparators; absence of a match in a limited sample is not proof of global uniqueness.",
            "Expressiveness and potential are provisional concept-stage judgments, not audience-test results.",
            "Feasibility is conditional on the supplied production context; missing budget, schedule, rights, or technical facts remain UNKNOWN.",
            "No ranking, winner, approval, or canonical concept is selected automatically.",
            "Evidence status is recorded as supplied; this compiler does not independently verify external sources.",
        ],
        "human_decision_questions": [
            "Which differences are meaningful dramatic differences rather than surface changes?",
            "What comparator set and search scope would be sufficient for the originality decision?",
            "Which expressive promises are demonstrated by the concept, and which remain untested?",
            "Which feasibility assumptions require production, rights, technical, or budget owners?",
            "What evidence would change the current evaluation?",
        ],
    }
    result["evaluation_sha256"] = _canonical_sha(result)
    return result

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args(argv)
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        output = json.dumps(compile_concept_evaluation(data), ensure_ascii=False, indent=2) + "\n"
        if args.output:
            args.output.write_text(output, encoding="utf-8")
        else:
            sys.stdout.write(output)
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("GEN-PROD-061 ERROR:", exc, file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
