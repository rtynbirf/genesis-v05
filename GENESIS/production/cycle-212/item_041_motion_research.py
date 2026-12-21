#!/usr/bin/env python3
"""GEN-PROD-041: evidence-based movement and behaviour research dossier."""
from __future__ import annotations
import argparse,hashlib,json,sys
from pathlib import Path
from urllib.parse import urlsplit
ITEM_ID="GEN-PROD-041"
KINDS={"human","animal","plant","mechanical","vehicle","environmental","object","crowd","other"}
MOTIONS={"locomotion","gesture","facial","deformation","interaction","secondary_motion","fluid","cloth","rigid_body","crowd","other"}
EVIDENCE={"observed","measured","documented","inferred","hypothesis","unknown"}
def req(v,k):
 if not isinstance(v,str) or not v.strip(): raise ValueError(f"{k}: non-empty string required")
 return v.strip()
def arr(v,k,empty=False):
 if not isinstance(v,list) or any(not isinstance(x,str) or not x.strip() for x in v): raise ValueError(f"{k}: string array required")
 a=[x.strip() for x in v]
 if len(a)!=len(set(a)): raise ValueError(f"{k}: duplicates")
 if not a and not empty: raise ValueError(f"{k}: at least one value required")
 return a
def compile_motion_research(b):
 if not isinstance(b,dict): raise ValueError("brief must be an object")
 allowed={"project_id","review_completed","team_member_ids","scope","sources","studies","open_questions","decision"}
 if set(b)-allowed: raise ValueError("unknown fields: "+str(sorted(set(b)-allowed)))
 project=req(b.get("project_id"),"project_id")
 if not isinstance(b.get("review_completed"),bool): raise ValueError("review_completed must be boolean")
 team=set(arr(b.get("team_member_ids"),"team_member_ids"))
 sc=b.get("scope"); sf={"work_format","subjects_of_interest","animation_style","intended_application"}
 if not isinstance(sc,dict) or set(sc)!=sf: raise ValueError("scope fields invalid")
 scope={k:(arr(sc[k],k) if k=="subjects_of_interest" else req(sc[k],k)) for k in sf}
 srcs={}; fields={"source_id","title","creator","source_url","source_type","published_at","accessed_at","subject","rights_status","permitted_use","reviewer_id","limitations"}
 for s in b.get("sources",[]):
  if not isinstance(s,dict) or set(s)!=fields: raise ValueError("source fields invalid")
  sid=req(s["source_id"],"source_id")
  if sid in srcs: raise ValueError("duplicate source_id")
  u=urlsplit(s["source_url"])
  if u.scheme not in {"http","https"} or not u.hostname: raise ValueError("source_url must be absolute http(s)")
  for k in ("title","creator","source_type","published_at","accessed_at","subject"): req(s[k],k)
  if s["rights_status"] not in {"cleared","licensed","public_domain","permission_pending","restricted","unknown"}: raise ValueError("invalid rights_status")
  if s["permitted_use"] not in {"research_only","internal_reference","production"}: raise ValueError("invalid permitted_use")
  if s["reviewer_id"] not in team: raise ValueError("reviewer must belong to team")
  if s["rights_status"] not in {"cleared","licensed","public_domain"} and s["permitted_use"]=="production": raise ValueError("unresolved source rights block production use")
  srcs[sid]={**s,"limitations":arr(s["limitations"],"limitations",True)}
 studies={}; sflds={"study_id","source_id","subject_kind","subject_name","motion_types","context","observation","biomechanics","timing_profile","evidence_type","confidence","observed_conditions","production_implications","do_not_assume"}
 study_gaps=[]
 for x in b.get("studies",[]):
  if not isinstance(x,dict) or set(x)!=sflds: raise ValueError("study fields invalid")
  sid=req(x["study_id"],"study_id")
  if sid in studies: raise ValueError("duplicate study_id")
  source=req(x["source_id"],"source_id")
  if source not in srcs:
   if b.get("sources"):
    raise ValueError("study references unknown source")
   study_gaps.append(sid+":sources_empty")
   continue
  if x["subject_kind"] not in KINDS: raise ValueError("invalid subject_kind")
  if x["evidence_type"] not in EVIDENCE or x["confidence"] not in {"high","medium","low","unrated"}: raise ValueError("invalid evidence/confidence")
  if x["evidence_type"] in {"hypothesis","unknown"} and x["confidence"]=="high": raise ValueError("hypothesis/unknown cannot be high confidence")
  if x["evidence_type"] in {"observed","measured","documented"} and x["confidence"]=="unrated": raise ValueError("documented evidence needs confidence rating")
  motions=arr(x["motion_types"],"motion_types")
  if set(motions)-MOTIONS: raise ValueError("invalid motion_types")
  for k in ("subject_name","context","observation","biomechanics","timing_profile"): req(x[k],k)
  studies[sid]={**x,"source_id":source,"motion_types":motions,"observed_conditions":arr(x["observed_conditions"],"observed_conditions",True),"production_implications":arr(x["production_implications"],"production_implications",True),"do_not_assume":arr(x["do_not_assume"],"do_not_assume",True)}
 questions=arr(b.get("open_questions",[]),"open_questions",True); gaps=[]
 if not b["review_completed"]: gaps.append("review_completed")
 if not srcs: gaps.append("sources")
 if not studies: gaps.append("studies")
 gaps.extend(study_gaps)
 if any(s["rights_status"] in {"unknown","permission_pending","restricted"} for s in srcs.values()): gaps.append("rights_review")
 if any(s["permitted_use"]=="research_only" for s in srcs.values()): gaps.append("research_only_sources")
 status="NEEDS_INPUT" if gaps else ("OPEN_ANALYSIS" if questions or any(s["evidence_type"] in {"hypothesis","unknown"} for s in studies.values()) else "READY_FOR_APPROVAL")
 approval=None; d=b.get("decision")
 if d is not None:
  if not isinstance(d,dict) or set(d)!={"status","approved_by","approved_at"} or d["status"]!="APPROVED" or d["approved_by"] not in team: raise ValueError("invalid human approval")
  from datetime import date
  try: date.fromisoformat(d["approved_at"][:10])
  except (ValueError,TypeError): raise ValueError("approved_at must contain ISO date")
  if status!="READY_FOR_APPROVAL": raise ValueError("cannot approve incomplete research")
  status,approval="LOCKED",d
 out={"item_id":ITEM_ID,"project_id":project,"scope":scope,"sources":[srcs[k] for k in sorted(srcs)],"studies":[studies[k] for k in sorted(studies)],"counts":{"sources":len(srcs),"studies":len(studies),"by_motion_type":{k:sum(k in s["motion_types"] for s in studies.values()) for k in sorted(MOTIONS)},"by_evidence_type":{k:sum(s["evidence_type"]==k for s in studies.values()) for k in sorted(EVIDENCE)}},"gaps":sorted(set(gaps)),"open_questions":questions,"warnings":["Distinguish direct observation from inference and creative hypotheses.","Biomechanics are context-dependent: species, age, mass, surface, gravity, fatigue and intent affect movement.","Research informs animation but does not authorize copying protected footage, choreography or performances.","The compiler does not authenticate sources or independently validate scientific claims."],"status":status,"approval":approval}
 out["motion_research_sha256"]=hashlib.sha256(json.dumps(out,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 return out
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("input",type=Path);p.add_argument("-o","--output",type=Path);a=p.parse_args(argv)
 try:
  raw=json.dumps(compile_motion_research(json.loads(a.input.read_text(encoding="utf-8"))),ensure_ascii=False,indent=2)+"\n"
  if a.output:a.output.write_text(raw,encoding="utf-8")
  else:sys.stdout.write(raw)
  return 0
 except (OSError,json.JSONDecodeError,ValueError) as e: print("GEN-PROD-041 ERROR:",e,file=sys.stderr);return 2
if __name__=="__main__": raise SystemExit(main())
