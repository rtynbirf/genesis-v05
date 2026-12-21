#!/usr/bin/env python3
"""GEN-PROD-050: transfer reviewed research into a traceable creative development input."""
from __future__ import annotations
import argparse,hashlib,json,sys
from pathlib import Path
def req(v,k):
 if not isinstance(v,str) or not v.strip():raise ValueError(f"{k}: non-empty string required")
 return v.strip()
def arr(v,k,empty=False):
 if not isinstance(v,list) or any(not isinstance(x,str) or not x.strip() for x in v):raise ValueError(f"{k}: string array required")
 if len(v)!=len(set(v)):raise ValueError(f"{k}: duplicate values")
 out=sorted(x.strip() for x in v)
 if not out and not empty:raise ValueError(f"{k}: at least one value required")
 return out
def compile_creative_development_input(data):
 if not isinstance(data,dict):raise ValueError("input must be object")
 required={"project_id","research_package","reference_library","creative_brief","creative_objectives","medium","decision_owner","creative_lead","constraints"}
 if set(data)!=required:raise ValueError(f"input fields must be exactly {sorted(required)}")
 pid=req(data["project_id"],"project_id")
 rp=data["research_package"];rl=data["reference_library"]
 if not isinstance(rp,dict) or not isinstance(rl,dict):raise ValueError("research_package and reference_library must be objects")
 if rp.get("project_id")!=pid or rl.get("project_id")!=pid:raise ValueError("project_id mismatch")
 if rp.get("item_id")!="GEN-PROD-049":raise ValueError("research_package must be GEN-PROD-049 output")
 if rp.get("status")!="READY_FOR_REVIEW":raise ValueError("research package must be READY_FOR_REVIEW; incomplete research cannot be promoted")
 if rp.get("gaps") or rp.get("contradictions"):raise ValueError("research package contains unresolved gaps or contradictions")
 if not isinstance(rp.get("source_map"),dict) or not isinstance(rp.get("claim_map"),dict):raise ValueError("research package source_map and claim_map required")
 ref_rows=rl.get("references")
 if not isinstance(ref_rows,list):raise ValueError("reference_library.references must be array")
 refs={r.get("reference_id"):r for r in ref_rows if isinstance(r,dict)}
 if len(refs)!=len(ref_rows):raise ValueError("duplicate or malformed reference records")
 if set(rp["source_map"])-set(refs):raise ValueError("research package references missing from reference library")
 brief=req(data["creative_brief"],"creative_brief")
 objectives=arr(data["creative_objectives"],"creative_objectives")
 medium=req(data["medium"],"medium")
 owner=req(data["decision_owner"],"decision_owner");lead=req(data["creative_lead"],"creative_lead")
 constraints=arr(data["constraints"],"constraints",True)
 facts=[];hypotheses=[];disputes=[];source_ids=set();rights=[]
 for cid,c in sorted(rp["claim_map"].items()):
  if not isinstance(c,dict):raise ValueError(f"{cid}: malformed claim")
  status=c.get("status");supports=arr(c.get("supporting_reference_ids",[]),f"{cid}.supporting_reference_ids",True);opposes=arr(c.get("contradicting_reference_ids",[]),f"{cid}.contradicting_reference_ids",True)
  if not set(supports+opposes)<=set(refs):raise ValueError(f"{cid}: claim references absent from library")
  record={"claim_id":cid,"statement":req(c.get("statement"),f"{cid}.statement"),"scope":c.get("scope"),"limitations":c.get("limitations",[]),"supporting_reference_ids":supports,"contradicting_reference_ids":opposes}
  source_ids.update(supports+opposes)
  if status=="FACT":
   if not supports or opposes:raise ValueError(f"{cid}: FACT must have supporting and no contradicting sources")
   facts.append(record)
  elif status in {"HYPOTHESIS","UNKNOWN"}:hypotheses.append({**record,"status":status,"must_not_be_presented_as_fact":True})
  elif status in {"DISPUTED","REJECTED"}:disputes.append({**record,"status":status,"must_not_be_presented_as_fact":True})
  else:raise ValueError(f"{cid}: unsupported claim status")
 for rid in sorted(source_ids):
  r=refs[rid]
  if r.get("source_status")!="verified":raise ValueError(f"{rid}: non-verified source cannot enter creative evidence input")
  rights_record=r.get("rights_record_id")
  rights.append({"reference_id":rid,"title":r.get("title"),"creator":r.get("creator"),"publisher":r.get("publisher"),"canonical_url":r.get("canonical_url"),"attribution":r.get("attribution"),"rights_record_id":rights_record,"quoted_material":r.get("quoted_material"),"rights_clearance":"REQUIRES_RIGHTS_REVIEW" if not rights_record else "RECORD_LINKED_NOT_CLEARED"})
 sources=sorted(source_ids)
 out={"item_id":"GEN-PROD-050","project_id":pid,"creative_brief":brief,"creative_objectives":objectives,"medium":medium,"decision_owner":owner,"creative_lead":lead,"creative_constraints":constraints,"research_package_sha256":rp.get("research_package_sha256"),"verified_facts":facts,"hypotheses_and_unknowns":hypotheses,"disputed_or_rejected_claims":disputes,"reference_provenance":[{"reference_id":rid,"source":rp["source_map"][rid]} for rid in sources],"rights_and_attribution":rights,"transfer_summary":{"fact_count":len(facts),"hypothesis_unknown_count":len(hypotheses),"disputed_rejected_count":len(disputes),"source_count":len(sources),"rights_review_required":sum(x["rights_clearance"]!="RECORD_LINKED_NOT_CLEARED" for x in rights)},"creative_decision_rules":["Only verified FACT claims may be treated as established research inputs, and only within their recorded scope and limitations.","Hypotheses and unknowns must remain visibly labelled and cannot be stated as facts.","Disputed and rejected claims must not be used as settled premises.","A linked rights record is not proof of clearance; legal approval remains separate.","Every creative decision derived from research must retain claim_id and reference_id provenance."],"handoff_status":"READY_FOR_CREATIVE_REVIEW","requires_human_creative_approval":True,"requires_rights_review":any(x["rights_clearance"]!="RECORD_LINKED_NOT_CLEARED" for x in rights),"limitations":["The compiler transfers upstream statuses; it does not independently verify sources, facts, licences, or ownership.","Creative interpretation and final selection remain human decisions."]}
 out["creative_input_sha256"]=hashlib.sha256(json.dumps(out,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 return out
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("input",type=Path);p.add_argument("-o","--output",type=Path);a=p.parse_args(argv)
 try:
  result=json.dumps(compile_creative_development_input(json.loads(a.input.read_text(encoding="utf-8"))),ensure_ascii=False,indent=2)+"\n"
  if a.output:a.output.write_text(result,encoding="utf-8")
  else:sys.stdout.write(result)
  return 0
 except (OSError,ValueError,json.JSONDecodeError) as e:print("GEN-PROD-050 ERROR:",e,file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
