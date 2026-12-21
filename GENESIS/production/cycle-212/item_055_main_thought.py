#!/usr/bin/env python3
"""GEN-PROD-055: formulate the principal thought as a concise, dramatizable proposition."""
from __future__ import annotations
import argparse,hashlib,json,sys
from pathlib import Path
def req(v,k):
 if not isinstance(v,str) or not v.strip(): raise ValueError(f"{k}: non-empty string required")
 return v.strip()
def compile_main_thought(data):
 if not isinstance(data,dict): raise ValueError("input must be object")
 required={"main_theme_package","thought_inputs","author","reviewer"}
 if set(data)!=required: raise ValueError(f"input fields must be exactly {sorted(required)}")
 theme=data["main_theme_package"]
 if not isinstance(theme,dict) or theme.get("item_id")!="GEN-PROD-054": raise ValueError("main_theme_package must be GEN-PROD-054 output")
 if theme.get("approval_status")!="NOT_APPROVED" or theme.get("theme_status")!="DRAFT_FOR_THEME_REVIEW": raise ValueError("upstream theme must remain an explicit reviewable draft")
 ti=data["thought_inputs"]
 fields={"principal_thought","because_clause","dramatic_demonstration","protagonist_choice","consequence","counterexample_or_limit","audience_takeaway","one_sentence_logline"}
 if not isinstance(ti,dict) or set(ti)!=fields: raise ValueError(f"thought_inputs fields must be exactly {sorted(fields)}")
 clean={k:req(v,k) for k,v in ti.items()}
 if clean["principal_thought"].casefold()==clean["counterexample_or_limit"].casefold(): raise ValueError("principal thought and its limit must not be identical")
 author=req(data["author"],"author"); reviewer=req(data["reviewer"],"reviewer")
 if author==reviewer: raise ValueError("author and independent reviewer must differ")
 result={"item_id":"GEN-PROD-055","project_id":theme.get("project_id"),"main_theme_sha256":theme.get("main_theme_sha256"),"main_theme":theme.get("main_theme"),"principal_thought":clean["principal_thought"],"reasoning":{"because":clean["because_clause"],"dramatic_demonstration":clean["dramatic_demonstration"],"protagonist_choice":clean["protagonist_choice"],"consequence":clean["consequence"]},"counterexample_or_limit":clean["counterexample_or_limit"],"audience_takeaway":clean["audience_takeaway"],"one_sentence_logline":clean["one_sentence_logline"],"author":author,"independent_reviewer":reviewer,"thought_status":"DRAFT_FOR_STORY_VALIDATION","approval_status":"NOT_APPROVED","validation_gates":["Check that the principal thought is one clear proposition rather than a topic or slogan.","Check that the because-clause explains the proposition without merely repeating it.","Verify that the protagonist's choice and its consequence dramatize the thought.","Test the counterexample or limit so the work does not present a simplistic universal claim.","Check that the logline expresses the story and does not replace the principal thought.","Verify consistency with the upstream theme and concept; record human approval separately."],"guardrails":["The principal thought is an authorial interpretation, not an objective fact.","A theme names a broad meaning-field; the principal thought states what the work proposes about it.","The compiler structures supplied decisions and does not infer meaning from a script.","No approval, originality or audience-response claim is made automatically."]}
 result["principal_thought_sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 return result
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("input",type=Path);p.add_argument("-o","--output",type=Path);a=p.parse_args(argv)
 try:
  out=json.dumps(compile_main_thought(json.loads(a.input.read_text(encoding="utf-8"))),ensure_ascii=False,indent=2)+"\n"
  if a.output:a.output.write_text(out,encoding="utf-8")
  else:sys.stdout.write(out)
  return 0
 except (OSError,ValueError,json.JSONDecodeError) as e: print("GEN-PROD-055 ERROR:",e,file=sys.stderr);return 2
if __name__=="__main__": raise SystemExit(main())
