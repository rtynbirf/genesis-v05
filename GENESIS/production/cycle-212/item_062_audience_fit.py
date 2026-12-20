#!/usr/bin/env python3
"""GEN-PROD-062: compare each concept variant with the declared audience profile."""
from __future__ import annotations
import argparse, hashlib, json, re, sys
from pathlib import Path

ITEM_ID = "GEN-PROD-062"
CRITERIA = ("needs_alignment", "interests_alignment", "viewing_context_fit",
            "accessibility_fit", "prior_knowledge_fit", "representation_and_inclusion")
PROFILE_FIELDS = {"name", "needs", "interests", "viewing_context", "accessibility_needs", "prior_knowledge"}
PACKAGE_FIELDS = {"item_id", "project_id", "upstream_synopsis_sha256", "source_synopsis_title", "variant_brief",
                  "variant_count", "variants", "comparison_dimensions", "author", "independent_reviewer",
                  "selection_status", "approval_status", "review_gates", "guardrails", "variants_sha256"}
VARIANT_FIELDS = {"variant_id", "working_title", "core_premise", "central_idea", "theme_expression", "protagonist",
                  "protagonist_goal", "opposing_force", "central_conflict", "world_and_setting", "distinctive_mechanism",
                  "emotional_promise", "visual_promise", "logline", "story_direction", "ending_direction",
                  "tradeoffs", "departure_from_source"}
BRIEF_FIELDS = {"creative_goal", "non_negotiable_elements", "permitted_change_space", "target_audience",
                "format", "constraints", "variant_count_rationale"}
EVIDENCE_FIELDS = {"evidence_id", "kind", "source", "description", "status", "limitations"}
EVIDENCE_KINDS = {"AUDIENCE_PROFILE", "CONCEPT_MATERIAL", "ACCESSIBILITY_REVIEW", "REPRESENTATION_REVIEW", "RESEARCH", "OTHER"}
EVIDENCE_STATUSES = {"OBSERVED", "INFERRED", "ASSUMED", "UNKNOWN", "SYNTHETIC"}
RATING_FIELDS = {"score", "rationale", "evidence_refs", "confidence", "limitations"}
ASSESSMENT_FIELDS = {"variant_id", "segment_key", "segment_name", "criteria", "risks", "recommendations", "adaptations", "unresolved_questions"}
REQUIRED_KINDS = {
    "needs_alignment": {"AUDIENCE_PROFILE", "CONCEPT_MATERIAL"},
    "interests_alignment": {"AUDIENCE_PROFILE", "CONCEPT_MATERIAL"},
    "viewing_context_fit": {"AUDIENCE_PROFILE", "CONCEPT_MATERIAL"},
    "accessibility_fit": {"AUDIENCE_PROFILE", "ACCESSIBILITY_REVIEW"},
    "prior_knowledge_fit": {"AUDIENCE_PROFILE", "CONCEPT_MATERIAL"},
    "representation_and_inclusion": {"AUDIENCE_PROFILE", "REPRESENTATION_REVIEW"},
}
CONFIDENCE = {"low", "medium", "high"}
TOP_FIELDS = {"concept_variants_package", "audience_decision", "evidence", "assessments", "evaluator", "reviewer"}

def _text(value):
    return isinstance(value, str) and bool(value.strip())

