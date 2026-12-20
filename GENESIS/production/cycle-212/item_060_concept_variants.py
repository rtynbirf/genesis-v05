#!/usr/bin/env python3
"""GEN-PROD-060: compile several traceable alternative creative concepts."""
from __future__ import annotations
import argparse,hashlib,json,sys
from pathlib import Path
def req(v,k):
 if not isinstance(v,str) or not v.strip(): raise ValueError(f"{k}: non-empty string required")
 return v.strip()
def compile_concept_variants(data):
 if not isinstance(data,dict) or set(data)!={"synopsis_package","variant_brief","variants","author","reviewer"}: raise ValueError("invalid input contract")
 up=data["synopsis_package"]
 if not isinstance(up,dict) or up.get("item_id")!="GEN-PROD-059" or up.get("approval_status")!="NOT_APPROVED": raise ValueError("a reviewable GEN-PROD-059 synopsis is required")
 brief=data["variant_brief"];bf={"creative_goal","non_negotiable_elements","permitted_change_space","target_audience","format","constraints","variant_count_rationale"}
 if not isinstance(brief,dict) or set(brief)!=bf: raise ValueError("invalid variant_brief contract")
 brief={k:req(v,k) for k,v in brief.items()}
 fields={"variant_id","working_title","core_premise","central_idea","theme_expression","protagonist","protagonist_goal","opposing_force","central_conflict","world_and_setting","distinctive_mechanism","emotional_promise","visual_promise","logline","story_direction","ending_direction","tradeoffs","departure_from_source"}
 if not isinstance(data["variants"],list) or len(data["variants"])<3: raise ValueError("at least three variants required")
 variants=[];ids=set();premises=set()
 for i,v in enumerate(data["variants"]):
  if not isinstance(v,dict) or set(v)!=fields: raise ValueError(f"invalid variants[{i}] contract")
  x={k:req(z,f"variants[{i}].{k}") for k,z in v.items()}
  if x["variant_id"] in ids: raise ValueError("variant IDs must be unique")
  if x["core_premise"].casefold() in premises: raise ValueError("core premises must be textually distinct")
  ids.add(x["variant_id"]);premises.add(x["core_premise"].casefold());variants.append(x)
 author=req(data["author"],"author");reviewer=req(data["reviewer"],"reviewer")
 if author==reviewer: raise ValueError("author and independent reviewer must differ")
 result={"item_id":"GEN-PROD-060","project_id":up.get("project_id"),"upstream_synopsis_sha256":up.get("synopsis_sha256"),"source_synopsis_title":up.get("working_title"),"variant_brief":brief,"variant_count":len(variants),"variants":sorted(variants,key=lambda x:x["variant_id"]),"comparison_dimensions":["central idea","theme expression","protagonist and goal","central conflict","world and setting","distinctive mechanism","emotional promise","visual promise","story direction and ending","tradeoffs and departure from source"],"author":author,"independent_reviewer":reviewer,"selection_status":"NOT_SELECTED","approval_status":"NOT_APPROVED","review_gates":["Confirm every option addresses the same declared creative goal and respects non-negotiable elements.","Confirm options differ in premise and dramatic engine, not merely renamed characters or locations.","Trace each option to the upstream synopsis and explain what is retained, changed or discarded.","Check coherence between idea, conflict, world, visual promise and ending direction.","Identify production, audience, rights, research and continuity questions without inventing answers.","Preserve unconventional options; do not collapse the set into a premature winner.","Selection requires a separate documented decision by an authorized human."],"guardrails":["Compiles author-supplied alternatives; does not autonomously invent concepts, measure global originality or choose a winner.","Textual difference is not proof of substantive originality; comparative analysis belongs to GEN-PROD-061.","All options remain candidates until reviewed; none is silently promoted to canonical project truth."]}
 result["variants_sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 return result
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("input",type=Path);p.add_argument("-o","--output",type=Path);a=p.parse_args(argv)
 try:
  out=json.dumps(compile_concept_variants(json.loads(a.input.read_text(encoding="utf-8"))),ensure_ascii=False,indent=2)+"\n"
  if a.output:a.output.write_text(out,encoding="utf-8")
  else:sys.stdout.write(out)
  return 0
 except (OSError,ValueError,json.JSONDecodeError) as e: print("GEN-PROD-060 ERROR:",e,file=sys.stderr);return 2
if __name__=="__main__": raise SystemExit(main())
