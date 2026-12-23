#!/usr/bin/env python3
"""GEN-PROD-052: identify and rank central-idea candidates across idea seeds."""
from __future__ import annotations
import argparse,hashlib,json,re,sys
from pathlib import Path
STOP={"the","and","for","with","that","this","from","into","when","while","through","about","around","after","before","over","under","a","an","of","to","in","on","as","is","are","be","or","at","by","it","its","one","two","и","в","во","на","с","со","для","что","это","как","из","к","по","о","об","от","до","при","над","под","а","но","или","не","быть","его","её","их","они","мы","вы","он","она","когда","через","между"}
def tokens(s):
 return {x for x in re.findall(r"[^\W_]+",s.lower(),re.UNICODE) if len(x)>2 and x not in STOP}
def req(v,k):
 if not isinstance(v,str) or not v.strip():raise ValueError(f"{k}: non-empty string required")
 return v.strip()
def compile_central_idea(data):
 if not isinstance(data,dict):raise ValueError("input must be object")
 if set(data)!={"idea_package","author"}:raise ValueError("input fields must be exactly idea_package and author")
 pkg=data["idea_package"]
 if not isinstance(pkg,dict) or pkg.get("item_id")!="GEN-PROD-051":raise ValueError("idea_package must be GEN-PROD-051 output")
 if pkg.get("approval_status")!="NOT_APPROVED":raise ValueError("input idea package has invalid approval status")
 ideas=pkg.get("ideas")
 if not isinstance(ideas,list) or len(ideas)<3:raise ValueError("at least three idea seeds required")
 author=req(data["author"],"author")
 seen=set();rows=[]
 for i in ideas:
  if not isinstance(i,dict):raise ValueError("idea must be object")
  iid=req(i.get("idea_id"),"idea_id")
  if iid in seen:raise ValueError(f"duplicate idea_id: {iid}")
  seen.add(iid)
  premise=req(i.get("premise"),f"{iid}.premise")
  objective=req(i.get("objective_anchor"),f"{iid}.objective_anchor")
  if i.get("development_status")!="UNSELECTED_IDEA_SEED":raise ValueError(f"{iid}: only unselected seeds are accepted")
  rows.append({"idea_id":iid,"premise":premise,"objective":objective,"tokens":tokens(premise+" "+objective),"premise_tokens":tokens(premise),"objective_tokens":tokens(objective),"research_basis":i.get("research_basis"),"mode":i.get("generation_mode")})
 if len({x["idea_id"] for x in rows})!=len(rows):raise ValueError("idea IDs must be unique")
 objectives=sorted({x["objective"] for x in rows})
 candidates=[]
 for row in rows:
  shared=[]
  for other in rows:
   if other["idea_id"]==row["idea_id"]:continue
   common=sorted(row["tokens"] & other["tokens"])
   if common:shared.append({"idea_id":other["idea_id"],"shared_terms":common})
  coverage=len(shared)/max(1,len(rows)-1)
  objective_alignment=len(row["premise_tokens"] & row["objective_tokens"])/max(1,len(row["objective_tokens"]))
  evidence=1.0 if row["research_basis"] else 0.0
  score=round(0.55*coverage+0.30*objective_alignment+0.15*evidence,6)
  candidates.append({"candidate_id":"CENTRAL-"+row["idea_id"],"anchor_idea_id":row["idea_id"],"candidate_statement":row["premise"],"theme_terms":sorted(row["tokens"]),"shared_idea_support":shared,"objective_anchor":row["objective"],"research_basis":row["research_basis"],"score":score,"score_components":{"cross_idea_overlap":round(coverage,6),"objective_alignment_lexical":round(objective_alignment,6),"research_anchor":evidence},"limitations":["Lexical overlap is not semantic understanding; synonyms and implicit alignment may be missed.","The score is a candidate-set triage heuristic, not evidence of artistic quality, originality or audience impact.","Human author must interpret, revise and approve the central idea."]})
 candidates.sort(key=lambda x:(-x["score"],x["candidate_id"]))
 for rank,c in enumerate(candidates,1):c["rank"]=rank
 out={"item_id":"GEN-PROD-052","project_id":pkg.get("project_id"),"input_ideas_sha256":pkg.get("ideas_sha256"),"author":author,"method":"lexical_overlap_objective_alignment_research_anchor_v2","central_idea_candidates":candidates,"recommended_candidate_id":candidates[0]["candidate_id"],"recommendation_type":"heuristic_triage_only","alternatives_preserved":[x["candidate_id"] for x in candidates[1:]],"decision_status":"AUTHOR_REVIEW_REQUIRED","approval_status":"NOT_APPROVED","interpretation":{"central_idea":"A unifying statement or proposition that gives the work thematic coherence; it is not identical to a plot premise or a topic label.","topic":"The subject area addressed by the work.","premise":"The situation or dramatic setup from which the story develops."},"guardrails":["Ranking is heuristic triage only and does not constitute creative approval or artistic judgement.","All candidate ideas and alternatives remain traceable to source idea IDs.","No hypothesis or disputed claim is promoted to fact.","The author may reject all candidates and supply a new central idea.","The heuristic must not be described as semantic or artistic judgement."]}
 out["central_idea_sha256"]=hashlib.sha256(json.dumps(out,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 return out
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("input",type=Path);p.add_argument("-o","--output",type=Path);a=p.parse_args(argv)
 try:
  result=json.dumps(compile_central_idea(json.loads(a.input.read_text(encoding="utf-8"))),ensure_ascii=False,indent=2)+"\n"
  if a.output:a.output.write_text(result,encoding="utf-8")
  else:sys.stdout.write(result)
  return 0
 except (OSError,ValueError,json.JSONDecodeError) as e:print("GEN-PROD-052 ERROR:",e,file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
