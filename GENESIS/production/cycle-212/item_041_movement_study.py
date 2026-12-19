#!/usr/bin/env python3
"""GEN-PROD-041: compile an evidence-linked movement, behaviour and physicality study."""
from __future__ import annotations
import argparse, hashlib, json, sys
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

ITEM_ID = "GEN-PROD-041"
MOVEMENT_TYPES = {"locomotion", "gesture", "manipulation", "impact", "fall", "flight", "fluid", "plant_growth", "mechanical", "deformation", "other"}
EVIDENCE_LEVELS = {"direct_observation", "measured", "published_analysis", "hypothesis"}
PHASES = {"anticipation", "initiation", "acceleration", "action", "impact", "settling", "recovery", "continuous"}
PROPERTIES = {"trajectory", "timing", "speed", "acceleration", "weight", "balance", "contact", "deformation", "force_direction", "rhythm"}

def req(v: Any, key: str) -> str:
    if not isinstance(v, str) or not v.strip():
        raise ValueError(f"{key}: non-empty string required")
    return v.strip()

def arr(v: Any, key: str) -> list[str]:
    if not isinstance(v, list) or not v or any(not isinstance(x, str) or not x.strip() for x in v):
        raise ValueError(f"{key}: non-empty string array required")
    out = [x.strip() for x in v]
    if len(out) != len(set(out)):
        raise ValueError(f"{key}: duplicate values")
    return out

