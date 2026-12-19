"""GEN-PROD-049: assemble a traceable research handoff package."""
from __future__ import annotations
import hashlib,json
from typing import Any
ITEM_ID="GEN-PROD-049"
SECTIONS={"research_question","audience_context","findings","reference_library","fact_register","rights_and_licenses","open_questions","recommendations","handoff_notes"}
def _s(v): return isinstance(v,str) and bool(v.strip())
def _unique_strings(v,label,errors,required=False):
 if not isinstance(v,list): errors.append(f"{label} must be a list"); return []
 if required and not v: errors.append(f"{label} must not be empty")
 if any(not _s(x) for x in v): errors.append(f"{label} entries must be non-empty strings")
 if len(v)!=len(set(x for x in v if _s(x))): errors.append(f"{label} contains duplicates")
 return v
def compile_research_package(data:dict[str,Any])->dict[str,Any]:
 errors=[];warnings=[]
 if not isinstance(data,dict): data={};errors.append("brief must be an object")
 for f in ("project_id","package_title","version","prepared_on","prepared_by","research_question","scope","limitations"):
  if not _s(data.get(f)): errors.append(f"{f} is required")
 team=_unique_strings(data.get("team_member_ids"),"team_member_ids",errors,True)
 if data.get("prepared_by") not in team: errors.append("prepared_by must belong to team_member_ids")
 sections=data.get("sections")
 if not isinstance(sections,dict): sections={};errors.append("sections must be an object")
 missing=SECTIONS-set(sections)
 for k in sorted(missing): errors.append(f"missing section: {k}")
 for k in SECTIONS & set(sections):
  v=sections[k]
  if k in {"research_question","audience_context","findings","recommendations","handoff_notes"} and not _s(v): errors.append(f"section {k} must be non-empty text")
  elif k in {"reference_library","fact_register","rights_and_licenses","open_questions"}:
   if not isinstance(v,list): errors.append(f"section {k} must be a list")
   elif k=="open_questions" and any(not _s(x) for x in v): errors.append("open_questions entries must be non-empty strings")
 refs=_unique_strings(data.get("source_reference_ids",[]),"source_reference_ids",errors)
 claims=_unique_strings(data.get("fact_claim_ids",[]),"fact_claim_ids",errors)
 rights=_unique_strings(data.get("rights_record_ids",[]),"rights_record_ids",errors)
 if not refs: warnings.append("package contains no linked source references")
 if not claims: warnings.append("package contains no linked fact claims")
 if not rights: warnings.append("package contains no linked rights records; confirm this is intentional")
 signoff=data.get("signoff",{})
 if not isinstance(signoff,dict): signoff={};errors.append("signoff must be an object")
 complete=not errors
 approved=signoff.get("approved") is True and signoff.get("approved_by") in team and _s(signoff.get("decision_ref"))
 status="NEEDS_INPUT" if errors else "LOCKED" if approved else "READY_FOR_APPROVAL" if signoff.get("requested") is True else "DRAFT"
 result={"item_id":ITEM_ID,"project_id":data.get("project_id"),"package_title":data.get("package_title"),"version":data.get("version"),"prepared_on":data.get("prepared_on"),"prepared_by":data.get("prepared_by"),"scope":data.get("scope"),"limitations":data.get("limitations"),"sections":{k:sections.get(k) for k in sorted(SECTIONS)},"source_reference_ids":refs,"fact_claim_ids":claims,"rights_record_ids":rights,"signoff":signoff,"status":status,"errors":errors,"warnings":warnings,"complete":complete}
 result["research_package_sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 return result
def compile_dossier(data): return compile_research_package(data)
