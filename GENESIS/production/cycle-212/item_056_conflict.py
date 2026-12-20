#!/usr/bin/env python3
"""GEN-PROD-056: compile the dramatic problem and conflict system."""
from __future__ import annotations
import argparse,hashlib,json,sys
from pathlib import Path
def req(v,k):
 if not isinstance(v,str) or not v.strip(): raise ValueError(f"{k}: non-empty string required")
 return v.strip()
def compile_conflict(data):
 if not isinstance(data,dict): raise ValueError("input must be object")
 required={"principal_thought_package","conflict_inputs","author","reviewer"}
 if set(data)!=required: raise ValueError(f"input fields must be exactly {sorted(required)}")
 upstream=data["principal_thought_package"]
 if not isinstance(upstream,dict) or upstream.get("item_id")!="GEN-PROD-055": raise ValueError("principal_thought_package must be GEN-PROD-055 output")
 if upstream.get("approval_status")!="NOT_APPROVED": raise ValueError("upstream thought must remain an explicit reviewable draft")
 ci=data["conflict_inputs"]
 fields={"central_problem","external_conflict","internal_conflict","relational_conflict","systemic_conflict","protagonist_goal","opposing_force_goal","incompatible_goals","stakes","escalation_pattern","irreversible_choice","resolution_constraint","conflict_type"}
 if not isinstance(ci,dict) or set(ci)!=fields: raise ValueError(f"conflict_inputs fields must be exactly {sorted(fields)}")
 clean={k:req(v,k) for k,v in ci.items()}
 if clean["protagonist_goal"].casefold()==clean["opposing_force_goal"].casefold(): raise ValueError("protagonist and opposing force goals must differ")
 if clean["incompatible_goals"].casefold()==clean["protagonist_goal"].casefold(): raise ValueError("incompatible_goals must explain the incompatibility, not repeat one goal")
 author=req(data["author"],"author"); reviewer=req(data["reviewer"],"reviewer")
 if author==reviewer: raise ValueError("author and independent reviewer must differ")
 result={"item_id":"GEN-PROD-056","project_id":upstream.get("project_id"),"principal_thought_sha256":upstream.get("principal_thought_sha256"),"principal_thought_package_id":upstream.get("package_id"),"central_problem":clean["central_problem"],"conflict_type":clean["conflict_type"],"conflict_system":{"external":clean["external_conflict"],"internal":clean["internal_conflict"],"relational":clean["relational_conflict"],"systemic":clean["systemic_conflict"]},"goal_collision":{"protagonist_goal":clean["protagonist_goal"],"opposing_force_goal":clean["opposing_force_goal"],"incompatibility":clean["incompatible_goals"]},"stakes":clean["stakes"],"escalation_pattern":clean["escalation_pattern"],"irreversible_choice":clean["irreversible_choice"],"resolution_constraint":clean["resolution_constraint"],"author":author,"independent_reviewer":reviewer,"conflict_status":"DRAFT_FOR_DRAMATIC_VALIDATION","approval_status":"NOT_APPROVED","validation_gates":["Verify that the central problem is dramatizable and not merely a broad topic.","Verify that protagonist and opposing-force goals genuinely collide.","Trace causal escalation from choices and consequences rather than arbitrary incidents.","Check that internal, relational, external and systemic conflicts are mutually consistent; mark genuinely absent layers explicitly as not applicable in the source brief before compilation.","Verify that stakes and irreversible choice are proportionate to the central problem.","Check that the proposed resolution respects the stated constraint and does not erase the conflict without consequence."],"guardrails":["This compiler structures author-supplied conflict design; it does not invent or prove dramatic causality.","The opposing force need not be a villain or a person.","Conflict categories are analytical lenses, not a requirement that every story contain all four forms.","The package remains a draft until independent review and explicit author approval."]}
 result["conflict_system_sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 return result
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("input",type=Path);p.add_argument("-o","--output",type=Path);a=p.parse_args(argv)
 try:
  result=json.dumps(compile_conflict(json.loads(a.input.read_text(encoding="utf-8"))),ensure_ascii=False,indent=2)+"\n"
  if a.output:a.output.write_text(result,encoding="utf-8")
  else:sys.stdout.write(result)
  return 0
 except (OSError,ValueError,json.JSONDecodeError) as e: print("GEN-PROD-056 ERROR:",e,file=sys.stderr);return 2
if __name__=="__main__": raise SystemExit(main())