def compile_movement_study(data: dict) -> dict:
    if not isinstance(data, dict):
        raise ValueError("brief must be an object")
    allowed = {"project_id", "review_completed", "team_member_ids", "creative_context", "subjects", "sources", "studies", "open_questions", "decision"}
    if set(data) - allowed:
        raise ValueError("unknown brief fields")
    project = req(data.get("project_id"), "project_id")
    if not isinstance(data.get("review_completed"), bool):
        raise ValueError("review_completed must be boolean")
    team = set(arr(data.get("team_member_ids"), "team_member_ids"))
    ctx = data.get("creative_context")
    if not isinstance(ctx, dict) or set(ctx) != {"medium", "style_goal", "intended_application", "constraints"}:
        raise ValueError("creative_context fields invalid")
    context = {k: req(ctx[k], k) for k in ("medium", "style_goal", "intended_application")}
    context["constraints"] = arr(ctx["constraints"], "constraints")
    subjects = {}
    for subject in data.get("subjects", []):
        if not isinstance(subject, dict) or set(subject) != {"subject_id", "description", "scale", "material_or_body_type", "movement_goal"}:
            raise ValueError("subject fields invalid")
        sid = req(subject["subject_id"], "subject_id")
        if sid in subjects:
            raise ValueError("duplicate subject_id")
        subjects[sid] = {k: req(subject[k], k) for k in ("description", "scale", "material_or_body_type", "movement_goal")}
    sources = {}
    source_fields = {"source_id", "title", "creator", "url", "source_type", "published_or_recorded_at", "accessed_at", "locator", "rights_status", "reviewer_id"}
    for source in data.get("sources", []):
        if not isinstance(source, dict) or set(source) != source_fields:
            raise ValueError("source fields invalid")
        sid = req(source["source_id"], "source_id")
        if sid in sources:
            raise ValueError("duplicate source_id")
        u = urlsplit(req(source["url"], "url"))
        if u.scheme not in {"http", "https"} or not u.hostname:
            raise ValueError("source URL must be absolute http(s)")
        if source["rights_status"] not in {"cleared", "licensed", "public_domain", "research_only", "unknown", "restricted"}:
            raise ValueError("invalid rights_status")
        if source["reviewer_id"] not in team:
            raise ValueError("reviewer must belong to team")
        sources[sid] = {**source, "title": req(source["title"], "title"), "creator": req(source["creator"], "creator"),
                        "source_type": req(source["source_type"], "source_type"), "locator": req(source["locator"], "locator")}
    studies = {}
    for study in data.get("studies", []):
        fields = {"study_id", "subject_id", "source_id", "movement_type", "evidence_level", "phases", "properties", "observations", "timing_model", "trajectory_model", "physical_principles", "animation_translation", "uncertainties", "reviewer_id", "status"}
        if not isinstance(study, dict) or set(study) != fields:
            raise ValueError("study fields invalid")
        sid = req(study["study_id"], "study_id")
        if sid in studies:
            raise ValueError("duplicate study_id")
        if study["subject_id"] not in subjects or study["source_id"] not in sources:
            raise ValueError("study references unknown subject or source")
        if study["movement_type"] not in MOVEMENT_TYPES or study["evidence_level"] not in EVIDENCE_LEVELS:
            raise ValueError("invalid movement_type or evidence_level")
        if study["status"] not in {"research", "candidate", "approved"}:
            raise ValueError("invalid study status")
        if study["reviewer_id"] not in team:
            raise ValueError("study reviewer must belong to team")
        phases = arr(study["phases"], "phases")
        if set(phases) - PHASES:
            raise ValueError("invalid movement phase")
        props = arr(study["properties"], "properties")
        if set(props) - PROPERTIES:
            raise ValueError("invalid movement property")
        observations = arr(study["observations"], "observations")
        if study["evidence_level"] == "hypothesis" and study["status"] == "approved":
            raise ValueError("hypothesis cannot be approved as observed fact")
        if study["status"] == "approved" and sources[study["source_id"]]["rights_status"] in {"unknown", "restricted"}:
            raise ValueError("approved study requires a source cleared for the intended use")
        studies[sid] = {**study, "phases": phases, "properties": props, "observations": observations,
                        "timing_model": req(study["timing_model"], "timing_model"),
                        "trajectory_model": req(study["trajectory_model"], "trajectory_model"),
                        "physical_principles": arr(study["physical_principles"], "physical_principles"),
                        "animation_translation": req(study["animation_translation"], "animation_translation"),
                        "uncertainties": arr(study["uncertainties"], "uncertainties")}
    questions = data.get("open_questions", [])
    if not isinstance(questions, list) or any(not isinstance(q, str) or not q.strip() for q in questions):
        raise ValueError("open_questions must be a string array")
    gaps = []
    if not data["review_completed"]: gaps.append("review_not_completed")
    if not subjects: gaps.append("subjects_missing")
    if not sources: gaps.append("sources_missing")
    if not studies: gaps.append("studies_missing")
    if any(s["evidence_level"] == "hypothesis" for s in studies.values()): gaps.append("hypotheses_unverified")
    if any(s["status"] != "approved" for s in studies.values()): gaps.append("studies_pending_approval")
    if any(s["rights_status"] in {"unknown", "restricted"} for s in sources.values()): gaps.append("source_rights_unresolved")
    if questions: gaps.append("open_questions")
    status = "NEEDS_INPUT" if gaps else "READY_FOR_APPROVAL"
    decision = data.get("decision")
    approval = None
    if decision is not None:
        if not isinstance(decision, dict) or set(decision) != {"status", "approved_by", "approved_at"} or decision["status"] != "APPROVED" or decision["approved_by"] not in team:
            raise ValueError("invalid human approval decision")
        if status != "READY_FOR_APPROVAL":
            raise ValueError("cannot approve incomplete or unverified movement study")
        approval = decision
        status = "LOCKED"
    payload = {"item_id": ITEM_ID, "project_id": project, "creative_context": context,
               "subjects": subjects, "sources": sources, "studies": studies,
               "open_questions": questions, "gaps": sorted(gaps), "status": status, "approval": approval,
               "summary": {"subjects": len(subjects), "sources": len(sources), "studies": len(studies),
                           "by_movement_type": {k: sum(x["movement_type"] == k for x in studies.values()) for k in sorted(MOVEMENT_TYPES)}}}
    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    payload["movement_study_sha256"] = hashlib.sha256(canonical.encode()).hexdigest()
    payload["limitations"] = ["The compiler structures supplied research; it does not observe motion or authenticate sources.",
                              "Hypotheses remain distinct from measured or directly observed facts.",
                              "No physical simulation, motion capture or animation is performed."]
    return payload

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args()
    try:
        result = compile_movement_study(json.loads(args.input.read_text(encoding="utf-8")))
        rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
        if args.output: args.output.write_text(rendered, encoding="utf-8")
        else: print(rendered, end="")
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
