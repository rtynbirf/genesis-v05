#!/usr/bin/env python3
"""GEN-PROD-058: compile an evidence-linked narrative logline."""
from __future__ import annotations
import argparse,hashlib,json,sys
from pathlib import Path
def req(v,k):
 if not isinstance(v,str) or not v.strip(): raise ValueError(f"{k}: non-empty string required")
 return v.strip()
def compile_logline(data):
 if not isinstance(data,dict): raise ValueError("input must be object")
 required={"differentiation_package","logline_inputs","author","reviewer"}
 if set(data)!=required: raise ValueError(f"input fields must be exactly {sorted(required)}")
 up=data["differentiation_package"]
 if not isinstance(up,dict) or up.get("item_id")!="GEN-PROD-057": raise ValueError("differentiation_package must be GEN-PROD-057 output")
 if up.get("approval_status")!="NOT_APPROVED": raise ValueError("upstream differentiation must remain an explicit reviewable draft")
 li=data["logline_inputs"]
 fields={"protagonist","protagonist_identity_or_role","inciting_incident","concrete_goal","opposing_force","stakes_if_failed","time_pressure_or_constraint","distinctive_hook","genre_or_tone","logline_text","alternate_loglines","intended_audience","adaptation_notes"}
 if not isinstance(li,dict) or set(li)!=fields: raise ValueError(f"logline_inputs fields must be exactly {sorted(fields)}")
 clean={k:req(v,k) for k,v in li.items() if k!="alternate_loglines"}
 alts=li["alternate_loglines"]
 if not isinstance(alts,list) or any(not isinstance(x,str) or not x.strip() for x in alts): raise ValueError("alternate_loglines must be a list of non-empty strings")
 if clean["logline_text"].casefold() in {x.strip().casefold() for x in alts}: raise ValueError("alternate_loglines must not duplicate the primary logline")
 if len({x.strip().casefold() for x in alts})!=len(alts): raise ValueError("alternate_loglines must be unique")
 author=req(data["author"],"author");reviewer=req(data["reviewer"],"reviewer")
 if author==reviewer: raise ValueError("author and independent reviewer must differ")
 result={"item_id":"GEN-PROD-058","project_id":up.get("project_id"),"upstream_differentiation_sha256":up.get("differentiation_sha256"),"logline":{"text":clean["logline_text"],"protagonist":clean["protagonist"],"protagonist_identity_or_role":clean["protagonist_identity_or_role"],"inciting_incident":clean["inciting_incident"],"concrete_goal":clean["concrete_goal"],"opposing_force":clean["opposing_force"],"stakes_if_failed":clean["stakes_if_failed"],"time_pressure_or_constraint":clean["time_pressure_or_constraint"],"distinctive_hook":clean["distinctive_hook"],"genre_or_tone":clean["genre_or_tone"]},"alternate_loglines":[x.strip() for x in alts],"intended_audience":clean["intended_audience"],"adaptation_notes":clean["adaptation_notes"],"author":author,"independent_reviewer":reviewer,"logline_status":"DRAFT_FOR_EDITORIAL_REVIEW","approval_status":"NOT_APPROVED","completeness_checks":{"protagonist_present":True,"inciting_incident_present":True,"goal_present":True,"opposition_present":True,"stakes_present":True,"distinctive_hook_present":True,"time_pressure_or_constraint_present":True},"review_gates":["Check that the protagonist is identifiable and the inciting incident causes the story goal to become urgent.","Check that the goal is concrete and filmable rather than an abstract emotional aspiration.","Check that opposition creates a meaningful obstacle and stakes describe consequences of failure.","Check that the distinctive hook is specific and consistent with the GEN-PROD-057 comparison dossier.","Check genre/tone promise and clarity for the intended audience; remove unnecessary proper nouns and subplots.","Check that the logline describes the actual story rather than a theme statement or marketing claim."],"guardrails":["The compiler records and checks author-written logline options; it does not generate or rank prose automatically.","No fixed word-count rule is imposed because formats and editorial conventions vary; project-specific limits belong in the brief.","A logline is a concise story promise, not a synopsis and not proof of originality.","The package remains unapproved until independent editorial review and explicit author approval."]}
 result["logline_sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 return result
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("input",type=Path);p.add_argument("-o","--output",type=Path);a=p.parse_args(argv)
 try:
  result=json.dumps(compile_logline(json.loads(a.input.read_text(encoding="utf-8"))),ensure_ascii=False,indent=2)+"\n"
  if a.output:a.output.write_text(result,encoding="utf-8")
  else:sys.stdout.write(result)
  return 0
 except (OSError,ValueError,json.JSONDecodeError) as e: print("GEN-PROD-058 ERROR:",e,file=sys.stderr);return 2
if __name__=="__main__": raise SystemExit(main())
