#!/usr/bin/env python3
"""GEN-PROD-048: track established facts, hypotheses, and disputed claims without status inflation."""
from __future__ import annotations
import argparse,hashlib,json,sys
from pathlib import Path
from datetime import date
STATUSES={"FACT","HYPOTHESIS","DISPUTED","REJECTED","UNKNOWN"}
def req(v,k):
 if not isinstance(v,str) or not v.strip():raise ValueError(f"{k}: non-empty string required")
 return v.strip()
def arr(v,k,empty=False):
 if not isinstance(v,list) or any(not isinstance(x,str) or not x.strip() for x in v):raise ValueError(f"{k}: string array required")
 if len(v)!=len(set(v)):raise ValueError(f"{k}: duplicate values")
 out=sorted(x.strip() for x in v)
 if not out and not empty:raise ValueError(f"{k}: at least one value required")
 return out
def day(v,k):
 try:return date.fromisoformat(req(v,k)).isoformat()
 except ValueError:raise ValueError(f"{k}: ISO date required")
def compile_claim_ledger(data):
 if not isinstance(data,dict):raise ValueError("input must be object")
 if set(data)-{"project_id","team_member_ids","reference_ids","claims","review_completed","open_questions","decision"}:raise ValueError("unknown input fields")
 project=req(data.get("project_id"),"project_id")
 team=set(arr(data.get("team_member_ids"),"team_member_ids"))
 references=set(arr(data.get("reference_ids"),"reference_ids",True))
 if not isinstance(data.get("review_completed"),bool):raise ValueError("review_completed must be boolean")
 fields={"claim_id","statement","status","supporting_reference_ids","contradicting_reference_ids","reasoning","confidence","owner","reviewer","reviewed_at","next_review_at","scope","limitations","decision_note"}
 ledger={}
 for i,c in enumerate(data.get("claims",[])):
  if not isinstance(c,dict) or set(c)!=fields:raise ValueError(f"claims[{i}]: exact fields required")
  cid=req(c["claim_id"],"claim_id")
  if cid in ledger:raise ValueError("duplicate claim_id")
  if c["status"] not in STATUSES:raise ValueError("invalid claim status")
  supports=arr(c["supporting_reference_ids"],"supporting_reference_ids",True)
  contradicts=arr(c["contradicting_reference_ids"],"contradicting_reference_ids",True)
  if not set(supports+contradicts)<=references:raise ValueError("claim references must exist in reference_ids")
  if set(supports)&set(contradicts):raise ValueError("reference cannot support and contradict same claim")
  for k in ("reasoning","scope","decision_note"):
   if not isinstance(c[k],str) or not c[k].strip():raise ValueError(f"{k}: non-empty string required")
  limitations=arr(c["limitations"],"limitations",True)
  confidence=c["confidence"]
  if not isinstance(confidence,(int,float)) or isinstance(confidence,bool) or not 0<=confidence<=1:raise ValueError("confidence must be in [0,1]")
  owner=req(c["owner"],"owner");reviewer=req(c["reviewer"],"reviewer")
  if owner not in team or reviewer not in team:raise ValueError("owner and reviewer must be team members")
  reviewed=day(c["reviewed_at"],"reviewed_at")
  next_review=day(c["next_review_at"],"next_review_at")
  if next_review<reviewed:raise ValueError("next_review_at precedes reviewed_at")
  if c["status"]=="FACT" and (not supports or contradicts):raise ValueError("FACT requires supporting sources and no unresolved contradicting sources")
  if c["status"]=="HYPOTHESIS" and not c["reasoning"].strip():raise ValueError("HYPOTHESIS requires reasoning")
  if c["status"]=="DISPUTED" and not (supports and contradicts):raise ValueError("DISPUTED requires both supporting and contradicting sources")
  if c["status"]=="REJECTED" and not contradicts:raise ValueError("REJECTED requires contradicting evidence")
  if c["status"] in {"HYPOTHESIS","UNKNOWN"} and confidence>0.8:raise ValueError("hypothesis/unknown confidence cannot exceed 0.8")
  ledger[cid]={**c,"statement":req(c["statement"],"statement"),"supporting_reference_ids":supports,"contradicting_reference_ids":contradicts,"limitations":limitations,"reviewed_at":reviewed,"next_review_at":next_review}
 gaps=[]
 if not ledger:gaps.append("claims_missing")
 if not data["review_completed"]:gaps.append("review_not_completed")
 questions=arr(data.get("open_questions",[]),"open_questions",True)
 if questions:gaps.append("open_questions")
 for cid,c in ledger.items():
  if c["status"] in {"HYPOTHESIS","DISPUTED","UNKNOWN"}:gaps.append(f"{cid}:not_established_fact")
  if c["status"]=="REJECTED":gaps.append(f"{cid}:rejected_claim")
  if c["status"]=="FACT" and c["limitations"]:gaps.append(f"{cid}:fact_has_limitations")
 gaps=sorted(set(gaps))
 out={"item_id":"GEN-PROD-048","project_id":project,"claims":[ledger[k] for k in sorted(ledger)],"claim_count":len(ledger),"status_counts":{s:sum(c["status"]==s for c in ledger.values()) for s in sorted(STATUSES)},"fact_index":sorted(k for k,v in ledger.items() if v["status"]=="FACT"),"hypothesis_index":sorted(k for k,v in ledger.items() if v["status"]=="HYPOTHESIS"),"disputed_index":sorted(k for k,v in ledger.items() if v["status"]=="DISPUTED"),"rejected_index":sorted(k for k,v in ledger.items() if v["status"]=="REJECTED"),"gaps":gaps,"open_questions":questions,"status":"NEEDS_REVIEW" if gaps else "READY_FOR_APPROVAL","invariants":["HYPOTHESIS, DISPUTED, UNKNOWN, and REJECTED are never promoted to FACT automatically.","FACT requires at least one supporting reference and no unresolved contradicting reference.","Confidence is an assessment, not proof.","Every claim has a named owner, reviewer, review date, and next review date."],"warnings":["Reference IDs are checked against the supplied reference ID set; source content is not re-fetched or re-verified here.","FACT is a reviewed project classification, not a universal or immutable truth."],"requires_human_approval":True}
 d=data.get("decision")
 if d is not None:
  if not isinstance(d,dict) or set(d)!={"status","approved_by","approved_at"} or d["status"]!="APPROVED" or d["approved_by"] not in team:raise ValueError("invalid human approval")
  day(d["approved_at"],"approved_at")
  if gaps:raise ValueError("cannot approve ledger with unresolved gaps")
  out["decision"]=d;out["status"]="LOCKED"
 out["claim_ledger_sha256"]=hashlib.sha256(json.dumps(out,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 return out
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("input",type=Path);p.add_argument("-o","--output",type=Path);a=p.parse_args(argv)
 try:
  result=json.dumps(compile_claim_ledger(json.loads(a.input.read_text(encoding="utf-8"))),ensure_ascii=False,indent=2)+"\n"
  if a.output:a.output.write_text(result,encoding="utf-8")
  else:sys.stdout.write(result)
  return 0
 except (OSError,ValueError,json.JSONDecodeError) as e:print("GEN-PROD-048 ERROR:",e,file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
