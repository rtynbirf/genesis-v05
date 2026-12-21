#!/usr/bin/env python3
"""GEN-PROD-047: build a provenance-aware reference library with source attribution."""
from __future__ import annotations
import argparse,hashlib,json,re,sys
from pathlib import Path
from datetime import date
from urllib.parse import urlsplit
KINDS={"article","book","paper","report","dataset","webpage","video","audio","image","interview","archive","standard","software_documentation","other"}
STATUSES={"verified","partially_verified","unverified","retracted","unavailable"}
def req(v,k):
 if not isinstance(v,str) or not v.strip():raise ValueError(f"{k}: non-empty string required")
 return v.strip()
def arr(v,k,empty=False):
 if not isinstance(v,list) or any(not isinstance(x,str) or not x.strip() for x in v):raise ValueError(f"{k}: string array required")
 out=[x.strip() for x in v]
 if len(out)!=len(set(out)):raise ValueError(f"{k}: duplicate values")
 if not out and not empty:raise ValueError(f"{k}: at least one value required")
 return sorted(out)
def url(v,k):
 s=req(v,k);p=urlsplit(s)
 if p.scheme not in {"https","http"} or not p.hostname:raise ValueError(f"{k}: absolute HTTP(S) URL required")
 return s
def iso(v,k):
 try:return date.fromisoformat(req(v,k)).isoformat()
 except ValueError:raise ValueError(f"{k}: ISO date required")
def compile_reference_library(data):
 if not isinstance(data,dict):raise ValueError("input must be object")
 if set(data)-{"project_id","team_member_ids","references","review_completed","open_questions","decision"}:raise ValueError("unknown input fields")
 project=req(data.get("project_id"),"project_id");team=set(arr(data.get("team_member_ids"),"team_member_ids"))
 if not isinstance(data.get("review_completed"),bool):raise ValueError("review_completed must be boolean")
 fields={"reference_id","kind","title","creator","publisher","source_url","canonical_url","published_date","accessed_date","source_version","locator","language","source_status","claim_ids","summary","quoted_material","attribution","rights_record_id","reviewed_by","reviewed_at","notes"}
 refs={}
 for i,r in enumerate(data.get("references",[])):
  if not isinstance(r,dict) or set(r)!=fields:raise ValueError(f"references[{i}]: exact fields required")
  rid=req(r["reference_id"],"reference_id")
  if rid in refs:raise ValueError("duplicate reference_id")
  if r["kind"] not in KINDS:raise ValueError("unsupported reference kind")
  if r["source_status"] not in STATUSES:raise ValueError("unsupported source_status")
  title=req(r["title"],"title");creator=req(r["creator"],"creator");publisher=req(r["publisher"],"publisher")
  source=url(r["source_url"],"source_url");canonical=url(r["canonical_url"],"canonical_url")
  published=iso(r["published_date"],"published_date") if r["published_date"] else None
  accessed=iso(r["accessed_date"],"accessed_date")
  lang=req(r["language"],"language");version=req(r["source_version"],"source_version")
  claims=arr(r["claim_ids"],"claim_ids",True)
  if r["source_status"]=="verified" and not claims:raise ValueError("verified reference must support at least one claim_id")
  if r["source_status"] in {"retracted","unavailable"} and claims:raise ValueError("retracted/unavailable reference cannot support claims")
  reviewer=req(r["reviewed_by"],"reviewed_by")
  if reviewer not in team:raise ValueError("reviewer must be in team roster")
  reviewed=iso(r["reviewed_at"],"reviewed_at")
  for k in ("locator","summary","quoted_material","attribution","rights_record_id","notes"): 
   if r[k] is not None and not isinstance(r[k],str):raise ValueError(f"{k}: string or null required")
  if not r["attribution"] or not str(r["attribution"]).strip():raise ValueError("source attribution is required")
  if r["quoted_material"] and not r["rights_record_id"]:raise ValueError("quoted material requires a rights record reference")
  refs[rid]={**r,"title":title,"creator":creator,"publisher":publisher,"source_url":source,"canonical_url":canonical,"published_date":published,"accessed_date":accessed,"claim_ids":claims,"reviewed_at":reviewed}
 gaps=[]
 if not refs:gaps.append("references_missing")
 if not data["review_completed"]:gaps.append("review_not_completed")
 questions=arr(data.get("open_questions",[]),"open_questions",True)
 if questions:gaps.append("open_questions")
 if any(x["source_status"]=="unverified" for x in refs.values()):gaps.append("unverified_sources")
 if any(x["source_status"]=="partially_verified" for x in refs.values()):gaps.append("partially_verified_sources")
 if any(x["source_status"]=="retracted" for x in refs.values()):gaps.append("retracted_sources")
 if any(x["source_status"]=="unavailable" for x in refs.values()):gaps.append("unavailable_sources")
 gaps=sorted(set(gaps));status="NEEDS_INPUT" if gaps else "READY_FOR_APPROVAL"
 claims={}
 for r in refs.values():
  for cid in r["claim_ids"]:claims.setdefault(cid,[]).append(r["reference_id"])
 out={"item_id":"GEN-PROD-047","project_id":project,"references":[refs[k] for k in sorted(refs)],"reference_count":len(refs),"claim_index":{k:sorted(v) for k,v in sorted(claims.items())},"coverage":{"verified":sum(x["source_status"]=="verified" for x in refs.values()),"partially_verified":sum(x["source_status"]=="partially_verified" for x in refs.values()),"unverified":sum(x["source_status"]=="unverified" for x in refs.values()),"retracted":sum(x["source_status"]=="retracted" for x in refs.values()),"unavailable":sum(x["source_status"]=="unavailable" for x in refs.values())},"gaps":gaps,"open_questions":questions,"status":status,"warnings":["A URL, citation, or source label does not prove that a source is accurate or authoritative.","A verified source supports only the explicitly listed claim IDs; it does not validate unrelated claims.","Quoted material must be separately checked against applicable copyright and quotation rules.","The compiler does not fetch URLs, verify availability, or independently fact-check source content."],"requires_human_approval":True}
 d=data.get("decision")
 if d is not None:
  if not isinstance(d,dict) or set(d)!={"status","approved_by","approved_at"} or d["status"]!="APPROVED" or d["approved_by"] not in team:raise ValueError("invalid human approval")
  iso(d["approved_at"],"approved_at")
  if status!="READY_FOR_APPROVAL":raise ValueError("cannot approve incomplete reference library")
  out["decision"]=d;out["status"]="LOCKED"
 out["reference_library_sha256"]=hashlib.sha256(json.dumps(out,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 return out
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("input",type=Path);p.add_argument("-o","--output",type=Path);a=p.parse_args(argv)
 try:
  raw=json.dumps(compile_reference_library(json.loads(a.input.read_text(encoding="utf-8"))),ensure_ascii=False,indent=2)+"\n"
  if a.output:a.output.write_text(raw,encoding="utf-8")
  else:sys.stdout.write(raw)
  return 0
 except (OSError,ValueError,json.JSONDecodeError) as e:print("GEN-PROD-047 ERROR:",e,file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
