"""GEN-PROD-055: define and validate the work's central thesis / main thought."""
from __future__ import annotations
import hashlib, json
from typing import Any

ITEM_ID = "GEN-PROD-055"
REQUIRED = ("project_id","work_title","theme_id","central_idea_id","concept_id",
            "research_package_id","creative_brief_id","facilitator_id","prepared_on",
            "main_thought","thesis_statement","reasoning","audience_takeaway",
            "nuance_or_counterpoint")
CRITERIA = ("clarity","consistency_with_theme","supportability","audience_relevance",
            "nuance","dramatic_integration")

def _text(v: Any) -> bool:
    return isinstance(v,str) and bool(v.strip())

def compile_main_thought(data: dict[str,Any]) -> dict[str,Any]:
    errors=[]; warnings=[]
    if not isinstance(data,dict):
        data={}; errors.append("input must be an object")
    for field in REQUIRED:
        if not _text(data.get(field)): errors.append(f"{field} is required")
    team=data.get("team_member_ids")
    if not isinstance(team,list) or not team or any(not _text(x) for x in team):
        errors.append("team_member_ids must be a non-empty list of member IDs"); team=[]
    if data.get("facilitator_id") not in team: errors.append("facilitator_id must belong to team_member_ids")
    claims=data.get("supporting_claims")
    if not isinstance(claims,list) or any(not isinstance(x,dict) or not _text(x.get("claim")) or not _text(x.get("source_ref")) for x in claims):
        errors.append("supporting_claims must contain claim and source_ref for every entry"); claims=[]
    if not claims: warnings.append("no supporting claims supplied; substantiate the thesis against approved research")
    exclusions=data.get("scope_boundaries",[])
    if not isinstance(exclusions,list) or any(not _text(x) for x in exclusions):
        errors.append("scope_boundaries must be a list of non-empty strings"); exclusions=[]
    checks=data.get("validation_checks")
    if not isinstance(checks,dict): checks={}; errors.append("validation_checks must be an object")
    for field in CRITERIA:
        if checks.get(field) not in {"pass","revise","not_assessed"}:
            errors.append(f"validation_checks.{field} must be pass, revise, or not_assessed")
    if any(checks.get(k)!="pass" for k in CRITERIA):
        warnings.append("main thought requires revision or human assessment")
    decision=data.get("decision",{})
    if not isinstance(decision,dict): decision={}; errors.append("decision must be an object")
    ready=not errors and all(checks.get(k)=="pass" for k in CRITERIA)
    approved=(decision.get("approved") is True and decision.get("approved_by") in team and _text(decision.get("decision_ref")))
    status="NEEDS_INPUT" if errors else "APPROVED" if ready and approved else "READY_FOR_REVIEW" if ready else "IN_DEVELOPMENT"
    result={"item_id":ITEM_ID,"project_id":data.get("project_id"),"work_title":data.get("work_title"),
      "theme_id":data.get("theme_id"),"central_idea_id":data.get("central_idea_id"),"concept_id":data.get("concept_id"),
      "research_package_id":data.get("research_package_id"),"creative_brief_id":data.get("creative_brief_id"),
      "main_thought":data.get("main_thought"),"thesis_statement":data.get("thesis_statement"),
      "reasoning":data.get("reasoning"),"audience_takeaway":data.get("audience_takeaway"),
      "nuance_or_counterpoint":data.get("nuance_or_counterpoint"),"supporting_claims":claims,
      "scope_boundaries":exclusions,"validation_checks":checks,"decision":decision,
      "status":status,"errors":errors,"warnings":warnings}
    result["thesis_sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    return result

def compile_dossier(data: dict[str,Any]) -> dict[str,Any]:
    return compile_main_thought(data)
