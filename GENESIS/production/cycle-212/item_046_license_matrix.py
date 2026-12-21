#!/usr/bin/env python3
"""GEN-PROD-046: validate asset-specific license coverage and permitted production uses."""
from __future__ import annotations
import argparse,hashlib,json,re,sys
from pathlib import Path
from datetime import date

ITEM_ID="GEN-PROD-046"
TYPES={"image","music","sound_effect","font","3d_model","texture","video","stock_footage","software","plugin","dataset","voice","other"}
USES={"internal_review","reference_only","adaptation","editing","rendering","synchronization","distribution","commercial_distribution","broadcast","marketing","streaming","archival","training"}
HEX64=re.compile(r"^[0-9a-f]{64}$")
def req(v,k):
 if not isinstance(v,str) or not v.strip(): raise ValueError(f"{k}: non-empty string required")
 return v.strip()
def arr(v,k,empty=False):
 if not isinstance(v,list) or any(not isinstance(x,str) or not x.strip() for x in v): raise ValueError(f"{k}: string array required")
 out=sorted(set(x.strip() for x in v))
 if len(out)!=len(v): raise ValueError(f"{k}: duplicate values")
 if not out and not empty: raise ValueError(f"{k}: at least one value required")
 return out
def compile_license_matrix(data):
 if not isinstance(data,dict): raise ValueError("input must be object")
 if set(data)-{"project_id","required_uses","assets","review_completed","open_questions","decision","team_member_ids"}: raise ValueError("unknown input fields")
 project=req(data.get("project_id"),"project_id")
 team=set(arr(data.get("team_member_ids"),"team_member_ids"))
 required=arr(data.get("required_uses"),"required_uses")
 if set(required)-USES: raise ValueError("unsupported required use")
 if not isinstance(data.get("review_completed"),bool): raise ValueError("review_completed must be boolean")
 fields={"asset_id","asset_type","title","license_id","license_version","license_uri","evidence_sha256","permitted_uses","prohibited_uses","attribution_required","attribution_text","modification_allowed","commercial_use_allowed","territory_scope","territories","valid_from","valid_until","reviewed_by","reviewed_at","source_rights_record","notes"}
 assets={};gaps=[]
 for i,a in enumerate(data.get("assets",[])):
  if not isinstance(a,dict) or set(a)!=fields: raise ValueError(f"assets[{i}]: exact fields required")
  aid=req(a["asset_id"],"asset_id")
  if aid in assets: raise ValueError("duplicate asset_id")
  if a["asset_type"] not in TYPES: raise ValueError("unsupported asset_type")
  req(a["title"],"title");req(a["license_id"],"license_id");req(a["license_version"],"license_version")
  if not isinstance(a["license_uri"],str) or not re.match(r"^https?://",a["license_uri"]): raise ValueError("license_uri must be HTTP(S)")
  if not isinstance(a["evidence_sha256"],str) or not HEX64.fullmatch(a["evidence_sha256"]): raise ValueError("evidence_sha256 must be lowercase SHA-256")
  permitted=arr(a["permitted_uses"],"permitted_uses",True);prohibited=arr(a["prohibited_uses"],"prohibited_uses",True)
  if set(permitted)&set(prohibited): raise ValueError("use cannot be both permitted and prohibited")
  if set(permitted+prohibited)-USES: raise ValueError("unsupported use in license declaration")
  for k in ("attribution_required","modification_allowed","commercial_use_allowed"):
   if not isinstance(a[k],bool): raise ValueError(f"{k} must be boolean")
  if a["attribution_required"] and not (isinstance(a["attribution_text"],str) and a["attribution_text"].strip()): gaps.append(f"{aid}:attribution_text_missing")
  if not a["attribution_required"] and a["attribution_text"] is not None and not isinstance(a["attribution_text"],str): raise ValueError("attribution_text must be string or null")
  if not a["modification_allowed"] and set(required)&{"adaptation","editing","synchronization"}: gaps.append(f"{aid}:modification_not_permitted")
  if not a["commercial_use_allowed"] and set(required)&{"commercial_distribution","broadcast","marketing","streaming"}: gaps.append(f"{aid}:commercial_use_not_permitted")
  if a["territory_scope"] not in {"worldwide","country_specific","regional","unknown"}: raise ValueError("invalid territory_scope")
  territories=arr(a["territories"],"territories",True)
  if a["territory_scope"]=="country_specific" and not territories: raise ValueError("country-specific scope needs territories")
  if a["territory_scope"]=="worldwide" and territories: raise ValueError("worldwide scope must not enumerate territories")
  for k in ("valid_from","valid_until"):
   if a[k] is not None:
    try: date.fromisoformat(req(a[k],k))
    except ValueError: raise ValueError(f"{k} must be ISO date")
  if a["valid_from"] and a["valid_until"] and a["valid_until"]<a["valid_from"]: raise ValueError("license validity interval is inverted")
  reviewer=req(a["reviewed_by"],"reviewed_by")
  if reviewer not in team: raise ValueError("reviewer must be in team roster")
  try: date.fromisoformat(req(a["reviewed_at"],"reviewed_at"))
  except ValueError: raise ValueError("reviewed_at must be ISO date")
  req(a["source_rights_record"],"source_rights_record")
  if not permitted: gaps.append(f"{aid}:permitted_uses_missing")
  if a["territory_scope"]=="unknown": gaps.append(f"{aid}:territory_unknown")
  if not a["valid_from"] or not a["valid_until"]: gaps.append(f"{aid}:validity_unbounded_or_unknown")
  if set(required)-set(permitted): gaps.append(f"{aid}:required_uses_not_covered")
  if set(required)&set(prohibited): gaps.append(f"{aid}:required_uses_prohibited")
  assets[aid]={**a,"permitted_uses":permitted,"prohibited_uses":prohibited,"territories":territories}
 questions=arr(data.get("open_questions",[]),"open_questions",True)
 if not assets:gaps.append("assets_missing")
 if not data["review_completed"]:gaps.append("review_not_completed")
 if questions:gaps.append("open_questions")
 gaps=sorted(set(gaps));status="NEEDS_INPUT" if gaps else "READY_FOR_APPROVAL"
 result={"item_id":ITEM_ID,"project_id":project,"required_uses":required,"assets":[assets[k] for k in sorted(assets)],"asset_count":len(assets),"coverage":{"covered":sum(not any(g.startswith(k+":") for g in gaps) for k in assets),"blocked":sum(any(g.startswith(k+":") for g in gaps) for k in assets),"gaps":gaps},"status":status,"warnings":["License identifiers and declared evidence digests are not legal interpretations or proof of authenticity.","This compiler does not download license documents or re-hash evidence bytes.","Upstream rights register must be reconciled with the referenced source_rights_record."],"requires_human_approval":True}
 d=data.get("decision")
 if d is not None:
  if not isinstance(d,dict) or set(d)!={"status","approved_by","approved_at"}:raise ValueError("decision schema invalid")
  if d["status"]!="APPROVED" or d["approved_by"] not in team:raise ValueError("approval must be explicit and by a team member")
  try:date.fromisoformat(req(d["approved_at"],"approved_at"))
  except ValueError:raise ValueError("approved_at must be ISO date")
  if status!="READY_FOR_APPROVAL":raise ValueError("cannot approve incomplete license matrix")
  result["decision"]=d;result["status"]="LOCKED"
 canonical=json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":"))
 result["license_matrix_sha256"]=hashlib.sha256(canonical.encode()).hexdigest()
 return result
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("input",type=Path);p.add_argument("-o","--output",type=Path);a=p.parse_args(argv)
 try:
  out=json.dumps(compile_license_matrix(json.loads(a.input.read_text(encoding="utf-8"))),ensure_ascii=False,indent=2)+"\n"
  if a.output:a.output.write_text(out,encoding="utf-8")
  else:print(out,end="")
  return 0
 except (OSError,ValueError,json.JSONDecodeError) as e:print(f"ERROR: {e}",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
