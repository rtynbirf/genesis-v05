#!/usr/bin/env python3
"""GEN-PROD-036: compile source-linked competitive project intelligence."""
from __future__ import annotations
import argparse,hashlib,json,math,sys
from pathlib import Path
from typing import Any
ITEM_ID="GEN-PROD-036"
REL={"direct_competitor","indirect_alternative","reference_project"}
KINDS={"fact","claim","interpretation","hypothesis","unknown"}
ACCESS={"available","restricted","unavailable","not_checked"}
FINDING={"proposed","testing","validated","rejected","deferred"}
def txt(v:Any,k:str)->str:
 if not isinstance(v,str) or not v.strip(): raise ValueError(f"{k}: non-empty string required")
 return v.strip()
def arr(v:Any,k:str,empty=False)->list[str]:
 if not isinstance(v,list) or any(not isinstance(x,str) or not x.strip() for x in v): raise ValueError(f"{k}: string array required")
 z=[x.strip() for x in v]
 if len(z)!=len(set(z)): raise ValueError(f"{k}: duplicate values")
 if not z and not empty: raise ValueError(f"{k}: at least one value required")
 return z
def digest(x):
 return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
def compile_competitive_projects(b:dict)->dict:
 if not isinstance(b,dict): raise ValueError("brief must be object")
 allowed={"project_id","review_completed","team_member_ids","target_profile","projects","dimensions","sources","observations","findings","open_questions","synthesis","decision"}
 if set(b)-allowed: raise ValueError("unknown fields: "+str(sorted(set(b)-allowed)))
 project=txt(b.get("project_id"),"project_id")
 reviewed=b.get("review_completed")
 if not isinstance(reviewed,bool): raise ValueError("review_completed must be boolean")
 team=set(arr(b.get("team_member_ids"),"team_member_ids"))
 tp=b.get("target_profile"); tf={"product_scope","target_segments","geography","time_window","strategic_questions"}
 if not isinstance(tp,dict) or set(tp)!=tf: raise ValueError("target_profile fields invalid")
 target={k:txt(tp[k],k) for k in ("product_scope","geography","time_window")}
 target["target_segments"]=arr(tp["target_segments"],"target_segments")
 target["strategic_questions"]=arr(tp["strategic_questions"],"strategic_questions")
 missing=[]
 sources={}; sf={"source_id","title","source_type","reference","access_status","method","scope","limitations"}
 for s in b.get("sources",[]):
  if not isinstance(s,dict) or set(s)!=sf: raise ValueError("source fields invalid")
  sid=txt(s["source_id"],"source_id")
  if sid in sources: raise ValueError("duplicate source "+sid)
  ac=txt(s["access_status"],"access_status")
  if ac not in ACCESS: raise ValueError("invalid source access")
  ref=s["reference"]
  if ref is not None and (not isinstance(ref,str) or not ref.strip()): raise ValueError("invalid source reference")
  lim=arr(s["limitations"],"source limitations",True)
  if not lim: missing.append(sid+".limitations")
  sources[sid]={**s,"title":txt(s["title"],"source title"),"reference":ref,"limitations":lim}
 projects={}; pf={"project_id","name","relationship","market","positioning","offerings","audience","distribution_channels","business_model","team_model","production_model","technology_stack","partnerships","lifecycle","source_ids","inclusion_rationale"}
 for p in b.get("projects",[]):
  if not isinstance(p,dict) or set(p)!=pf: raise ValueError("project fields invalid")
  pid=txt(p["project_id"],"project_id")
  if pid in projects: raise ValueError("duplicate project "+pid)
  rel=txt(p["relationship"],"relationship")
  if rel not in REL: raise ValueError("invalid project relationship")
  sids=arr(p["source_ids"],"project source_ids")
  if any(s not in sources or sources[s]["access_status"] not in {"available","restricted"} for s in sids): raise ValueError("project has unavailable or unknown source")
  projects[pid]={**p,"name":txt(p["name"],"project name"),"relationship":rel,"source_ids":sorted(sids)}
 dims={}; df={"dimension_id","label","evaluation_question","weight"}
 for d in b.get("dimensions",[]):
  if not isinstance(d,dict) or set(d)!=df: raise ValueError("dimension fields invalid")
  did=txt(d["dimension_id"],"dimension_id")
  w=d["weight"]
  if did in dims or isinstance(w,bool) or not isinstance(w,(int,float)) or not math.isfinite(w) or w<0: raise ValueError("duplicate dimension or invalid weight")
  dims[did]={**d,"label":txt(d["label"],"dimension label"),"evaluation_question":txt(d["evaluation_question"],"evaluation_question")}
 obs={}; of={"observation_id","project_id","dimension_id","statement","kind","metric_name","metric_value","metric_unit","period","evidence_ids","limitations"}
 for o in b.get("observations",[]):
  if not isinstance(o,dict) or set(o)!=of: raise ValueError("observation fields invalid")
  oid=txt(o["observation_id"],"observation_id")
  pid=o["project_id"]; did=o["dimension_id"]; kind=o["kind"]
  if oid in obs: raise ValueError("duplicate observation")
  if pid not in projects or did not in dims or kind not in KINDS:
   if not projects: missing.append(oid+":projects_empty")
   else: raise ValueError("invalid observation reference/type")
  eids=arr(o["evidence_ids"],"evidence_ids",True)
  if any(e not in sources or sources[e]["access_status"]!="available" or (pid in projects and e not in projects[pid]["source_ids"]) for e in eids): raise ValueError("observation evidence must be available and linked to project")
  if kind in {"fact","claim"} and not eids: missing.append(oid+".evidence_ids")
  if o["metric_value"] is not None and (isinstance(o["metric_value"],bool) or not isinstance(o["metric_value"],(int,float)) or not math.isfinite(o["metric_value"])): raise ValueError("metric_value must be finite numeric or null")
  if o["metric_value"] is not None and not all(isinstance(o[k],str) and o[k].strip() for k in ("metric_name","metric_unit","period")): raise ValueError("quantified metrics require name, unit and period")
  lim=arr(o["limitations"],"observation limitations",True)
  if not lim: missing.append(oid+".limitations")
  obs[oid]={**o,"evidence_ids":sorted(eids),"limitations":lim}
 for pid in projects:
  if not any(o["project_id"]==pid for o in obs.values()): missing.append(pid+".observations")
 findings={}; ff={"finding_id","statement","project_ids","dimension_ids","evidence_ids","strategic_relevance","applicability","validation_method","status"}
 for f in b.get("findings",[]):
  if not isinstance(f,dict) or set(f)!=ff: raise ValueError("finding fields invalid")
  fid=txt(f["finding_id"],"finding_id")
  pids=arr(f["project_ids"],"finding project_ids"); dids=arr(f["dimension_ids"],"finding dimension_ids"); eids=arr(f["evidence_ids"],"finding evidence_ids")
  if fid in findings: raise ValueError("duplicate finding")
  if any(p not in projects for p in pids) or any(d not in dims for d in dids):
   if not projects: missing.append(fid+":projects_empty")
   else: raise ValueError("unknown project/dimension")
  linked={e for o in obs.values() if o["project_id"] in pids and o["dimension_id"] in dids for e in o["evidence_ids"]}
  if projects and any(e not in linked for e in eids): raise ValueError("finding evidence not linked to selected observations")
  status=txt(f["status"],"finding status")
  if status not in FINDING or (status=="validated" and not eids): raise ValueError("invalid finding status/evidence")
  findings[fid]={**f,"project_ids":sorted(pids),"dimension_ids":sorted(dids),"evidence_ids":sorted(eids)}
 questions=arr(b.get("open_questions",[]),"open_questions",True)
 sy=b.get("synthesis"); sk={"key_findings","limitations","recommended_validation"}
 if not isinstance(sy,dict) or set(sy)!=sk: raise ValueError("synthesis fields invalid")
 synthesis={k:arr(sy[k],"synthesis."+k,True) for k in sk}
 if not synthesis["limitations"]: missing.append("synthesis.limitations")
 if not synthesis["recommended_validation"]: missing.append("synthesis.recommended_validation")
 for label,obj in (("projects",projects),("dimensions",dims),("sources",sources),("observations",obs),("findings",findings)):
  if not obj: missing.append(label)
 if not reviewed: missing.append("review_completed")
 open_analysis=bool(questions) or any(f["status"] in {"proposed","testing","deferred"} for f in findings.values()) or any(o["kind"] in {"hypothesis","interpretation","unknown"} for o in obs.values())
 status="NEEDS_INPUT" if missing else ("OPEN_ANALYSIS" if open_analysis else "READY_FOR_APPROVAL")
 decision=b.get("decision"); approval=None
 if decision is not None:
  if not isinstance(decision,dict) or set(decision)!={"status","approved_by","approved_at"} or decision["status"]!="APPROVED" or decision["approved_by"] not in team: raise ValueError("invalid human approval")
  from datetime import date
  try: date.fromisoformat(decision["approved_at"][:10])
  except (ValueError,TypeError): raise ValueError("approved_at must contain ISO date")
  if status!="READY_FOR_APPROVAL": raise ValueError("cannot approve incomplete/open analysis")
  status="LOCKED"; approval=decision
 out={"item_id":ITEM_ID,"project_id":project,"target_profile":target,"projects":[projects[k] for k in sorted(projects)],"dimensions":[dims[k] for k in sorted(dims)],"sources":[sources[k] for k in sorted(sources)],"observations":[obs[k] for k in sorted(obs)],"findings":[findings[k] for k in sorted(findings)],"open_questions":questions,"synthesis":synthesis,"counts":{"projects":len(projects),"dimensions":len(dims),"sources":len(sources),"observations":len(obs),"findings":len(findings)},"missing_inputs":sorted(set(missing)),"warnings":["Direct competitors, indirect alternatives and reference projects are distinct categories.","Financial and market claims are only as reliable as their cited sources.","Metrics with different units, periods, geographies or methodologies are not directly comparable.","No causal success claims or inferred market shares are generated.","Dimension weights do not produce a winner score."],"status":status,"approval":approval}
 out["dossier_sha256"]=digest(out)
 return out
def main(argv=None):
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("input",type=Path);ap.add_argument("-o","--output",type=Path);a=ap.parse_args(argv)
 try:
  result=compile_competitive_projects(json.loads(a.input.read_text(encoding="utf-8")));raw=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
  if a.output:a.output.write_text(raw,encoding="utf-8")
  else:sys.stdout.write(raw)
  return 0
 except (OSError,json.JSONDecodeError,ValueError) as e:
  print("GEN-PROD-036 ERROR:",e,file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
