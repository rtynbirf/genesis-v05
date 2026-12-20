#!/usr/bin/env python3
"""GEN-PROD-051: generate traceable first-pass creative idea seeds."""
from __future__ import annotations
import argparse,hashlib,json,sys
from pathlib import Path
def req(v,k):
 if not isinstance(v,str) or not v.strip():raise ValueError(f"{k}: non-empty string required")
 return v.strip()
def compile_initial_ideas(data):
 if not isinstance(data,dict):raise ValueError("input must be object")
 required={"creative_input","idea_count","generation_modes","author"}
 if set(data)!=required:raise ValueError(f"input fields must be exactly {sorted(required)}")
 ci=data["creative_input"]
 if not isinstance(ci,dict) or ci.get("item_id")!="GEN-PROD-050":raise ValueError("creative_input must be GEN-PROD-050 output")
 if ci.get("handoff_status")!="READY_FOR_CREATIVE_REVIEW":raise ValueError("creative handoff is not ready")
 if ci.get("requires_human_creative_approval") is not True:raise ValueError("human approval gate missing")
 try:n=int(data["idea_count"])
 except (TypeError,ValueError):raise ValueError("idea_count must be integer")
 if isinstance(data["idea_count"],bool) or n<3 or n>30:raise ValueError("idea_count must be between 3 and 30")
 modes=data["generation_modes"]
 if not isinstance(modes,list) or not modes or any(x not in {"character_driven","world_driven","conflict_driven","image_driven","emotion_driven","form_driven"} for x in modes):raise ValueError("generation_modes must contain supported modes")
 if len(modes)!=len(set(modes)):raise ValueError("generation_modes must be unique")
 author=req(data["author"],"author")
 brief=req(ci.get("creative_brief"),"creative_brief")
 objectives=ci.get("creative_objectives")
 if not isinstance(objectives,list) or not objectives:raise ValueError("creative objectives required")
 facts=ci.get("verified_facts",[]);hyps=ci.get("hypotheses_and_unknowns",[]);disputes=ci.get("disputed_or_rejected_claims",[])
 if not all(isinstance(x,list) for x in (facts,hyps,disputes)):raise ValueError("creative input claim sections must be arrays")
 constraints=ci.get("creative_constraints",[])
 modes=list(modes);ideas=[]
 patterns={
 "character_driven":("A character faces a choice that tests {objective}.","The protagonist's unusual ability creates a cost that reshapes {objective}."),
 "world_driven":("A world governed by a visible rule makes {objective} difficult.","A familiar place changes when one hidden system is revealed, reframing {objective}."),
 "conflict_driven":("Two legitimate goals collide around {objective}, forcing a consequential choice.","A small disagreement escalates into a conflict that exposes the stakes of {objective}."),
 "image_driven":("A recurring visual image transforms as {objective} develops.","An impossible visual event becomes the starting point for {objective}."),
 "emotion_driven":("A relationship changes through a sequence of actions expressing {objective}.","A character pursues {objective} while concealing the emotion that drives them."),
 "form_driven":("The structure itself embodies {objective} through repetition and variation.","A story told through changing perspectives reveals different sides of {objective}.")}
 objective_text=[req(x,"objective") for x in objectives]
 for i in range(n):
  mode=modes[i%len(modes)];pattern=patterns[mode][(i//len(modes))%2];objective=objective_text[i%len(objective_text)]
  premise=pattern.format(objective=objective)
  support=facts[i%len(facts)] if facts else None
  idea={"idea_id":f"IDEA-{i+1:03d}","generation_mode":mode,"working_title":f"Initial concept {i+1:02d}","premise":premise,"objective_anchor":objective,"research_basis":({"claim_id":support.get("claim_id"),"reference_ids":support.get("supporting_reference_ids",[]),"status":"FACT"} if support else None),"hypothesis_prompts":[{"claim_id":x.get("claim_id"),"status":x.get("status"),"statement":x.get("statement"),"must_be_validated_before_factual_use":True} for x in hyps],"excluded_disputed_claim_ids":[x.get("claim_id") for x in disputes],"constraints_preserved":constraints,"creative_brief_context":brief,"development_status":"UNSELECTED_IDEA_SEED","selection_required":True}
  ideas.append(idea)
 out={"item_id":"GEN-PROD-051","project_id":ci.get("project_id"),"creative_input_sha256":ci.get("creative_input_sha256"),"author":author,"generation_method":"deterministic_mode_objective_rotation_v1","ideas":ideas,"diversity_report":{"requested_count":n,"generated_count":len(ideas),"modes_used":sorted(set(x["generation_mode"] for x in ideas)),"unique_premises":len(set(x["premise"] for x in ideas))},"guardrails":["Idea seeds are proposals, not approved concepts.","No generated premise is represented as a research fact.","Only explicitly linked FACT claims appear as research basis.","Hypotheses remain labelled and require validation before factual use.","Disputed and rejected claims are excluded as settled premises.","Human creative selection and originality review are required."],"approval_status":"NOT_APPROVED","next_step":"GEN-PROD-052"}
 out["ideas_sha256"]=hashlib.sha256(json.dumps(out,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 return out
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("input",type=Path);p.add_argument("-o","--output",type=Path);a=p.parse_args(argv)
 try:
  result=json.dumps(compile_initial_ideas(json.loads(a.input.read_text(encoding="utf-8"))),ensure_ascii=False,indent=2)+"\n"
  if a.output:a.output.write_text(result,encoding="utf-8")
  else:sys.stdout.write(result)
  return 0
 except (OSError,ValueError,json.JSONDecodeError) as e:print("GEN-PROD-051 ERROR:",e,file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
