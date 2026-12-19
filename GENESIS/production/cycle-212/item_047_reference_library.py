"""GEN-PROD-047: source-traceable reference library compiler."""
from __future__ import annotations
import hashlib,json
from typing import Any
ITEM_ID="GEN-PROD-047"
KINDS={"visual","audio","music","video","text","motion","anatomy","biomechanics","material","scientific","historical","cultural","technical","other"}
PURPOSES={"inspiration","style_reference","factual_reference","motion_reference","sound_reference","production_guide","comparison"}
STATUSES={"verified","partially_verified","unverified","disputed","withdrawn"}
def _s(v): return isinstance(v,str) and bool(v.strip())
def _idx(rows,label,errors):
 if not isinstance(rows,list): errors.append(f"{label} must be a list"); return {}
 out={}
 for i,x in enumerate(rows):
  if not isinstance(x,dict): errors.append(f"{label}[{i}] must be an object"); continue
  k=x.get("id")
  if not _s(k): errors.append(f"{label}[{i}].id is required")
  elif k in out: errors.append(f"duplicate {label} id: {k}")
  else: out[k]=x
 return out
def compile_reference_library(data:dict[str,Any])->dict[str,Any]:
 errors=[]; warnings=[]
 if not isinstance(data,dict): data={}; errors.append("brief must be an object")
 pid=data.get("project_id")
 if not _s(pid): errors.append("project_id is required")
 team=data.get("team_member_ids")
 if not isinstance(team,list) or not team or any(not _s(x) for x in team): errors.append("team_member_ids must be a non-empty string list"); team=[]
 refs=_idx(data.get("references"),"references",errors)
 collections=_idx(data.get("collections"),"collections",errors)
 for rid,r in refs.items():
  for f in ("kind","title","creator_or_origin","source_url","accessed_on","purpose","status","recorded_by","limitations"):
   if not _s(r.get(f)): errors.append(f"reference {rid}: {f} is required")
  if r.get("kind") not in KINDS: errors.append(f"reference {rid}: invalid kind")
  if r.get("purpose") not in PURPOSES: errors.append(f"reference {rid}: invalid purpose")
  if r.get("status") not in STATUSES: errors.append(f"reference {rid}: invalid status")
  if _s(r.get("source_url")) and not r["source_url"].startswith(("https://","http://")): errors.append(f"reference {rid}: source_url must be http(s)")
  if r.get("recorded_by") not in team: errors.append(f"reference {rid}: recorder must belong to team")
  if not isinstance(r.get("tags",[]),list) or any(not _s(x) for x in r.get("tags",[])): errors.append(f"reference {rid}: tags must be a string list")
  if not isinstance(r.get("rights_record_ids",[]),list): errors.append(f"reference {rid}: rights_record_ids must be a list")
  if r.get("status") in {"unverified","disputed","withdrawn"}: warnings.append(f"reference {rid}: {r.get('status')}; do not treat as verified evidence")
  if r.get("status")=="verified" and not _s(r.get("verification_note")): errors.append(f"reference {rid}: verification_note required for verified status")
 for cid,c in collections.items():
  for f in ("title","description","owner_id","reference_ids","created_on"):
   if f!="reference_ids" and not _s(c.get(f)): errors.append(f"collection {cid}: {f} is required")
  if c.get("owner_id") not in team: errors.append(f"collection {cid}: owner must belong to team")
  ids=c.get("reference_ids")
  if not isinstance(ids,list) or not ids: errors.append(f"collection {cid}: reference_ids must be a non-empty list"); ids=[]
  for refid in ids:
   if refid not in refs: errors.append(f"collection {cid}: unknown reference_id {refid}")
  if len(ids)!=len(set(ids)): errors.append(f"collection {cid}: duplicate reference_ids")
 decision=data.get("decision",{})
 if not isinstance(decision,dict): decision={}; errors.append("decision must be an object")
 complete=bool(refs) and not errors
 approved=decision.get("approved") is True and decision.get("approved_by") in team and _s(decision.get("decision_ref"))
 status="NEEDS_INPUT" if errors or not refs else "LOCKED" if complete and approved else "READY_FOR_APPROVAL" if complete and decision.get("requested") is True else "OPEN_ANALYSIS"
 result={"item_id":ITEM_ID,"project_id":pid,"references":[refs[k] for k in sorted(refs)],"collections":[collections[k] for k in sorted(collections)],"status":status,"decision":decision,"errors":errors,"warnings":warnings,"counts":{"references":len(refs),"collections":len(collections)}}
 result["reference_library_sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 return result
def compile_dossier(data): return compile_reference_library(data)
