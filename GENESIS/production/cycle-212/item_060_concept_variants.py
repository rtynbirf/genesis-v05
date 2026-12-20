"""GEN-PROD-060: structure and validate multiple distinct concept variants."""
from __future__ import annotations
import hashlib, json
from typing import Any

ITEM_ID = "GEN-PROD-060"
REQUIRED = ("project_id","work_title","concept_brief_id","central_idea_id","genre",
            "intended_audience","facilitator_id","prepared_on")
DIMENSIONS = ("premise","protagonist","goal","central_conflict","world",
              "dramatic_engine","visual_identity","audience_promise")
CRITERIA = ("variant_distinctness","concept_alignment","dramatic_potential",
            "audience_fit","production_feasibility","differentiator_clarity",
            "research_support")

def _text(v: Any) -> bool:
    return isinstance(v, str) and bool(v.strip())

def compile_variants(data: dict[str, Any]) -> dict[str, Any]:
    errors, warnings = [], []
    if not isinstance(data, dict):
        data = {}; errors.append("input must be an object")
    for key in REQUIRED:
        if not _text(data.get(key)): errors.append(f"{key} is required")
    team = data.get("team_member_ids")
    if not isinstance(team,list) or not team or any(not _text(x) for x in team):
        errors.append("team_member_ids must be a non-empty list"); team=[]
    if data.get("facilitator_id") not in team: errors.append("facilitator_id must belong to team_member_ids")
    variants = data.get("variants")
    if not isinstance(variants,list) or len(variants)<3:
        errors.append("at least three concept variants are required"); variants=[]
    ids=[]
    for i,v in enumerate(variants):
        if not isinstance(v,dict):
            errors.append(f"variants[{i}] must be an object"); continue
        if not _text(v.get("variant_id")): errors.append(f"variants[{i}].variant_id is required")
        else: ids.append(v["variant_id"])
        for key in ("title","premise","protagonist","goal","central_conflict","world","dramatic_engine","visual_identity","audience_promise"):
            if not _text(v.get(key)): errors.append(f"variants[{i}].{key} is required")
        dims=v.get("dimension_notes")
        if not isinstance(dims,dict): errors.append(f"variants[{i}].dimension_notes must be an object")
        elif any(k not in DIMENSIONS or not _text(val) for k,val in dims.items()):
            errors.append(f"variants[{i}].dimension_notes contains invalid dimension notes")
        score=v.get("production_feasibility")
        if score not in {"low","medium","high","unknown"}:
            errors.append(f"variants[{i}].production_feasibility must be low, medium, high or unknown")
        refs=v.get("evidence_refs",[])
        if not isinstance(refs,list) or any(not _text(x) for x in refs):
            errors.append(f"variants[{i}].evidence_refs must be a list of IDs")
    if len(set(ids)) != len(ids): errors.append("variant_id values must be unique")
    comparisons=data.get("comparison_matrix")
    if not isinstance(comparisons,dict): errors.append("comparison_matrix must be an object"); comparisons={}
    else:
        for key in CRITERIA:
            if key not in comparisons or not isinstance(comparisons[key],dict):
                errors.append(f"comparison_matrix.{key} must map variant IDs to notes")
            elif any(not _text(k) or not _text(v) for k,v in comparisons[key].items()):
                errors.append(f"comparison_matrix.{key} contains empty entries")
    sources=data.get("source_artifact_ids",[])
    if not isinstance(sources,list) or any(not _text(x) for x in sources):
        errors.append("source_artifact_ids must be a list of IDs"); sources=[]
    if not sources: warnings.append("no upstream evidence references supplied")
    decision=data.get("decision",{})
    if not isinstance(decision,dict): errors.append("decision must be an object"); decision={}
    chosen=decision.get("selected_variant_id")
    if chosen is not None and chosen not in ids: errors.append("selected_variant_id must identify one submitted variant")
    checks=decision.get("validation_checks",{})
    if not isinstance(checks,dict): errors.append("decision.validation_checks must be an object"); checks={}
    for key in CRITERIA:
        if checks.get(key) not in {"pass","revise","not_assessed"}:
            errors.append(f"decision.validation_checks.{key} must be pass, revise or not_assessed")
    ready=not errors and all(checks.get(k)=="pass" for k in CRITERIA)
    approved=(decision.get("approved") is True and decision.get("approved_by") in team
              and _text(decision.get("decision_ref")) and chosen in ids)
    status="NEEDS_INPUT" if errors else "APPROVED" if ready and approved else "READY_FOR_REVIEW" if ready else "IN_DEVELOPMENT"
    if not chosen: warnings.append("no concept variant selected yet")
    if len(variants)>=3:
        signatures=[(v.get("premise"),v.get("central_conflict"),v.get("dramatic_engine")) for v in variants if isinstance(v,dict)]
        if len(set(signatures))<len(signatures): warnings.append("some variants share the same premise/conflict/engine; verify meaningful distinction")
    result={"item_id":ITEM_ID,"project_id":data.get("project_id"),"work_title":data.get("work_title"),
            "concept_brief_id":data.get("concept_brief_id"),"central_idea_id":data.get("central_idea_id"),
            "genre":data.get("genre"),"intended_audience":data.get("intended_audience"),
            "variants":variants,"comparison_matrix":comparisons,"source_artifact_ids":sources,
            "decision":decision,"status":status,"errors":errors,"warnings":warnings}
    result["variants_sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    return result

def compile_dossier(data: dict[str, Any]) -> dict[str, Any]:
    return compile_variants(data)
