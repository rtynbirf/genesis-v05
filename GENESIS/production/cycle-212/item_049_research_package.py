#!/usr/bin/env python3
"""GEN-PROD-049: compile a traceable research package from source and claim ledgers."""
from __future__ import annotations
import argparse,hashlib,json,sys
from pathlib import Path
from datetime import date
def req(v,k):
 if not isinstance(v,str) or not v.strip():raise ValueError(f"{k}: non-empty string required")
 return v.strip()
def arr(v,k,empty=False):
 if not isinstance(v,list) or any(not isinstance(x,str) or not x.strip() for x in v):raise ValueError(f"{k}: string array required")
 if len(v)!=len(set(v)):raise ValueError(f"{k}: duplicate values")
 out=sorted(x.strip() for x in v)
 if not out and not empty:raise ValueError(f"{k}: at least one value required")
 return out
def compile_research_package(data):
 if not isinstance(data,dict):raise ValueError("input must be object")
 required={"project_id","research_brief","objectives","research_questions","constraints","deliverables","owner","reviewer","due_date","reference_library","claim_ledger"}
 if set(data)!=required:raise ValueError(f"input fields must be exactly {sorted(required)}")
 pid=req(data["project_id"],"project_id")
 brief=req(data["research_brief"],"research_brief")
 objectives=arr(data["objectives"],"objectives")
 questions=arr(data["research_questions"],"research_questions")
 constraints=arr(data["constraints"],"constraints",True)
 deliverables=arr(data["deliverables"],"deliverables")
 owner=req(data["owner"],"owner");reviewer=req(data["reviewer"],"reviewer")
 try:due=date.fromisoformat(req(data["due_date"],"due_date")).isoformat()
 except ValueError:raise ValueError("due_date: ISO date required")
 refs=data["reference_library"];claims=data["claim_ledger"]
 if not isinstance(refs,dict) or not isinstance(claims,dict):raise ValueError("reference_library and claim_ledger must be objects")
 if refs.get("project_id")!=pid or claims.get("project_id")!=pid:raise ValueError("project_id mismatch across research inputs")
 ref_rows=refs.get("references");claim_rows=claims.get("claims")
 if not isinstance(ref_rows,list) or not isinstance(claim_rows,list):raise ValueError("source and claim collections must be arrays")
 ref_by={r.get("reference_id"):r for r in ref_rows if isinstance(r,dict)}
 claim_by={c.get("claim_id"):c for c in claim_rows if isinstance(c,dict)}
 if len(ref_by)!=len(ref_rows) or len(claim_by)!=len(claim_rows):raise ValueError("duplicate or malformed source/claim IDs")
 source_map={};source_gaps=[]
 for rid,r in sorted(ref_by.items()):
  if not rid:raise ValueError("reference missing reference_id")
  status=r.get("source_status")
  source_map[rid]={"title":r.get("title"),"creator":r.get("creator"),"kind":r.get("kind"),"url":r.get("canonical_url") or r.get("source_url"),"status":status,"claim_ids":sorted(r.get("claim_ids",[]))}
  if status!="verified":source_gaps.append(f"{rid}:source_{status or 'status_missing'}")
 claim_map={};contradictions=[];claim_gaps=[]
 for cid,c in sorted(claim_by.items()):
  if not cid:raise ValueError("claim missing claim_id")
  supports=arr(c.get("supporting_reference_ids",[]),f"{cid}.supporting_reference_ids",True)
  opposes=arr(c.get("contradicting_reference_ids",[]),f"{cid}.contradicting_reference_ids",True)
  unknown=(set(supports)|set(opposes))-set(ref_by)
  if unknown:raise ValueError(f"{cid}: unknown reference IDs {sorted(unknown)}")
  status=c.get("status")
  claim_map[cid]={"statement":c.get("statement"),"status":status,"supporting_reference_ids":supports,"contradicting_reference_ids":opposes,"owner":c.get("owner"),"reviewer":c.get("reviewer"),"scope":c.get("scope"),"limitations":c.get("limitations",[])}
  if status=="DISPUTED" or (supports and opposes):contradictions.append({"claim_id":cid,"supporting":supports,"contradicting":opposes})
  if status!="FACT":claim_gaps.append(f"{cid}:claim_{status or 'status_missing'}")
  if status=="FACT" and not supports:raise ValueError(f"{cid}: FACT has no supporting source")
 unlinked=[rid for rid,r in ref_by.items() if not r.get("claim_ids")]
 orphan_claims=[cid for cid,c in claim_by.items() if not c.get("supporting_reference_ids") and c.get("status")=="FACT"]
 if orphan_claims:raise ValueError(f"FACT claims lack supporting references: {sorted(orphan_claims)}")
 gaps=sorted(set(source_gaps+claim_gaps+([f"unlinked_sources:{','.join(sorted(unlinked))}"] if unlinked else [])))
 status="READY_FOR_REVIEW" if ref_rows and claim_rows and not gaps and not contradictions else "INCOMPLETE"
 package={"item_id":"GEN-PROD-049","project_id":pid,"research_brief":brief,"objectives":objectives,"research_questions":questions,"constraints":constraints,"deliverables":deliverables,"owner":owner,"reviewer":reviewer,"due_date":due,"source_map":source_map,"claim_map":claim_map,"contradictions":contradictions,"evidence_coverage":{"reference_count":len(ref_rows),"claim_count":len(claim_rows),"verified_sources":sum(r.get("source_status")=="verified" for r in ref_rows),"fact_claims":sum(c.get("status")=="FACT" for c in claim_rows),"non_fact_claims":sum(c.get("status")!="FACT" for c in claim_rows)},"unlinked_reference_ids":sorted(unlinked),"gaps":gaps,"status":status,"next_actions":["Resolve every source and claim gap before treating the package as complete.","Investigate each contradiction using primary sources or additional evidence.","Review scope, limitations, and rights records before using research in production.","Record reviewer approval and preserve the package hash with downstream deliverables."],"invariants":["No hypothesis or disputed claim is rewritten as a fact.","Every FACT claim must have a supporting reference in the supplied library.","Source and claim records are copied as traceable references, not independently verified by this compiler.","An incomplete package cannot be represented as research-complete."],"limitations":["No external source retrieval or fact-checking is performed.","Reference statuses and claim statuses are inherited from upstream human-reviewed ledgers.","This package is a planning and traceability artifact, not legal or scientific certification."]}
 package["research_package_sha256"]=hashlib.sha256(json.dumps(package,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 return package
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("input",type=Path);p.add_argument("-o","--output",type=Path);a=p.parse_args(argv)
 try:
  result=json.dumps(compile_research_package(json.loads(a.input.read_text(encoding="utf-8"))),ensure_ascii=False,indent=2)+"\n"
  if a.output:a.output.write_text(result,encoding="utf-8")
  else:sys.stdout.write(result)
  return 0
 except (OSError,ValueError,json.JSONDecodeError) as e:print("GEN-PROD-049 ERROR:",e,file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
