#!/usr/bin/env python3
"""GEN-PROD-039: compile a rights-aware visual reference library."""
from __future__ import annotations
import argparse, hashlib, json, sys
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit
ITEM_ID="GEN-PROD-039"
KINDS={"photograph","film_frame","illustration","painting","design","architecture","costume","character","environment","color_script","diagram","other"}
RIGHTS={"cleared","public_domain","licensed","permission_pending","restricted","unknown"}
USES={"internal_research","storyboard","concept_art","production_asset","marketing","distribution"}
def req(v:Any,k:str)->str:
    if not isinstance(v,str) or not v.strip(): raise ValueError(f"{k}: non-empty string required")
    return v.strip()
def arr(v:Any,k:str,empty=False)->list[str]:
    if not isinstance(v,list) or any(not isinstance(x,str) or not x.strip() for x in v): raise ValueError(f"{k}: string array required")
    z=[x.strip() for x in v]
    if len(z)!=len(set(z)): raise ValueError(f"{k}: duplicate values")
    if not empty and not z: raise ValueError(f"{k}: at least one value required")
    return z
def compile_visual_reference_library(b:dict)->dict:
    if not isinstance(b,dict): raise ValueError("brief must be an object")
    allowed={"project_id","team_member_ids","review_completed","references","decision"}
    if set(b)-allowed: raise ValueError("unknown brief fields")
    project=req(b.get("project_id"),"project_id")
    team=set(arr(b.get("team_member_ids"),"team_member_ids"))
    if not isinstance(b.get("review_completed"),bool): raise ValueError("review_completed must be boolean")
    fields={"reference_id","title","creator","source_url","source_type","kind","date_created","accessed_at","rights_status","license","attribution","permitted_uses","territory","expiry_date","restrictions","visual_tags","relevance_note","reviewer_id","owner_id"}
    refs={}
    for r in b.get("references",[]):
        if not isinstance(r,dict) or set(r)!=fields: raise ValueError("reference fields invalid")
        rid=req(r["reference_id"],"reference_id")
        if rid in refs: raise ValueError("duplicate reference_id")
        if r["kind"] not in KINDS: raise ValueError("invalid reference kind")
        if r["rights_status"] not in RIGHTS: raise ValueError("invalid rights_status")
        if r["reviewer_id"] not in team or r["owner_id"] not in team: raise ValueError("reviewer and owner must belong to team")
        url=r["source_url"]
        if not isinstance(url,str) or urlsplit(url).scheme not in {"https","http"} or not urlsplit(url).hostname: raise ValueError("source_url must be an absolute http(s) URL")
        for key in ("source_type","date_created","accessed_at","territory","expiry_date"):
            req(r[key],key)
        uses=arr(r["permitted_uses"],"permitted_uses",True)
        if set(uses)-USES: raise ValueError("invalid permitted use")
        if r["rights_status"] in {"cleared","licensed","public_domain"}:
            req(r["license"],"license")
            if not uses: raise ValueError("documented rights require at least one permitted use")
        elif r["rights_status"] in {"unknown","permission_pending"} and any(x!="internal_research" for x in uses):
            raise ValueError("unresolved rights permit internal_research only")
        elif r["rights_status"]=="restricted" and uses:
            raise ValueError("restricted reference cannot have permitted uses")
        if r["rights_status"] in {"licensed","public_domain"} and not req(r["attribution"],"attribution"): raise ValueError("attribution/provenance required")
        refs[rid]={**r,"title":req(r["title"],"title"),"creator":req(r["creator"],"creator"),"permitted_uses":uses,"restrictions":arr(r["restrictions"],"restrictions",True),"visual_tags":arr(r["visual_tags"],"visual_tags"),"relevance_note":req(r["relevance_note"],"relevance_note")}
    gaps=[]
    if not b["review_completed"]: gaps.append("review_completed")
    if not refs: gaps.append("references")
    if any(r["rights_status"] in {"unknown","permission_pending"} for r in refs.values()): gaps.append("rights_clearance")
    if any(r["rights_status"]=="restricted" for r in refs.values()): gaps.append("restricted_material")
    status="NEEDS_INPUT" if gaps else "READY_FOR_CREATIVE_RESEARCH"
    decision=b.get("decision")
    approval=None
    if decision is not None:
        if not isinstance(decision,dict) or set(decision)!={"status","approved_by","approved_at"} or decision["status"]!="APPROVED" or decision["approved_by"] not in team:
            raise ValueError("invalid human approval")
        from datetime import date
        try: date.fromisoformat(decision["approved_at"][:10])
        except (ValueError,TypeError): raise ValueError("approved_at must contain ISO date")
        if status!="READY_FOR_CREATIVE_RESEARCH": raise ValueError("cannot approve incomplete or rights-blocked reference library")
        status,approval="LOCKED",decision
    out={"item_id":ITEM_ID,"project_id":project,"references":[refs[k] for k in sorted(refs)],"counts":{"total":len(refs),"by_kind":{k:sum(r["kind"]==k for r in refs.values()) for k in sorted(KINDS)},"by_rights_status":{k:sum(r["rights_status"]==k for r in refs.values()) for k in sorted(RIGHTS)}},"gaps":sorted(set(gaps)),"usage_policy":{"cleared_for_production":[r["reference_id"] for r in refs.values() if r["rights_status"] in {"cleared","licensed","public_domain"} and "production_asset" in r["permitted_uses"]],"internal_research_only":[r["reference_id"] for r in refs.values() if "internal_research" in r["permitted_uses"] and not (r["rights_status"] in {"cleared","licensed","public_domain"} and "production_asset" in r["permitted_uses"])],"not_cleared":[r["reference_id"] for r in refs.values() if r["rights_status"] not in {"cleared","licensed","public_domain"}]},"warnings":["A URL and a rights label are not proof of permission; retain the actual license/permission record.","A reference is not automatically authorized for copying, adaptation, training, publication or distribution.","Check attribution, territory, term, sublicensing, releases and platform-specific restrictions before use.","Store links and metadata here; do not copy third-party media into the repository without authorization."],"status":status,"approval":approval}
    out["visual_reference_library_sha256"]=hashlib.sha256(json.dumps(out,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    return out
def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("input",type=Path);p.add_argument("-o","--output",type=Path);a=p.parse_args(argv)
    try:
        result=compile_visual_reference_library(json.loads(a.input.read_text(encoding="utf-8")));raw=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
        if a.output:a.output.write_text(raw,encoding="utf-8")
        else:sys.stdout.write(raw)
        return 0
    except (OSError,json.JSONDecodeError,ValueError) as e:
        print("GEN-PROD-039 ERROR:",e,file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
