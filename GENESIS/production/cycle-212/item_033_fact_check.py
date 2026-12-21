#!/usr/bin/env python3
"""GEN-PROD-033: compile an evidence-based fact-check register."""
from __future__ import annotations
import argparse, hashlib, json, re, sys
from datetime import datetime
from pathlib import Path
from typing import Any

ITEM_ID="GEN-PROD-033"
STATUSES={"VERIFIED","PARTIALLY_VERIFIED","DISPUTED","UNVERIFIED","INSUFFICIENT_EVIDENCE"}
SOURCE_STATES={"available","restricted","unavailable","not_checked"}

def text(v:Any,k:str)->str:
    if not isinstance(v,str) or not v.strip(): raise ValueError(f"{k}: non-empty string required")
    return v.strip()

def strings(v:Any,k:str)->list[str]:
    if not isinstance(v,list) or any(not isinstance(x,str) or not x.strip() for x in v): raise ValueError(f"{k}: string list required")
    out=[x.strip() for x in v]
    if len(out)!=len(set(out)): raise ValueError(f"{k}: duplicate values")
    return out

def timestamp(v:Any,k:str)->str:
    s=text(v,k)
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:Z|[+-]\d{2}:\d{2})",s): raise ValueError(f"{k}: timezone-aware ISO-8601 required")
    try: d=datetime.fromisoformat(s.replace("Z","+00:00"))
    except ValueError as e: raise ValueError(f"{k}: invalid timestamp") from e
    if d.utcoffset() is None: raise ValueError(f"{k}: timezone required")
    return s

