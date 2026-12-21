#!/usr/bin/env python3
"""GEN-PROD-045: compile an evidence-backed rights and permissions register."""
from __future__ import annotations
import argparse, hashlib, json, re, sys
from datetime import date
from pathlib import Path

ITEM_ID="GEN-PROD-045"
HEX64=re.compile(r"^[0-9a-f]{64}$")
RIGHTS={"copyright","public_domain","cc0","cc_by","cc_by_sa","cc_by_nc","cc_by_nc_sa","cc_by_nd","cc_by_nc_nd","commercial_license","royalty_free","work_for_hire","permission_granted","permission_pending","unknown"}
USES={"internal_review","reference_only","adaptation","distribution","commercial_distribution","broadcast","marketing","training","archival"}
TERRITORIES={"worldwide","country_specific","regional","unknown"}
EVIDENCE={"signed_license","written_permission","purchase_receipt","public_domain_record","cc_license_record","work_for_hire_contract","rights_holder_statement","none"}

def text(v,k):
 if not isinstance(v,str) or not v.strip(): raise ValueError(f"{k}: non-empty string required")
 return v.strip()
def strings(v,k,empty=False):
 if not isinstance(v,list) or any(not isinstance(x,str) or not x.strip() for x in v): raise ValueError(f"{k}: string array required")
 out=[x.strip() for x in v]
 if len(out)!=len(set(out)): raise ValueError(f"{k}: duplicate values")
 if not out and not empty: raise ValueError(f"{k}: at least one value required")
 return sorted(out)
def iso(v,k):
 s=text(v,k)
 try: date.fromisoformat(s)
 except ValueError: raise ValueError(f"{k}: ISO date required")
 return s
