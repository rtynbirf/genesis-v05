"""GEN-PROD-048: distinguish evidence-backed facts from assumptions and disputes."""
from __future__ import annotations
import hashlib, json
from typing import Any
ITEM_ID="GEN-PROD-048"
KINDS={"fact","assumption","hypothesis","disputed"}
STATUSES={"supported","partially_supported","unverified","contradicted","resolved"}
def _s(v): return isinstance(v,str) and bool(v.strip())
def _index(rows,label,errors):
 if not isinstance(rows,list): errors.append(f"{label} must be a list"); return {}
 out={}
 for i,x in enumerate(rows):
  if not isinstance(x,dict): errors.append(f"{label}[{i}] must be an object"); continue
  k=x.get("id")
  if not _s(k): errors.append(f"{label}[{i}].id is required")
  elif k in out: errors.append(f"duplicate {label} id: {k}")
  else: out[k]=x
 return out
def compile_fact_register(data:dict[str,Any])->dict[str,Any]:
 errors=[]; warnings=[]
 if not isinstance(data,dict): data={}; errors.append("brief must be an object")
 pid=data.get("project_id")
 if not _s(pid): errors.append("project_id is required")
 team=data.get("team_member_ids")
 if not isinstance(team,list) or not team or any(not _s(x) for x in team): errors.append("team_member_ids must be a non-empty string list"); team=[]
 evidence=_index(data.get("evidence"),"evidence",errors)
 claims=_index(data.get("claims"),"claims",errors)
 for eid,e in evidence.items():
  for f in ("source_title","source_url","source_type","accessed_on","recorded_by","excerpt_or_locator","limitations"):
   if not _s(e.get(f)): errors.append(f"evidence {eid}: {f} is required")
  if _s(e.get("source_url")) and not e["source_url"].startswith(("https://","http://")): errors.append(f"evidence {eid}: source_url must be http(s)")
  if e.get("recorded_by") not in team: errors.append(f"evidence {eid}: recorder must belong to team")
 for cid,c in claims.items():
  for f in ("statement","kind","status","owner_id","rationale","impact","reviewed_on"):
   if not _s(c.get(f)): errors.append(f"claim {cid}: {f} is required")
  if c.get("kind") not in KINDS: errors.append(f"claim {cid}: invalid kind")
  if c.get("status") not in STATUSES: errors.append(f"claim {cid}: invalid status")
  if c.get("owner_id") not in team: errors.append(f"claim {cid}: owner must belong to team")
  refs=c.get("evidence_ids")
  if not isinstance(refs,list): errors.append(f"claim {cid}: evidence_ids must be a list"); refs=[]
  for ref in refs:
   if ref not in evidence: errors.append(f"claim {cid}: unknown evidence_id {ref}")
  if c.get("kind")=="fact" and (not refs or c.get("status") not in {"supported","partially_supported"}):
   errors.append(f"claim {cid}: fact requires evidence and supported status")
  if c.get("kind") in {"assumption","hypothesis"} and not _s(c.get("validation_plan")):
   errors.append(f"claim {cid}: assumption/hypothesis requires validation_plan")
  if c.get("kind")=="disputed" and not _s(c.get("dispute_summary")):
   errors.append(f"claim {cid}: disputed claim requires dispute_summary")
  if c.get("status") in {"unverified","contradicted"}: warnings.append(f"claim {cid}: {c.get('status')}; do not present as established fact")
  if c.get("kind")=="assumption" and c.get("status")=="supported": warnings.append(f"claim {cid}: assumption remains an assumption even if provisionally supported")
 decision=data.get("decision",{})
 if not isinstance(decision,dict): decision={}; errors.append("decision must be an object")
 complete=bool(claims) and not errors
 approved=decision.get("approved") is True and decision.get("approved_by") in team and _s(decision.get("decision_ref"))
 status="NEEDS_INPUT" if errors or not claims else "LOCKED" if complete and approved else "READY_FOR_APPROVAL" if complete and decision.get("requested") is True else "OPEN_ANALYSIS"
 result={"item_id":ITEM_ID,"project_id":pid,"claims":[claims[k] for k in sorted(claims)],"evidence":[evidence[k] for k in sorted(evidence)],"status":status,"decision":decision,"errors":errors,"warnings":warnings,"counts":{"claims":len(claims),"evidence":len(evidence)}}
 result["fact_register_sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 return result
def compile_dossier(data): return compile_fact_register(data)