def compile_fact_check(brief:dict[str,Any])->dict[str,Any]:
    if not isinstance(brief,dict): raise ValueError("brief must be an object")
    allowed={"project_id","fact_check_reviewed","team_member_ids","claims","sources","assessments","synthesis","decision"}
    if set(brief)-allowed: raise ValueError(f"unknown fields: {sorted(set(brief)-allowed)}")
    project=text(brief.get("project_id"),"project_id")
    reviewed=brief.get("fact_check_reviewed")
    if not isinstance(reviewed,bool): raise ValueError("fact_check_reviewed must be boolean")
    team=set(strings(brief.get("team_member_ids"),"team_member_ids"))
    claims_raw=brief.get("claims"); sources_raw=brief.get("sources"); assessments_raw=brief.get("assessments")
    if not all(isinstance(x,list) for x in (claims_raw,sources_raw,assessments_raw)): raise ValueError("claims, sources and assessments must be arrays")
    missing=[]
    claims={}
    for i,c in enumerate(claims_raw):
        if not isinstance(c,dict): raise ValueError(f"claims[{i}] must be object")
        if set(c)!={"claim_id","statement","context","importance","source_ids"}: raise ValueError(f"claims[{i}]: invalid fields")
        cid=text(c["claim_id"],"claim_id")
        if cid in claims: raise ValueError(f"duplicate claim_id: {cid}")
        importance=text(c["importance"],"importance")
        if importance not in {"critical","high","medium","low"}: raise ValueError("invalid importance")
        claims[cid]={**c,"claim_id":cid,"statement":text(c["statement"],"statement"),"context":text(c["context"],"context"),"source_ids":strings(c["source_ids"],"source_ids")}
        if not claims[cid]["source_ids"]: missing.append(f"{cid}.source_ids")
    sources={}
    for i,s in enumerate(sources_raw):
        if not isinstance(s,dict) or set(s)!={"source_id","title","creator","source_type","url","accessed_at","access_status","notes"}: raise ValueError(f"sources[{i}]: invalid structure")
        sid=text(s["source_id"],"source_id")
        if sid in sources: raise ValueError(f"duplicate source_id: {sid}")
        url=s["url"]
        if url is not None and (not isinstance(url,str) or not re.match(r"^https?://",url,re.I)): raise ValueError(f"{sid}: URL must be HTTP(S)")
        accessed=s["accessed_at"]
        if accessed is not None: accessed=timestamp(accessed,f"{sid}.accessed_at")
        state=text(s["access_status"],"access_status")
        if state not in SOURCE_STATES: raise ValueError(f"{sid}: invalid access_status")
        sources[sid]={**s,"source_id":sid,"title":text(s["title"],"title"),"creator":text(s["creator"],"creator"),"url":url,"accessed_at":accessed,"access_status":state,"notes":str(s["notes"])}
    for cid,c in claims.items():
        for sid in c["source_ids"]:
            if sid not in sources: raise ValueError(f"{cid}: unknown source {sid}")
    assessments={}
    for i,a in enumerate(assessments_raw):
        required={"assessment_id","claim_id","reviewer_id","reviewed_at","status","source_ids","methodology","independence","directness","currency","limitations","rationale"}
        if not isinstance(a,dict) or set(a)!=required: raise ValueError(f"assessments[{i}]: invalid structure")
        aid=text(a["assessment_id"],"assessment_id")
        if aid in assessments: raise ValueError(f"duplicate assessment_id: {aid}")
        cid=text(a["claim_id"],"claim_id"); reviewer=text(a["reviewer_id"],"reviewer_id")
        if cid not in claims: raise ValueError(f"{aid}: unknown claim")
        if reviewer not in team: raise ValueError(f"{aid}: reviewer not in roster")
        status=text(a["status"],"status")
        if status not in STATUSES: raise ValueError(f"{aid}: invalid status")
        aids=strings(a["source_ids"],"assessment.source_ids")
        if not aids: raise ValueError(f"{aid}: at least one source required")
        for sid in aids:
            if sid not in sources or sources[sid]["access_status"]=="unavailable": raise ValueError(f"{aid}: source missing or unavailable: {sid}")
            if sid not in claims[cid]["source_ids"]:
                if not claims[cid]["source_ids"]: missing.append(f"{cid}.source_ids_empty")
                else: raise ValueError(f"{aid}: source {sid} is not declared for claim {cid}")
        dimensions=[text(a[k],k) for k in ("methodology","independence","directness","currency")]
        if any(x not in {"strong","moderate","weak","unknown","not_applicable"} for x in dimensions): raise ValueError(f"{aid}: invalid evidence dimension")
        limitations=strings(a["limitations"],"limitations")
        if not limitations: missing.append(f"{aid}.limitations")
        assessments[aid]={**a,"assessment_id":aid,"claim_id":cid,"reviewer_id":reviewer,"reviewed_at":timestamp(a["reviewed_at"],"reviewed_at"),"source_ids":sorted(aids),"limitations":limitations}
    claim_results=[]
    for cid,c in sorted(claims.items()):
        related=[a for a in assessments.values() if a["claim_id"]==cid]
        if not related: missing.append(f"{cid}.assessment")
        statuses={a["status"] for a in related}
        status="INSUFFICIENT_EVIDENCE" if not related else ("DISPUTED" if "DISPUTED" in statuses or ("VERIFIED" in statuses and "UNVERIFIED" in statuses) else sorted(statuses)[0] if len(statuses)==1 else "PARTIALLY_VERIFIED")
        claim_results.append({"claim_id":cid,"statement":c["statement"],"status":status,"assessment_ids":sorted(a["assessment_id"] for a in related)})
    synthesis=brief.get("synthesis")
    if not isinstance(synthesis,dict) or set(synthesis)!={"conflicts","gaps","recommendations"}: raise ValueError("synthesis requires conflicts, gaps, recommendations")
    normalized={k:strings(synthesis[k],f"synthesis.{k}") for k in ("conflicts","gaps","recommendations")}
    if not normalized["gaps"]: missing.append("synthesis.gaps")
    if not reviewed: missing.append("fact_check_reviewed")
    status="NEEDS_INPUT" if missing or not claims or not sources else "READY_FOR_APPROVAL"
    out={"item_id":ITEM_ID,"project_id":project,"claims":claim_results,"sources":[sources[k] for k in sorted(sources)],"assessments":[assessments[k] for k in sorted(assessments)],"synthesis":normalized,"claim_count":len(claims),"source_count":len(sources),"assessment_count":len(assessments),"status":status,"missing_fields":sorted(set(missing)),"requires_human_approval":True,"warnings":["Assessments are human judgements; source truth and identity are not independently verified."]}
    decision=brief.get("decision")
    if decision is not None:
        if not isinstance(decision,dict) or set(decision)-{"status","approved_by","approved_at"}: raise ValueError("invalid decision")
        if decision.get("status")=="APPROVED" and status=="READY_FOR_APPROVAL":
            approver=text(decision.get("approved_by"),"approved_by")
            if approver not in team: raise ValueError("approver not in roster")
            out["status"]="LOCKED"; out["approval"]={"status":"APPROVED","approved_by":approver,"approved_at":timestamp(decision.get("approved_at"),"approved_at")}
        elif decision.get("status") not in {"PENDING","REJECTED","APPROVED",None}: raise ValueError("invalid decision status")
    raw=json.dumps(out,ensure_ascii=False,sort_keys=True,separators=(",",":"))
    out["manifest_sha256"]=hashlib.sha256(raw.encode()).hexdigest()
    return out

def main(argv=None)->int:
    p=argparse.ArgumentParser(); p.add_argument("input",type=Path); p.add_argument("--output",type=Path); a=p.parse_args(argv)
    try: result=compile_fact_check(json.loads(a.input.read_text(encoding="utf-8")))
    except (OSError,ValueError,json.JSONDecodeError) as e: print(f"ERROR: {e}",file=sys.stderr); return 2
    data=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
    if a.output: a.output.parent.mkdir(parents=True,exist_ok=True); a.output.write_text(data,encoding="utf-8")
    else: sys.stdout.write(data)
    return 0
if __name__=="__main__": raise SystemExit(main())
