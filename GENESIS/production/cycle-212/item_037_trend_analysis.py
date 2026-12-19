#!/usr/bin/env python3
"""GEN-PROD-037: compile a source-backed genre and visual trend dossier."""
from __future__ import annotations
import argparse,hashlib,json,sys
from pathlib import Path
from typing import Any
ITEM_ID="GEN-PROD-037"
CATEGORIES={"genre","visual"}
EVIDENCE={"observed","inferred","hypothesis"}
CONFIDENCE={"high","medium","low","unknown"}
TRAJECTORY={"rising","stable","declining","unclear"}
PREVALENCE={"isolated","emerging","recurring","widespread","unknown"}
def text(v:Any,k:str)->str:
 if not isinstance(v,str) or not v.strip(): raise ValueError(f"{k}: non-empty string required")
 return v.strip()
def strings(v:Any,k:str,empty=False)->list[str]:
 if not isinstance(v,list) or any(not isinstance(x,str) or not x.strip() for x in v): raise ValueError(f"{k}: string array required")
 out=[x.strip() for x in v]
 if len(out)!=len(set(out)): raise ValueError(f"{k}: duplicate values")
 if not out and not empty: raise ValueError(f"{k}: at least one value required")
 return out
def compile_trend_dossier(b:dict)->dict:
 if not isinstance(b,dict): raise ValueError("brief must be an object")
 allowed={"project_id","review_completed","team_member_ids","scope","sources","trends","synthesis","decision"}
 if set(b)-allowed: raise ValueError("unknown fields: "+str(sorted(set(b)-allowed)))
 project=text(b.get("project_id"),"project_id")
 reviewed=b.get("review_completed")
 if not isinstance(reviewed,bool): raise ValueError("review_completed must be boolean")
 team=set(strings(b.get("team_member_ids"),"team_member_ids"))
 scope=b.get("scope"); sf={"genre_focus","geography","platforms","time_window","sampling_method"}
 if not isinstance(scope,dict) or set(scope)!=sf: raise ValueError("scope fields invalid")
 scope_out={k:text(scope[k],k) for k in ("genre_focus","geography","time_window","sampling_method")}
 scope_out["platforms"]=strings(scope["platforms"],"platforms")
 sources={}; source_fields={"source_id","title","source_type","reference","published_at","access_status","scope_note","limitations","reviewed_by"}
 for s in b.get("sources",[]):
  if not isinstance(s,dict) or set(s)!=source_fields: raise ValueError("source fields invalid")
  sid=text(s["source_id"],"source_id")
  if sid in sources: raise ValueError("duplicate source "+sid)
  if s["access_status"] not in {"available","restricted","unavailable","not_checked"}: raise ValueError("invalid source access_status")
  for field in ("title","source_type","published_at","scope_note"):
   text(s[field],"source "+field)
  reviewer=text(s["reviewed_by"],"reviewed_by")
  if reviewer not in team: raise ValueError("source reviewer not in team roster")
  ref=s["reference"]
  if ref is not None and (not isinstance(ref,str) or not ref.strip()): raise ValueError("invalid source reference")
  limitations=strings(s["limitations"],"source limitations",True)
  sources[sid]={**s,"source_id":sid,"limitations":limitations}
 trends={}; trend_fields={"trend_id","category","label","description","evidence_class","evidence_ids","confidence","prevalence","trajectory","period_comparison","limitations","creative_implication","owner_id"}
 for t in b.get("trends",[]):
  if not isinstance(t,dict) or set(t)!=trend_fields: raise ValueError("trend fields invalid")
  tid=text(t["trend_id"],"trend_id")
  if tid in trends: raise ValueError("duplicate trend "+tid)
  cat=text(t["category"],"category"); ev=text(t["evidence_class"],"evidence_class")
  conf=text(t["confidence"],"confidence"); prev=text(t["prevalence"],"prevalence"); traj=text(t["trajectory"],"trajectory")
  if cat not in CATEGORIES or ev not in EVIDENCE or conf not in CONFIDENCE or prev not in PREVALENCE or traj not in TRAJECTORY: raise ValueError("invalid trend classification")
  ids=strings(t["evidence_ids"],"evidence_ids",True)
  if any(i not in sources or sources[i]["access_status"]!="available" for i in ids): raise ValueError("trend evidence must reference available sources")
  if ev=="observed" and not ids: raise ValueError("observed trend requires source evidence")
  if conf=="high" and (ev!="observed" or len(ids)<2): raise ValueError("high confidence requires observed trend with at least two sources")
  owner=text(t["owner_id"],"owner_id")
  if owner not in team: raise ValueError("trend owner not in team roster")
  limits=strings(t["limitations"],"limitations",True)
  if not limits: raise ValueError("trend limitations must be explicit")
  if prev=="widespread" and len(ids)<3: raise ValueError("widespread trend requires at least three sources; representativeness remains unproven")
  comparison=text(t["period_comparison"],"period_comparison")
  if traj!="unclear":
   periods={str(sources[i]["published_at"]).strip() for i in ids}
   if ev!="observed" or len(ids)<2 or len(periods)<2:
    raise ValueError("rising/stable/declining requires observed evidence from at least two distinct publication periods")
   if len(comparison)<20: raise ValueError("period_comparison must explain comparability")
  trends[tid]={**t,"trend_id":tid,"evidence_ids":sorted(ids),"limitations":limits,"period_comparison":comparison}
 missing=[]
 if not reviewed: missing.append("review_completed")
 if not sources: missing.append("sources")
 if not trends: missing.append("trends")
 for sid,s in sources.items():
  if s["access_status"]!="available": missing.append(sid+".source_access")
 synthesis=b.get("synthesis"); keys={"recurring_genre_patterns","visual_language_patterns","emerging_opportunities","fatigue_or_overuse_risks","creative_recommendations","unanswered_questions"}
 if not isinstance(synthesis,dict) or set(synthesis)!=keys: raise ValueError("synthesis fields invalid")
 syn={k:strings(synthesis[k],k,True) for k in keys}
 if not syn["unanswered_questions"]: missing.append("synthesis.unanswered_questions")
 questions=syn["unanswered_questions"]
 open_work=bool(questions) or any(t["evidence_class"] in {"hypothesis","inferred"} or t["trajectory"]=="unclear" for t in trends.values())
 status="NEEDS_INPUT" if missing else ("OPEN_ANALYSIS" if open_work else "READY_FOR_APPROVAL")
 decision=b.get("decision"); approval=None
 if decision is not None:
  if not isinstance(decision,dict) or set(decision)!={"status","approved_by","approved_at"} or decision["status"]!="APPROVED" or decision["approved_by"] not in team: raise ValueError("invalid human approval")
  from datetime import date
  try: date.fromisoformat(decision["approved_at"][:10])
  except (ValueError,TypeError): raise ValueError("approved_at must contain ISO date")
  if status!="READY_FOR_APPROVAL": raise ValueError("cannot approve incomplete trend analysis")
  status="LOCKED"; approval=decision
 out={"item_id":ITEM_ID,"project_id":project,"scope":scope_out,"sources":[sources[k] for k in sorted(sources)],"trends":[trends[k] for k in sorted(trends)],"synthesis":syn,"counts":{"sources":len(sources),"trends":len(trends),"genre_trends":sum(t["category"]=="genre" for t in trends.values()),"visual_trends":sum(t["category"]=="visual" for t in trends.values())},"missing_inputs":sorted(set(missing)),"warnings":["A trend label is not proof of market-wide prevalence.","High confidence requires multiple available sources but does not establish representativeness.","Trajectory requires comparable observations across time; do not infer it from a single snapshot.","Creative recommendations are hypotheses to test against project goals and audience research."],"status":status,"approval":approval}
 out["trend_dossier_sha256"]=hashlib.sha256(json.dumps(out,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 return out
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("input",type=Path);p.add_argument("-o","--output",type=Path);a=p.parse_args(argv)
 try:
  result=compile_trend_dossier(json.loads(a.input.read_text(encoding="utf-8")));raw=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
  if a.output:a.output.write_text(raw,encoding="utf-8")
  else:sys.stdout.write(raw)
  return 0
 except (OSError,json.JSONDecodeError,ValueError) as e:
  print("GEN-PROD-037 ERROR:",e,file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