def _sha(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()

def _profile_segments(decision, add):
    segments = []
    if not isinstance(decision, dict):
        add("AUDIENCE_DECISION_TYPE", "$.audience_decision", "GEN-PROD-003 Audience Decision Record is required.")
        return segments
    if decision.get("item_id") != "GEN-PROD-003":
        add("AUDIENCE_DECISION_ID", "$.audience_decision.item_id", "Expected GEN-PROD-003.")
    status = decision.get("status")
    if not isinstance(status,str) or status not in {"READY_FOR_APPROVAL", "LOCKED"}:
        add("AUDIENCE_DECISION_STATE", "$.audience_decision.status", "Audience profile must be READY_FOR_APPROVAL or LOCKED.")
    if decision.get("requires_human_approval") is not True:
        add("AUDIENCE_HUMAN_GATE", "$.audience_decision.requires_human_approval", "Audience approval remains a human gate.")
    confidence = decision.get("confidence")
    if not isinstance(confidence, (int, float)) or isinstance(confidence, bool) or not 0 <= confidence <= 1:
        add("AUDIENCE_CONFIDENCE", "$.audience_decision.confidence", "Audience profile confidence must be between 0 and 1.")
    if not _text(decision.get("audience_rationale")):
        add("AUDIENCE_RATIONALE", "$.audience_decision.audience_rationale", "Audience rationale is required.")
    if decision.get("required_followups") not in ([], None):
        add("AUDIENCE_FOLLOWUPS", "$.audience_decision.required_followups", "Resolve required follow-ups before fit assessment.")
    if decision.get("warnings") not in ([], None):
        add("AUDIENCE_WARNINGS", "$.audience_decision.warnings", "Resolve audience-profile warnings before fit assessment.")
    primary = decision.get("primary_audience")
    profiles = []
    if not isinstance(primary, dict):
        add("PRIMARY_AUDIENCE", "$.audience_decision.primary_audience", "Exactly one primary audience profile is required.")
    else:
        profiles.append(("PRIMARY", primary))
    secondary = decision.get("secondary_audiences")
    if not isinstance(secondary, list):
        add("SECONDARY_AUDIENCES", "$.audience_decision.secondary_audiences", "Secondary audiences must be a list.")
        secondary = []
    for i, profile in enumerate(secondary):
        if not isinstance(profile, dict):
            add("SECONDARY_PROFILE", "$.audience_decision.secondary_audiences[" + str(i) + "]", "Secondary profile must be an object.")
        else:
            profiles.append(("SECONDARY-" + str(i + 1).zfill(3), profile))
    names = set()
    for key, profile in profiles:
        if set(profile) - (PROFILE_FIELDS | {"description"}):
            add("PROFILE_FIELDS", "$.audience_decision." + key, "Audience profile contains unsupported fields.")
        for field in PROFILE_FIELDS:
            if field == "name":
                if not _text(profile.get(field)):
                    add("PROFILE_NAME", "$.audience_decision." + key + ".name", "Segment name is required.")
            else:
                value = profile.get(field)
                if not isinstance(value, list) or not value or not all(_text(x) for x in value):
                    add("PROFILE_DIMENSION", "$.audience_decision." + key + "." + field, "Each audience dimension must be an explicit non-empty list.")
        name = profile.get("name")
        if _text(name):
            folded = name.strip().casefold()
            if folded in names:
                add("PROFILE_NAME_DUPLICATE", "$.audience_decision", "Audience segment names must be unique.")
            names.add(folded)
    if status == "LOCKED":
        decision_record = decision.get("decision")
        if not isinstance(decision_record, dict) or decision_record.get("status") != "APPROVED" or not _text(decision_record.get("approved_by")) or not _text(decision_record.get("approved_at")):
            add("AUDIENCE_LOCK_PROOF", "$.audience_decision.decision", "LOCKED requires APPROVED, approved_by and approved_at.")
    elif decision.get("decision") is not None:
        add("AUDIENCE_PREMATURE_APPROVAL", "$.audience_decision.decision", "A non-LOCKED profile cannot carry an approval decision.")
    return profiles

def _validate_segments(decision, add):
    # Separate wrapper: _profile_segments returns the normalized primary/secondary key map.
    if not isinstance(decision, dict):
        return []
    profiles = []
    primary = decision.get("primary_audience")
    if isinstance(primary, dict):
        profiles.append(("PRIMARY", primary))
    secondary = decision.get("secondary_audiences", [])
    if isinstance(secondary, list):
        profiles.extend(("SECONDARY-" + str(i + 1).zfill(3), p) for i, p in enumerate(secondary) if isinstance(p, dict))
    return profiles

def validate_audience_fit(data):
    findings = []
    def add(code, path, message):
        findings.append({"code": code, "path": path, "message": message})
    if not isinstance(data, dict):
        return [{"code": "INPUT_TYPE", "path": "$", "message": "Input must be an object."}]
    if set(data) != TOP_FIELDS:
        add("INPUT_FIELDS", "$", "Input must contain exactly the declared six fields.")
    package = data.get("concept_variants_package")
    variants = []
    if not isinstance(package, dict):
        add("UPSTREAM_PACKAGE", "$.concept_variants_package", "GEN-PROD-060 package is required.")
    else:
        if set(package) != PACKAGE_FIELDS:
            add("UPSTREAM_FIELDS", "$.concept_variants_package", "Expected the complete GEN-PROD-060 output contract.")
        if package.get("item_id") != "GEN-PROD-060":
            add("UPSTREAM_ID", "$.concept_variants_package.item_id", "Expected GEN-PROD-060.")
        if not _text(package.get("project_id")):
            add("UPSTREAM_PROJECT", "$.concept_variants_package.project_id", "A project ID is required.")
        if package.get("selection_status") != "NOT_SELECTED" or package.get("approval_status") != "NOT_APPROVED":
            add("UPSTREAM_STATE", "$.concept_variants_package", "Concept alternatives must remain unselected and unapproved.")
        digest = package.get("variants_sha256")
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            add("UPSTREAM_HASH_FORMAT", "$.concept_variants_package.variants_sha256", "A lowercase SHA-256 digest is required.")
        else:
            unhashed = dict(package); unhashed.pop("variants_sha256", None)
            if _sha(unhashed) != digest:
                add("UPSTREAM_HASH_MISMATCH", "$.concept_variants_package.variants_sha256", "GEN-PROD-060 package digest mismatch.")
        brief = package.get("variant_brief")
        if not isinstance(brief, dict) or set(brief) != BRIEF_FIELDS or not all(_text(brief.get(k)) for k in BRIEF_FIELDS):
            add("UPSTREAM_BRIEF", "$.concept_variants_package.variant_brief", "A complete GEN-PROD-060 variant brief is required.")
        variants = package.get("variants")
        if not isinstance(variants, list) or len(variants) < 3:
            add("VARIANTS_REQUIRED", "$.concept_variants_package.variants", "At least three concept variants are required.")
            variants = []
        if package.get("variant_count") != len(variants):
            add("VARIANT_COUNT", "$.concept_variants_package.variant_count", "variant_count must match the variants array.")
        ids = []
        for i, variant in enumerate(variants):
            path = "$.concept_variants_package.variants[" + str(i) + "]"
            if not isinstance(variant, dict) or set(variant) != VARIANT_FIELDS:
                add("VARIANT_FIELDS", path, "Each variant must satisfy the complete GEN-PROD-060 schema.")
                continue
            if not _text(variant.get("variant_id")):
                add("VARIANT_ID", path + ".variant_id", "Variant ID is required.")
            else:
                ids.append(variant["variant_id"])
            for field in VARIANT_FIELDS - {"variant_id"}:
                if not _text(variant.get(field)):
                    add("VARIANT_TEXT", path + "." + field, "Concept field must be non-empty.")
        if len(ids) != len(set(ids)):
            add("VARIANT_ID_DUPLICATE", "$.concept_variants_package.variants", "Variant IDs must be unique.")
    decision = data.get("audience_decision")
    segments = _profile_segments(decision, add)
    segments = _validate_segments(decision, add)
    segment_keys = {key for key, _ in segments}
    variant_ids = {v.get("variant_id") for v in variants if isinstance(v, dict) and _text(v.get("variant_id"))}
    evidence = data.get("evidence")
    evidence_map = {}
    if not isinstance(evidence, list) or not evidence:
        add("EVIDENCE_REQUIRED", "$.evidence", "Evidence register must not be empty.")
        evidence = []
    for i, item in enumerate(evidence):
        path = "$.evidence[" + str(i) + "]"
        if not isinstance(item, dict) or set(item) != EVIDENCE_FIELDS:
            add("EVIDENCE_FIELDS", path, "Evidence record must match the declared schema.")
            continue
        eid = item.get("evidence_id")
        if not _text(eid):
            add("EVIDENCE_ID", path + ".evidence_id", "Evidence ID is required.")
            continue
        if eid in evidence_map:
            add("EVIDENCE_DUPLICATE", path + ".evidence_id", "Evidence IDs must be unique.")
            continue
        evidence_map[eid] = item
        if item.get("kind") not in EVIDENCE_KINDS:
            add("EVIDENCE_KIND", path + ".kind", "Unknown evidence kind.")
        if item.get("status") not in EVIDENCE_STATUSES:
            add("EVIDENCE_STATUS", path + ".status", "Unknown evidence status.")
        for field in ("source", "description"):
            if not _text(item.get(field)):
                add("EVIDENCE_TEXT", path + "." + field, field + " is required.")
        if not isinstance(item.get("limitations"), list) or not item["limitations"] or not all(_text(x) for x in item["limitations"]):
            add("EVIDENCE_LIMITATIONS", path + ".limitations", "Evidence limitations are required.")
    assessments = data.get("assessments")
    expected_pairs = {(v, s) for v in variant_ids for s in segment_keys}
    if not isinstance(assessments, list) or len(assessments) != len(expected_pairs):
        add("ASSESSMENT_COVERAGE", "$.assessments", "Exactly one assessment is required for every variant × audience-segment pair.")
        assessments = assessments if isinstance(assessments, list) else []
    pairs = []
    for i, item in enumerate(assessments):
        path = "$.assessments[" + str(i) + "]"
        if not isinstance(item, dict) or set(item) != ASSESSMENT_FIELDS:
            add("ASSESSMENT_FIELDS", path, "Assessment must match the declared schema.")
            continue
        vid, skey, sname = item.get("variant_id"), item.get("segment_key"), item.get("segment_name")
        if not isinstance(vid,str) or vid not in variant_ids:
            add("ASSESSMENT_VARIANT", path + ".variant_id", "Unknown concept variant.")
        if not isinstance(skey,str) or skey not in segment_keys:
            add("ASSESSMENT_SEGMENT", path + ".segment_key", "Unknown audience segment key.")
        elif not _text(sname) or sname != next((p.get("name") for k,p in segments if k == skey), None):
            add("ASSESSMENT_SEGMENT_NAME", path + ".segment_name", "Segment name must match the linked audience profile.")
        if isinstance(vid,str) and isinstance(skey,str):
            pairs.append((vid, skey))
        criteria = item.get("criteria")
        if not isinstance(criteria, dict) or set(criteria) != set(CRITERIA):
            add("CRITERIA_FIELDS", path + ".criteria", "All six audience-fit dimensions are required.")
            criteria = {}
        for criterion in CRITERIA:
            rating = criteria.get(criterion); rpath = path + ".criteria." + criterion
            if not isinstance(rating, dict) or set(rating) != RATING_FIELDS:
                add("RATING_FIELDS", rpath, "Rating must contain score, rationale, evidence_refs, confidence and limitations.")
                continue
            score = rating.get("score")
            if not isinstance(score, int) or isinstance(score, bool) or not 0 <= score <= 5:
                add("SCORE_RANGE", rpath + ".score", "Score must be an integer from 0 to 5.")
            if not _text(rating.get("rationale")):
                add("RATIONALE_REQUIRED", rpath + ".rationale", "Rationale is required.")
            if not isinstance(rating.get("confidence"),str) or rating.get("confidence") not in CONFIDENCE:
                add("CONFIDENCE_INVALID", rpath + ".confidence", "Confidence must be low, medium or high.")
            refs = rating.get("evidence_refs")
            if not isinstance(refs, list) or not refs:
                add("RATING_EVIDENCE", rpath + ".evidence_refs", "Each score needs evidence references.")
                refs = []
            resolved = []
            for j, ref in enumerate(refs):
                if not isinstance(ref, str) or ref not in evidence_map:
                    add("EVIDENCE_DANGLING", rpath + ".evidence_refs[" + str(j) + "]", "Evidence reference does not resolve.")
                else:
                    resolved.append(evidence_map[ref])
            kinds = {x.get("kind") for x in resolved}
            if not REQUIRED_KINDS[criterion].issubset(kinds):
                add("EVIDENCE_KIND_REQUIRED", rpath + ".evidence_refs", "Dimension requires evidence kinds: " + ", ".join(sorted(REQUIRED_KINDS[criterion])) + ".")
            limits = rating.get("limitations")
            if not isinstance(limits, list) or not limits or not all(_text(x) for x in limits):
                add("RATING_LIMITATIONS", rpath + ".limitations", "Limitations must be explicit.")
        for field in ("risks", "recommendations", "adaptations", "unresolved_questions"):
            values = item.get(field)
            if not isinstance(values, list) or not values or not all(_text(x) for x in values):
                add("ASSESSMENT_NOTES", path + "." + field, field + " must contain at least one explicit item.")
    if len(pairs) != len(set(pairs)):
        add("ASSESSMENT_DUPLICATE", "$.assessments", "Duplicate variant × audience-segment pair.")
    if set(pairs) != expected_pairs:
        add("ASSESSMENT_SET", "$.assessments", "Assessment pairs must exactly cover the input matrix.")
    if not _text(data.get("evaluator")) or not _text(data.get("reviewer")):
        add("REVIEWERS_REQUIRED", "$", "Evaluator and reviewer are required.")
    elif data["evaluator"].strip() == data["reviewer"].strip():
        add("REVIEWER_INDEPENDENCE", "$.reviewer", "Evaluator and independent reviewer must differ.")
    return findings

def compile_audience_fit(data):
    findings = validate_audience_fit(data)
    if findings:
        raise ValueError(json.dumps(findings, ensure_ascii=False, sort_keys=True))
    decision = data["audience_decision"]
    segments = _validate_segments(decision, lambda *args: None)
    profile_state = decision["status"]
    rows = []
    for item in sorted(data["assessments"], key=lambda x: (x["variant_id"], x["segment_key"])):
        dimensions = {}
        total = 0
        for criterion in CRITERIA:
            rating = item["criteria"][criterion]
            total += rating["score"]
            dimensions[criterion] = {"score_0_to_5": rating["score"], "rationale": rating["rationale"],
                "evidence_refs": list(rating["evidence_refs"]), "confidence": rating["confidence"],
                "limitations": list(rating["limitations"])}
        rows.append({"variant_id": item["variant_id"], "segment_key": item["segment_key"],
            "segment_name": item["segment_name"], "dimensions": dimensions,
            "fit_index_0_to_100": round(total / (len(CRITERIA) * 5) * 100, 2),
            "risks": list(item["risks"]), "recommendations": list(item["recommendations"]),
            "adaptations": list(item["adaptations"]), "unresolved_questions": list(item["unresolved_questions"])})
    result = {"item_id": ITEM_ID, "source_title": "Проверка соответствия аудитории.",
        "upstream_concept_item_id": "GEN-PROD-060", "upstream_audience_item_id": "GEN-PROD-003",
        "project_id": data["concept_variants_package"]["project_id"],
        "concept_variants_sha256": data["concept_variants_package"]["variants_sha256"],
        "audience_decision_sha256": _sha(decision), "audience_profile_state": profile_state,
        "segments": [{"segment_key": key, "name": profile["name"]} for key, profile in segments],
        "assessment_rows": rows, "evidence_register": [
            {"evidence_id": x["evidence_id"], "kind": x["kind"], "source": x["source"],
             "status": x["status"], "limitations": list(x["limitations"])}
            for x in sorted(data["evidence"], key=lambda x: x["evidence_id"])],
        "evaluator": data["evaluator"], "independent_reviewer": data["reviewer"],
        "assessment_status": "PROVISIONAL_AUDIENCE_PROFILE" if profile_state == "READY_FOR_APPROVAL" else "DRAFT_FOR_INDEPENDENT_REVIEW",
        "selection_status": "NOT_SELECTED", "approval_status": "NOT_APPROVED",
        "requires_human_approval": True, "decision_support_only": True,
        "guardrails": [
            "The fit index is an arithmetic summary of evaluator-supplied scores, not an audience success prediction or automatic pass.",
            "Audience age classification remains the separate responsibility of GEN-PROD-004; this item does not infer age suitability.",
            "No survey, test screening, demographic inference or external evidence verification is performed by this compiler.",
            "Accessibility and representation findings require qualified human review; synthetic evidence is never treated as real research.",
            "No concept is ranked, selected, approved or promoted to canonical status."
        ],
        "human_review_questions": [
            "Does the concept serve the primary segment's declared needs and interests without flattening secondary segments?",
            "Are accessibility requirements reflected in the concept and later production plan?",
            "Are cultural and representation risks supported by qualified review rather than assumptions?",
            "Which audience assumptions require actual research or a representative test?",
            "What changes would improve fit without damaging the central concept?"
        ]}
    result["audience_fit_sha256"] = _sha(result)
    return result

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args(argv)
    try:
        result = json.dumps(compile_audience_fit(json.loads(args.input.read_text(encoding="utf-8"))), ensure_ascii=False, indent=2) + "\n"
        if args.output: args.output.write_text(result, encoding="utf-8")
        else: sys.stdout.write(result)
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("GEN-PROD-062 ERROR:", exc, file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
