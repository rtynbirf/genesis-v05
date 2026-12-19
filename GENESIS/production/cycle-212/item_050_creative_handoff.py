"""GEN-PROD-050: controlled handoff of reviewed research into creative development."""
from __future__ import annotations
import hashlib,json
from typing import Any
ITEM_ID="GEN-PROD-050"
REQUIRED={"research_package_id","creative_brief","key_findings","creative_opportunities","constraints","open_questions","deliverables","handoff_checklist"}
def _s(v): return isinstance(v,str) and bool(v.strip())
def compile_handoff(data:dict[str,Any])->dict[str,Any]:
 errors=[];warnings=[]
 if not isinstance(data,dict): data={};errors.append("handoff must be an object")
 for f in ("project_id","handoff_id","version","prepared_on","prepared_by"):
  if not _s(data.get(f)): errors.append(f"{f} is required")
 team=data.get("team_member_ids")
 if not isinstance(team,list) or not team or any(not _s(x) for x in team): errors.append("team_member_ids must be a non-empty string list");team=[]
 if data.get("prepared_by") not in team: errors.append("prepared_by must be a team member")
 recipients=data.get("recipients")
 if not isinstance(recipients,list) or not recipients: errors.append("recipients must be a non-empty list");recipients=[]
 for i,r in enumerate(recipients):
  if not isinstance(r,dict) or not _s(r.get("role")) or r.get("member_id") not in team: errors.append(f"recipient[{i}] requires role and valid member_id")
 for f in REQUIRED:
  if f not in data: errors.append(f"{f} is required")
 for f in ("research_package_id","creative_brief"):
  if not _s(data.get(f)): errors.append(f"{f} must be non-empty text")
 for f in ("key_findings","creative_opportunities","constraints","open_questions","deliverables","handoff_checklist"):
  v=data.get(f)
  if not isinstance(v,list): errors.append(f"{f} must be a list");continue
  if f in {"creative_opportunities","deliverables","handoff_checklist"} and not v: errors.append(f"{f} must not be empty")
  for i,x in enumerate(v):
   if isinstance(x,str):
    if not _s(x): errors.append(f"{f}[{i}] must not be empty")
   elif isinstance(x,dict):
    if not _s(x.get("id")) or not _s(x.get("description")): errors.append(f"{f}[{i}] requires id and description")
   else: errors.append(f"{f}[{i}] must be text or object")
 checklist=data.get("handoff_checklist",[])
 if isinstance(checklist,list):
  for i,x in enumerate(checklist):
   if isinstance(x,dict) and x.get("completed") is not True: warnings.append(f"handoff checklist item {x.get('id',i)} is not completed")
 approvals=data.get("approvals",{})
 if not isinstance(approvals,dict): approvals={};errors.append("approvals must be an object")
 complete=not errors
 approved=approvals.get("creative_lead_approved") is True and approvals.get("research_lead_approved") is True and _s(approvals.get("decision_ref"))
 status="NEEDS_INPUT" if errors else "HANDED_OFF" if approved and not warnings else "READY_FOR_HANDOFF" if complete and not warnings else "HANDOFF_INCOMPLETE"
 result={"item_id":ITEM_ID,"project_id":data.get("project_id"),"handoff_id":data.get("handoff_id"),"version":data.get("version"),"research_package_id":data.get("research_package_id"),"recipients":recipients,"creative_brief":data.get("creative_brief"),"key_findings":data.get("key_findings"),"creative_opportunities":data.get("creative_opportunities"),"constraints":data.get("constraints"),"open_questions":data.get("open_questions"),"deliverables":data.get("deliverables"),"handoff_checklist":checklist,"approvals":approvals,"status":status,"errors":errors,"warnings":warnings}
 result["handoff_sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 return result
def compile_dossier(data): return compile_handoff(data)