def compile_rights_register(data):
 if not isinstance(data,dict): raise ValueError("brief must be an object")
 allowed={"project_id","team_member_ids","assets","review_completed","open_questions","decision"}
 if set(data)-allowed: raise ValueError("unknown brief fields")
 project=text(data.get("project_id"),"project_id")
 team=set(strings(data.get("team_member_ids"),"team_member_ids"))
 if not isinstance(data.get("review_completed"),bool): raise ValueError("review_completed must be boolean")
 assets={}; gaps=[]
 fields={"asset_id","asset_type","title","creator","rights_holder","origin_uri","rights_basis","license_identifier","license_uri","evidence_type","evidence_uri","evidence_sha256","permitted_uses","prohibited_uses","territory_scope","territories","valid_from","valid_until","attribution_text","modification_allowed","commercial_use_allowed","reviewed_by","reviewed_at","notes"}
 for i,a in enumerate(data.get("assets",[])):
  if not isinstance(a,dict) or set(a)!=fields: raise ValueError(f"assets[{i}]: exact fields required")
  aid=text(a["asset_id"],"asset_id")
  if aid in assets: raise ValueError("duplicate asset_id")
  for k in ("asset_type","title","creator","rights_holder","origin_uri"): text(a[k],k)
  for k in ("origin_uri","license_uri","evidence_uri"):
   v=a[k]
   if v is not None and (not isinstance(v,str) or not re.match(r"^https?://",v)): raise ValueError(f"{k}: HTTP(S) URL or null required")
  if a["rights_basis"] not in RIGHTS: raise ValueError("unsupported rights_basis")
  if a["evidence_type"] not in EVIDENCE: raise ValueError("unsupported evidence_type")
  if a["territory_scope"] not in TERRITORIES: raise ValueError("unsupported territory_scope")
  uses=strings(a["permitted_uses"],"permitted_uses",True); prohibited=strings(a["prohibited_uses"],"prohibited_uses",True)
  if set(uses)&set(prohibited): raise ValueError("a use cannot be both permitted and prohibited")
  territories=strings(a["territories"],"territories",True)
  if a["territory_scope"]=="worldwide" and territories: raise ValueError("worldwide scope must not enumerate territories")
  if a["territory_scope"]=="country_specific" and not territories: raise ValueError("country_specific scope requires territories")
  if a["valid_from"] is not None: iso(a["valid_from"],"valid_from")
  if a["valid_until"] is not None: iso(a["valid_until"],"valid_until")
  if a["valid_from"] and a["valid_until"] and a["valid_until"]<a["valid_from"]: raise ValueError("valid_until precedes valid_from")
  if not isinstance(a["modification_allowed"],bool) or not isinstance(a["commercial_use_allowed"],bool): raise ValueError("permission flags must be boolean")
  if a["evidence_sha256"] is not None and (not isinstance(a["evidence_sha256"],str) or not HEX64.fullmatch(a["evidence_sha256"])): raise ValueError("evidence_sha256 must be lowercase SHA-256 or null")
  reviewer=text(a["reviewed_by"],"reviewed_by")
  if reviewer not in team: raise ValueError("reviewer must be a team member")
  iso(a["reviewed_at"],"reviewed_at")
  if a["evidence_type"]=="none" or not a["evidence_uri"] or not a["evidence_sha256"]: gaps.append(f"{aid}:evidence_missing")
  if a["rights_basis"] in {"unknown","permission_pending"}: gaps.append(f"{aid}:rights_unresolved")
  if not uses: gaps.append(f"{aid}:permitted_uses_missing")
  if a["commercial_use_allowed"] and a["rights_basis"] in {"cc_by_nc","cc_by_nc_sa","cc_by_nc_nd","cc_by_nd","permission_pending","unknown"}: raise ValueError("commercial permission conflicts with rights basis")
  if a["modification_allowed"] and a["rights_basis"] in {"cc_by_nd","cc_by_nc_nd"}: raise ValueError("modification conflicts with no-derivatives license")
  assets[aid]={**a,"permitted_uses":uses,"prohibited_uses":prohibited,"territories":territories}
 questions=strings(data.get("open_questions",[]),"open_questions",True)
 if not data["review_completed"]: gaps.append("review_not_completed")
 if not assets: gaps.append("assets_missing")
 if questions: gaps.append("open_questions")
 gaps=sorted(set(gaps))
 status="NEEDS_INPUT" if gaps else "READY_FOR_APPROVAL"
 ordered=[assets[k] for k in sorted(assets)]
 result={"item_id":ITEM_ID,"project_id":project,"assets":ordered,"asset_count":len(ordered),"gaps":gaps,"open_questions":questions,"status":status,"warnings":["This compiler validates declarations and evidence metadata; it does not determine legal ownership or interpret license text.","A URL and declared digest do not prove that the linked evidence is authentic or still accessible.","Rights decisions may require jurisdiction-specific legal review."],"requires_human_approval":True}
 decision=data.get("decision")
 if decision is not None:
  if not isinstance(decision,dict) or set(decision)!={"status","approved_by","approved_at"}: raise ValueError("decision schema invalid")
  if decision["status"]!="APPROVED" or decision["approved_by"] not in team: raise ValueError("approval must be explicit and by a team member")
  iso(decision["approved_at"],"approved_at")
  if status!="READY_FOR_APPROVAL": raise ValueError("cannot approve incomplete rights register")
  result["decision"]=decision; result["status"]="LOCKED"
 canonical=json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":"))
 result["rights_register_sha256"]=hashlib.sha256(canonical.encode()).hexdigest()
 return result

def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("input",type=Path);p.add_argument("-o","--output",type=Path);args=p.parse_args(argv)
 try:
  result=compile_rights_register(json.loads(args.input.read_text(encoding="utf-8")));out=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
  if args.output: args.output.write_text(out,encoding="utf-8")
  else: print(out,end="")
  return 0
 except (OSError,ValueError,json.JSONDecodeError) as e:
  print(f"ERROR: {e}",file=sys.stderr);return 2
if __name__=="__main__": raise SystemExit(main())
