#!/usr/bin/env python3
"""GEN-PROD-042: compile anatomy and biomechanics research records."""
from __future__ import annotations
import argparse,hashlib,json,sys
from pathlib import Path
from urllib.parse import urlsplit
KINDS={"human","animal","plant","mechanical","fictional","other"}; EVIDENCE={"observed","measured","documented","inferred","hypothesis","unknown"}
def req(v,k):
 if not isinstance(v,str) or not v.strip():raise ValueError(f"{k}: non-empty string required")
 return v.strip()
def arr(v,k,empty=False):
 if not isinstance(v,list) or any(not isinstance(x,str) or not x.strip() for x in v):raise ValueError(f"{k}: string array required")
 a=[x.strip() for x in v]
 if len(a)!=len(set(a)) or (not a and not empty):raise ValueError(f"{k}: duplicate or empty values")
 return a
def compile_anatomy_research(b):
 if not isinstance(b,dict):raise ValueError("brief must be an object")
 allowed={"project_id","review_completed","team_member_ids","scope","sources","profiles","open_questions","decision"}
 if set(b)-allowed:raise ValueError("unknown fields")
 project=req(b.get("project_id"),"project_id")
 if not isinstance(b.get("review_completed"),bool):raise ValueError("review_completed must be boolean")
 team=set(arr(b.get("team_member_ids"),"team_member_ids")); sc=b.get("scope")
 if not isinstance(sc,dict) or set(sc)!={"application","stylization_level","subjects"}:raise ValueError("scope fields invalid")
 scope={"application":req(sc["application"],"application"),"stylization_level":req(sc["stylization_level"],"stylization_level"),"subjects":arr(sc["subjects"],"subjects")}
 srcs={}; sf={"source_id","title","creator","source_url","source_type","published_at","accessed_at","rights_status","permitted_use","reviewer_id","limitations"}
 for s in b.get("sources",[]):
  if not isinstance(s,dict) or set(s)!=sf:raise ValueError("source fields invalid")
  sid=req(s["source_id"],"source_id")
  if sid in srcs:raise ValueError("duplicate source_id")
  u=urlsplit(s["source_url"])
  if u.scheme not in {"http","https"} or not u.hostname:raise ValueError("source_url must be absolute http(s)")
  for k in ("title","creator","source_type","published_at","accessed_at"):req(s[k],k)
  if s["rights_status"] not in {"cleared","licensed","public_domain","permission_pending","restricted","unknown"}:raise ValueError("invalid rights_status")
  if s["permitted_use"] not in {"research_only","internal_reference","production"}:raise ValueError("invalid permitted_use")
  if s["reviewer_id"] not in team:raise ValueError("reviewer must belong to team")
  if s["rights_status"] not in {"cleared","licensed","public_domain"} and s["permitted_use"]=="production":raise ValueError("unresolved rights block production use")
  srcs[sid]={**s,"limitations":arr(s["limitations"],"limitations",True)}
 profiles={}; pf={"profile_id","source_id","subject_kind","subject_name","anatomical_systems","structures","joint_or_linkage_model","range_of_motion","load_and_force","biomechanical_constraints","variation_factors","evidence_type","confidence","production_translation","safety_notes"}
 for x in b.get("profiles",[]):
  if not isinstance(x,dict) or set(x)!=pf:raise ValueError("profile fields invalid")
  pid=req(x["profile_id"],"profile_id")
  if pid in profiles:raise ValueError("duplicate profile_id")
  sid=req(x["source_id"],"source_id")
  if sid not in srcs:raise ValueError("profile references unknown source")
  if x["subject_kind"] not in KINDS:raise ValueError("invalid subject_kind")
  if x["evidence_type"] not in EVIDENCE or x["confidence"] not in {"high","medium","low","unrated"}:raise ValueError("invalid evidence/confidence")
  if x["evidence_type"] in {"hypothesis","unknown"} and x["confidence"]=="high":raise ValueError("hypothesis/unknown cannot be high confidence")
  if x["evidence_type"] in {"observed","measured","documented"} and x["confidence"]=="unrated":raise ValueError("documented evidence needs confidence")
  for k in ("subject_name","joint_or_linkage_model","range_of_motion","load_and_force"):req(x[k],k)
  prof={**x,"source_id":sid}
  for k in ("anatomical_systems","structures","biomechanical_constraints"):prof[k]=arr(x[k],k)
  for k in ("variation_factors","production_translation","safety_notes"):prof[k]=arr(x[k],k,True)
  profiles[pid]=prof
 questions=arr(b.get("open_questions",[]),"open_questions",True);gaps=[]
 if not b["review_completed"]:gaps.append("review_completed")
 if not srcs:gaps.append("sources")
 if not profiles:gaps.append("profiles")
 if any(s["rights_status"] in {"unknown","permission_pending","restricted"} for s in srcs.values()):gaps.append("rights_review")
 if any(s["permitted_use"]=="research_only" for s in srcs.values()):gaps.append("research_only_sources")
 status="NEEDS_INPUT" if gaps else ("OPEN_ANALYSIS" if questions or any(p["evidence_type"] in {"hypothesis","unknown"} for p in profiles.values()) else "READY_FOR_APPROVAL")
 approval=None;d=b.get("decision")
 if d is not None:
  if not isinstance(d,dict) or set(d)!={"status","approved_by","approved_at"} or d["status"]!="APPROVED" or d["approved_by"] not in team:raise ValueError("invalid human approval")
  from datetime import date
  try:date.fromisoformat(d["approved_at"][:10])
  except (ValueError,TypeError):raise ValueError("approved_at must contain ISO date")
  if status!="READY_FOR_APPROVAL":raise ValueError("cannot approve incomplete anatomy dossier")
  status,approval="LOCKED",d
 out={"item_id":"GEN-PROD-042","project_id":project,"scope":scope,"sources":[srcs[k] for k in sorted(srcs)],"profiles":[profiles[k] for k in sorted(profiles)],"counts":{"sources":len(srcs),"profiles":len(profiles),"by_subject_kind":{k:sum(p["subject_kind"]==k for p in profiles.values()) for k in sorted(KINDS)},"by_evidence_type":{k:sum(p["evidence_type"]==k for p in profiles.values()) for k in sorted(EVIDENCE)}},"gaps":sorted(set(gaps)),"open_questions":questions,"warnings":["Anatomical and biomechanical claims are subject- and context-specific; do not generalize across species or individuals.","Range-of-motion and load claims require appropriate evidence and units.","Stylization is a creative decision, not a biological fact.","This compiler does not provide medical, veterinary or engineering certification."],"status":status,"approval":approval}
 out["anatomy_research_sha256"]=hashlib.sha256(json.dumps(out,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 return out
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("input",type=Path);p.add_argument("-o","--output",type=Path);a=p.parse_args(argv)
 try:
  raw=json.dumps(compile_anatomy_research(json.loads(a.input.read_text(encoding="utf-8"))),ensure_ascii=False,indent=2)+"\n"
  if a.output:a.output.write_text(raw,encoding="utf-8")
  else:sys.stdout.write(raw)
  return 0
 except (OSError,json.JSONDecodeError,ValueError) as e:print("GEN-PROD-042 ERROR:",e,file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
