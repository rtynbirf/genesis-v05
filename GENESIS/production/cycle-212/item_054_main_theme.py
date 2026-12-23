#!/usr/bin/env python3
"""GEN-PROD-054: define and trace the principal theme of a creative concept."""
from __future__ import annotations
import argparse,hashlib,json,sys
from pathlib import Path
def req(v,k):
 if not isinstance(v,str) or not v.strip():raise ValueError(f"{k}: non-empty string required")
 return v.strip()
def compile_main_theme(data):
 if not isinstance(data,dict):raise ValueError("input must be object")
 required={"creative_concept","theme_inputs","author","reviewer"}
 if set(data)!=required:raise ValueError(f"input fields must be exactly {sorted(required)}")
 concept=data["creative_concept"]
 if not isinstance(concept,dict) or concept.get("item_id")!="GEN-PROD-053":raise ValueError("creative_concept must be GEN-PROD-053 output")
 if concept.get("approval_status")!="NOT_APPROVED" or concept.get("concept_status")!="DRAFT_FOR_ORIGINALITY_AND_CREATIVE_REVIEW":raise ValueError("upstream concept must remain an explicit reviewable draft")
 ti=data["theme_inputs"]
 fields={"theme_statement","thematic_question","value_at_stake","positive_value","counter_value","protagonist_initial_belief","protagonist_transformed_belief","dramatic_expression","recurring_motifs","ambiguity_or_counterargument","audience_resonance"}
 if not isinstance(ti,dict) or set(ti)!=fields:raise ValueError(f"theme_inputs fields must be exactly {sorted(fields)}")
 # recurring_motifs is a list by contract; validate it separately rather than
 # accidentally passing it through the scalar-string validator.
 clean={k:req(v,k) for k,v in ti.items() if k!="recurring_motifs"}
 motifs=ti["recurring_motifs"]
 if not isinstance(motifs,list) or len(motifs)<2 or any(not isinstance(x,str) or not x.strip() for x in motifs):raise ValueError("recurring_motifs must contain at least two non-empty strings")
 motifs=[x.strip() for x in motifs]
 if len({x.casefold() for x in motifs})!=len(motifs):raise ValueError("recurring_motifs must be unique")
 if clean["positive_value"].casefold()==clean["counter_value"].casefold():raise ValueError("positive_value and counter_value must differ")
 author=req(data["author"],"author");reviewer=req(data["reviewer"],"reviewer")
 if author==reviewer:raise ValueError("author and independent reviewer must differ")
 theme={"item_id":"GEN-PROD-054","project_id":concept.get("project_id"),"creative_concept_sha256":concept.get("creative_concept_sha256"),"selected_candidate_id":concept.get("selected_candidate_id"),"main_theme":clean["theme_statement"],"thematic_question":clean["thematic_question"],"value_structure":{"value_at_stake":clean["value_at_stake"],"positive_value":clean["positive_value"],"counter_value":clean["counter_value"]},"character_transformation":{"initial_belief":clean["protagonist_initial_belief"],"transformed_belief":clean["protagonist_transformed_belief"]},"dramatic_expression":clean["dramatic_expression"],"recurring_motifs":motifs,"ambiguity_or_counterargument":clean["ambiguity_or_counterargument"],"audience_resonance":clean["audience_resonance"],"author":author,"independent_reviewer":reviewer,"theme_status":"DRAFT_FOR_THEME_REVIEW","approval_status":"NOT_APPROVED","consistency_checks":{"theme_question_present":True,"opposing_values_distinct":True,"character_change_defined":True,"at_least_two_motifs":True,"ambiguity_recorded":True},"review_gates":["Check that the theme is expressed through choices and consequences, not only dialogue.","Check that the protagonist's transformation is dramatized and earned.","Check that motifs recur with evolving meaning rather than functioning as decoration.","Test whether the counterargument is represented fairly and the theme avoids simplistic preaching.","Verify consistency with the approved creative concept, audience and production constraints."],"guardrails":["The compiler structures author-defined thematic choices; it does not infer a definitive theme from prose.","Theme is distinct from plot summary, genre and logline.","A theme statement is an interpretation, not an objective fact or mandatory audience response.","The theme remains unapproved until independent review and explicit author approval."]}
 theme["main_theme_sha256"]=hashlib.sha256(json.dumps(theme,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 return theme
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("input",type=Path);p.add_argument("-o","--output",type=Path);a=p.parse_args(argv)
 try:
  result=json.dumps(compile_main_theme(json.loads(a.input.read_text(encoding="utf-8"))),ensure_ascii=False,indent=2)+"\n"
  if a.output:a.output.write_text(result,encoding="utf-8")
  else:sys.stdout.write(result)
  return 0
 except (OSError,ValueError,json.JSONDecodeError) as e:print("GEN-PROD-054 ERROR:",e,file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
