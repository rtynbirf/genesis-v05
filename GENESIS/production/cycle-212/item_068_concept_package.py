"""GEN-PROD-068: assemble and validate a production-ready creative concept package."""
from __future__ import annotations
import hashlib,json
from typing import Any
ITEM_ID="GEN-PROD-068"
SECTIONS=("logline","synopsis","theme_and_message","world_and_setting","main_characters","story_structure","visual_direction","audience_and_format","production_approach","risks_and_open_questions")
def build_concept_package(data:dict[str,Any])->dict[str,Any]:
    errors=[];warnings=[]
    if not isinstance(data,dict): data={};errors.append("input must be an object")
    for k in ("project_id","work_title","concept_id","version","package_owner_id","prepared_on"):
        if not isinstance(data.get(k),str) or not data[k].strip():errors.append(f"{k} is required")
    team=data.get("team_member_ids")
    if not isinstance(team,list) or not team or any(not isinstance(x,str) or not x.strip() for x in team):
        errors.append("team_member_ids must be a non-empty list");team=[]
    if data.get("package_owner_id") not in team:errors.append("package_owner_id must belong to team_member_ids")
    sections=data.get("sections")
    if not isinstance(sections,dict):errors.append("sections must be an object");sections={}
    for k in SECTIONS:
        v=sections.get(k)
        if not isinstance(v,dict):errors.append(f"sections.{k} must be an object");continue
        if not isinstance(v.get("content"),str) or not v["content"].strip():errors.append(f"sections.{k}.content is required")
        refs=v.get("evidence_refs")
        if not isinstance(refs,list) or not refs or any(not isinstance(x,str) or not x.strip() for x in refs):errors.append(f"sections.{k}.evidence_refs required")
        if not isinstance(v.get("owner_id"),str) or v["owner_id"] not in team:errors.append(f"sections.{k}.owner_id must belong to team")
    refs=data.get("source_refs")
    if not isinstance(refs,list) or not refs or any(not isinstance(x,str) or not x.strip() for x in refs):errors.append("source_refs must be a non-empty list")
    approvals=data.get("approvals")
    if not isinstance(approvals,list) or not approvals:errors.append("approvals must be a non-empty list");approvals=[]
    approved_roles=set()
    for i,a in enumerate(approvals):
        if not isinstance(a,dict):errors.append(f"approvals[{i}] must be an object");continue
        for k in ("role","reviewer_id","status","decision_ref"):
            if not isinstance(a.get(k),str) or not a[k].strip():errors.append(f"approvals[{i}].{k} is required")
        if a.get("reviewer_id") not in team:errors.append(f"approvals[{i}].reviewer_id must belong to team")
        if a.get("status") not in {"approved","revise","not_reviewed"}:errors.append(f"approvals[{i}].status invalid")
        if a.get("status")=="approved":approved_roles.add(a.get("role"))
    required=data.get("required_approval_roles")
    if not isinstance(required,list) or not required or any(not isinstance(x,str) or not x.strip() for x in required):errors.append("required_approval_roles must be non-empty");required=[]
    checks=data.get("checks")
    if not isinstance(checks,dict):errors.append("checks must be an object");checks={}
    for k in ("selected_concept_confirmed","source_material_linked","all_sections_owned","version_controlled","rights_status_recorded"):
        if checks.get(k) not in {"pass","revise","not_assessed"}:errors.append(f"checks.{k} invalid")
    ready=not errors and all(checks.get(k)=="pass" for k in ("selected_concept_confirmed","source_material_linked","all_sections_owned","version_controlled","rights_status_recorded")) and set(required)<=approved_roles
    if set(required)-approved_roles:warnings.append("required approval roles remain outstanding")
    result={"item_id":ITEM_ID,"project_id":data.get("project_id"),"work_title":data.get("work_title"),"concept_id":data.get("concept_id"),"version":data.get("version"),"sections":sections,"source_refs":refs if isinstance(refs,list) else [],"approvals":approvals,"required_approval_roles":required,"checks":checks,"status":"NEEDS_INPUT" if errors else "READY_FOR_RELEASE" if ready else "IN_DEVELOPMENT","errors":errors,"warnings":warnings}
    result["package_sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    return result
def compile_dossier(data:dict[str,Any])->dict[str,Any]:return build_concept_package(data)
