#!/usr/bin/env python3
"""GEN-PROD-053: compile a distinctive, reviewable creative concept from an author-selected central idea."""
from __future__ import annotations
import argparse,hashlib,json,sys
from pathlib import Path
def req(v,k):
 if not isinstance(v,str) or not v.strip():raise ValueError(f"{k}: non-empty string required")
 return v.strip()
def compile_creative_concept(data):
 if not isinstance(data,dict):raise ValueError("input must be object")
 required={"central_idea_package","selected_candidate_id","author_inputs","author","reviewer"}
 if set(data)!=required:raise ValueError(f"input fields must be exactly {sorted(required)}")
 pkg=data["central_idea_package"]
 if not isinstance(pkg,dict) or pkg.get("item_id")!="GEN-PROD-052":raise ValueError("central_idea_package must be GEN-PROD-052 output")
 if pkg.get("decision_status")!="AUTHOR_REVIEW_REQUIRED":raise ValueError("central idea package has invalid decision status")
 selected=req(data["selected_candidate_id"],"selected_candidate_id")
 candidates=pkg.get("central_idea_candidates")
 if not isinstance(candidates,list):raise ValueError("central idea candidates required")
 matches=[x for x in candidates if isinstance(x,dict) and x.get("candidate_id")==selected]
 if len(matches)!=1:raise ValueError("selected candidate must identify exactly one candidate")
 candidate=matches[0]
 if selected not in {x.get("candidate_id") for x in candidates}:raise ValueError("selected candidate not in package")
 ai=data["author_inputs"]
 if not isinstance(ai,dict):raise ValueError("author_inputs must be object")
 fields={"theme","dramatic_question","protagonist","protagonist_want","protagonist_need","opposition","stakes","distinctive_mechanism","world_rule","emotional_promise","visual_signature","ending_direction","originality_comparison"}
 if set(ai)!=fields:raise ValueError(f"author_inputs fields must be exactly {sorted(fields)}")
 clean={k:req(v,k) for k,v in ai.items()}
 author=req(data["author"],"author");reviewer=req(data["reviewer"],"reviewer")
 if author==reviewer:raise ValueError("author and reviewer must be different people")
 unique_dimensions=["distinctive_mechanism","world_rule","visual_signature","originality_comparison"]
 if len({clean[k].casefold() for k in unique_dimensions})<4:raise ValueError("distinctive mechanism, world rule, visual signature and originality comparison must be independently specified")
 concept={"item_id":"GEN-PROD-053","project_id":pkg.get("project_id"),"central_idea_package_sha256":pkg.get("central_idea_sha256"),"selected_candidate_id":selected,"central_idea_statement":req(candidate.get("candidate_statement"),"candidate_statement"),"theme":clean["theme"],"dramatic_question":clean["dramatic_question"],"protagonist":{"identity":clean["protagonist"],"want":clean["protagonist_want"],"need":clean["protagonist_need"]},"opposition":clean["opposition"],"stakes":clean["stakes"],"distinctive_mechanism":clean["distinctive_mechanism"],"world_rule":clean["world_rule"],"emotional_promise":clean["emotional_promise"],"visual_signature":clean["visual_signature"],"ending_direction":clean["ending_direction"],"originality_comparison":clean["originality_comparison"],"author":author,"independent_reviewer":reviewer,"concept_status":"DRAFT_FOR_ORIGINALITY_AND_CREATIVE_REVIEW","approval_status":"NOT_APPROVED","review_gates":["Compare the concept against identified prior works and document similarities/differences.","Check that the distinctive mechanism is essential to the central idea, not decorative novelty.","Verify internal coherence between protagonist want/need, opposition, stakes and ending direction.","Check research, rights, attribution and production constraints before approval.","Record reviewer findings and author decision; rejection and revision must preserve prior versions."],"guardrails":["A uniqueness claim is not proven by this compiler.","Originality comparison is an author-supplied research prompt, not legal clearance.","The selected central idea is a human choice; the rank from GEN-PROD-052 is not an approval.","All factual premises must retain upstream claim and reference provenance.","The concept remains a draft until independent review and explicit author approval."]}
 concept["creative_concept_sha256"]=hashlib.sha256(json.dumps(concept,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 return concept
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("input",type=Path);p.add_argument("-o","--output",type=Path);a=p.parse_args(argv)
 try:
  result=json.dumps(compile_creative_concept(json.loads(a.input.read_text(encoding="utf-8"))),ensure_ascii=False,indent=2)+"\n"
  if a.output:a.output.write_text(result,encoding="utf-8")
  else:sys.stdout.write(result)
  return 0
 except (OSError,ValueError,json.JSONDecodeError) as e:print("GEN-PROD-053 ERROR:",e,file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
