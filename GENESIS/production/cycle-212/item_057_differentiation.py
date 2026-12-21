#!/usr/bin/env python3
"""GEN-PROD-057: structure and evidence a work's distinctive differentiation."""
from __future__ import annotations
import argparse,hashlib,json,sys
from pathlib import Path
def req(v,k):
 if not isinstance(v,str) or not v.strip(): raise ValueError(f"{k}: non-empty string required")
 return v.strip()
def compile_differentiation(data):
 if not isinstance(data,dict): raise ValueError("input must be object")
 if set(data)!={"conflict_package","differentiation_inputs","author","reviewer"}: raise ValueError("input fields must be exactly conflict_package, differentiation_inputs, author, reviewer")
 up=data["conflict_package"]
 if not isinstance(up,dict) or up.get("item_id")!="GEN-PROD-056": raise ValueError("conflict_package must be GEN-PROD-056 output")
 if up.get("approval_status")!="NOT_APPROVED": raise ValueError("upstream conflict package must remain an explicit reviewable draft")
 di=data["differentiation_inputs"]
 fields={"distinctive_premise","distinctive_conflict","world_or_setting_signature","character_relationship_signature","narrative_form_signature","emotional_signature","visual_or_aesthetic_signature","audience_promise","reference_projects","comparison_dimensions","claimed_differences","supporting_evidence","known_similarities","uncertainties","search_scope"}
 if not isinstance(di,dict) or set(di)!=fields: raise ValueError(f"differentiation_inputs fields must be exactly {sorted(fields)}")
 clean={k:req(v,k) for k,v in di.items() if k not in {"reference_projects","comparison_dimensions","claimed_differences","supporting_evidence","known_similarities","uncertainties"}}
 refs=di["reference_projects"];dims=di["comparison_dimensions"];claims=di["claimed_differences"];evidence=di["supporting_evidence"]
 if not isinstance(refs,list) or not refs or any(not isinstance(x,dict) or set(x)!={"reference_id","title","creator_or_source"} or any(not isinstance(v,str) or not v.strip() for v in x.values()) for x in refs): raise ValueError("reference_projects must contain identified references with title and creator_or_source")
 if len({x["reference_id"] for x in refs})!=len(refs): raise ValueError("reference_id values must be unique")
 if not isinstance(dims,list) or len(dims)<3 or any(not isinstance(x,str) or not x.strip() for x in dims) or len({x.casefold() for x in dims})!=len(dims): raise ValueError("comparison_dimensions must contain at least three unique dimensions")
 if not isinstance(claims,list) or not claims: raise ValueError("claimed_differences must be a non-empty list")
 refids={x["reference_id"] for x in refs};seen=set()
 for c in claims:
  if not isinstance(c,dict) or set(c)!={"dimension","work_feature","reference_id","difference_explanation","confidence"}: raise ValueError("each claimed difference must have exact required fields")
  for k,v in c.items():
   if not isinstance(v,str) or not v.strip(): raise ValueError(f"claimed difference {k} must be non-empty string")
  if c["dimension"] not in dims or c["reference_id"] not in refids: raise ValueError("claim dimension or reference_id is not in comparison matrix")
  if c["confidence"] not in {"LOW","MEDIUM","HIGH"}: raise ValueError("confidence must be LOW, MEDIUM or HIGH")
  key=(c["dimension"],c["reference_id"])
  if key in seen: raise ValueError("duplicate claim for dimension/reference pair")
  seen.add(key)
 if not isinstance(evidence,list) or any(not isinstance(x,dict) or set(x)!={"claim_dimension","evidence_id","source","supports"} or any(not isinstance(v,str) or not v.strip() for v in x.values()) for x in evidence): raise ValueError("supporting_evidence must be a list of identified source records")
 if not isinstance(di["known_similarities"],list) or any(not isinstance(x,str) or not x.strip() for x in di["known_similarities"]): raise ValueError("known_similarities must be a list of non-empty strings")
 if not isinstance(di["uncertainties"],list) or any(not isinstance(x,str) or not x.strip() for x in di["uncertainties"]): raise ValueError("uncertainties must be a list of non-empty strings")
 author=req(data["author"],"author");reviewer=req(data["reviewer"],"reviewer")
 if author==reviewer: raise ValueError("author and independent reviewer must differ")
 evidence_dims={x["claim_dimension"] for x in evidence}
 result={"item_id":"GEN-PROD-057","project_id":up.get("project_id"),"upstream_conflict_sha256":up.get("conflict_system_sha256"),"distinctive_profile":{k:clean[k] for k in ("distinctive_premise","distinctive_conflict","world_or_setting_signature","character_relationship_signature","narrative_form_signature","emotional_signature","visual_or_aesthetic_signature","audience_promise")},"comparison_matrix":{"reference_projects":refs,"dimensions":dims,"claimed_differences":claims},"evidence_register":evidence,"evidence_coverage":{"claim_dimensions":len({c["dimension"] for c in claims}),"dimensions_with_supporting_evidence":len(evidence_dims),"unsupported_claim_dimensions":sorted({c["dimension"] for c in claims}-evidence_dims)},"known_similarities":di["known_similarities"],"uncertainties":di["uncertainties"],"search_scope":clean["search_scope"],"author":author,"independent_reviewer":reviewer,"differentiation_status":"DRAFT_FOR_COMPARATIVE_REVIEW","originality_verdict":"NOT_ESTABLISHED","approval_status":"NOT_APPROVED","review_gates":["Check reference selection, search scope, recency and source reliability; the comparison set is not the entire creative universe.","Check each claimed distinction against the cited source and compare like-for-like dimensions.","Record similarities and counterexamples; do not hide overlap to inflate differentiation.","Separate a genuinely distinctive combination from a claim that every individual element is unprecedented.","Require independent review and author approval before using differentiation claims publicly."],"guardrails":["A comparison matrix is bounded by the references and search scope supplied; it cannot prove global uniqueness or non-infringement.","Confidence labels are editorial assessments, not probabilities or evidence.","No aggregate originality score is calculated; a score cannot substitute for source-backed comparison.","Unverified claims remain claims and must not be presented as facts."]}
 result["differentiation_sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 return result
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("input",type=Path);p.add_argument("-o","--output",type=Path);a=p.parse_args(argv)
 try:
  result=json.dumps(compile_differentiation(json.loads(a.input.read_text(encoding="utf-8"))),ensure_ascii=False,indent=2)+"\n"
  if a.output:a.output.write_text(result,encoding="utf-8")
  else:sys.stdout.write(result)
  return 0
 except (OSError,ValueError,json.JSONDecodeError) as e: print("GEN-PROD-057 ERROR:",e,file=sys.stderr);return 2
if __name__=="__main__": raise SystemExit(main())
