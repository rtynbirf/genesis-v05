#!/usr/bin/env python3
"""GEN-PROD-059: compile a complete, causally traceable short synopsis."""
from __future__ import annotations
import argparse,hashlib,json,sys
from pathlib import Path
def req(v,k):
 if not isinstance(v,str) or not v.strip(): raise ValueError(f"{k}: non-empty string required")
 return v.strip()
def compile_synopsis(data):
 if not isinstance(data,dict): raise ValueError("input must be object")
 if set(data)!={"logline_package","synopsis_inputs","author","reviewer"}: raise ValueError("input fields must be exactly logline_package, synopsis_inputs, author, reviewer")
 up=data["logline_package"]
 if not isinstance(up,dict) or up.get("item_id")!="GEN-PROD-058": raise ValueError("logline_package must be GEN-PROD-058 output")
 if up.get("approval_status")!="NOT_APPROVED": raise ValueError("upstream logline must remain an explicit reviewable draft")
 si=data["synopsis_inputs"]
 fields={"working_title","format","opening_situation","inciting_incident","act_one_turn","progressive_complications","midpoint_reversal","crisis","climax","resolution","character_arc","central_relationship_arc","world_and_setting","complete_synopsis","causal_links","continuity_notes","ending_type"}
 if not isinstance(si,dict) or set(si)!=fields: raise ValueError(f"synopsis_inputs fields must be exactly {sorted(fields)}")
 clean={k:req(v,k) for k,v in si.items() if k not in {"causal_links"}}
 links=si["causal_links"]
 if not isinstance(links,list) or len(links)<3: raise ValueError("causal_links must contain at least three explicit links")
 normalized=[]
 for i,link in enumerate(links):
  if not isinstance(link,dict) or set(link)!={"cause","consequence","evidence_in_synopsis"}: raise ValueError(f"causal_links[{i}] must contain cause, consequence, evidence_in_synopsis")
  normalized.append({k:req(v,f"causal_links[{i}].{k}") for k,v in link.items()})
 author=req(data["author"],"author");reviewer=req(data["reviewer"],"reviewer")
 if author==reviewer: raise ValueError("author and independent reviewer must differ")
 logline=up.get("logline",{})
 if not isinstance(logline,dict) or not isinstance(logline.get("text"),str) or not logline["text"].strip(): raise ValueError("upstream logline text is missing")
 result={"item_id":"GEN-PROD-059","project_id":up.get("project_id"),"upstream_logline_sha256":up.get("logline_sha256"),"upstream_logline":logline["text"],"working_title":clean["working_title"],"format":clean["format"],"story_structure":{"opening_situation":clean["opening_situation"],"inciting_incident":clean["inciting_incident"],"act_one_turn":clean["act_one_turn"],"progressive_complications":clean["progressive_complications"],"midpoint_reversal":clean["midpoint_reversal"],"crisis":clean["crisis"],"climax":clean["climax"],"resolution":clean["resolution"]},"character_arc":clean["character_arc"],"central_relationship_arc":clean["central_relationship_arc"],"world_and_setting":clean["world_and_setting"],"complete_synopsis":clean["complete_synopsis"],"causal_links":normalized,"continuity_notes":clean["continuity_notes"],"ending_type":clean["ending_type"],"author":author,"independent_reviewer":reviewer,"synopsis_status":"DRAFT_FOR_STORY_AND_EDITORIAL_REVIEW","approval_status":"NOT_APPROVED","review_gates":["Verify that the synopsis covers the complete story, including the actual ending; it is not a teaser or treatment fragment.","Verify that the inciting incident changes the protagonist's situation and activates a concrete goal.","Verify that complications, midpoint, crisis and climax follow from prior choices and consequences.","Trace every declared causal link to the supplied synopsis text; a list of events alone is not causality.","Verify that the protagonist's arc is expressed through decisions and consequences, not only labels or emotions.","Verify that the climax resolves or deliberately transforms the central conflict and that the ending follows from it.","Check consistency with the upstream logline, format, world rules, character facts and stated ending type.","Record unresolved questions and contradictions instead of silently inventing missing story facts."],"guardrails":["The compiler organizes author-written story material and validates its contract; it does not invent the synopsis or prove dramatic quality.","A synopsis reveals the ending and major turns; it is not a spoiler-free pitch, screenplay, beat sheet substitute or guarantee of production readiness.","Causal links are author-declared and require human review; their presence does not prove that the relationship is true.","The package remains unapproved until independent review and explicit author approval."]}
 result["synopsis_sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 return result
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("input",type=Path);p.add_argument("-o","--output",type=Path);a=p.parse_args(argv)
 try:
  result=json.dumps(compile_synopsis(json.loads(a.input.read_text(encoding="utf-8"))),ensure_ascii=False,indent=2)+"\n"
  if a.output:a.output.write_text(result,encoding="utf-8")
  else:sys.stdout.write(result)
  return 0
 except (OSError,ValueError,json.JSONDecodeError) as e: print("GEN-PROD-059 ERROR:",e,file=sys.stderr);return 2
if __name__=="__main__": raise SystemExit(main())
