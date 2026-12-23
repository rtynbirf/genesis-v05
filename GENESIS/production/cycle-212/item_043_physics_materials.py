#!/usr/bin/env python3
"""GEN-PROD-043: compile physical phenomena, materials and natural-process research."""
from __future__ import annotations
import argparse,hashlib,json,sys
from pathlib import Path
from urllib.parse import urlsplit
KINDS={"solid","liquid","gas","plasma","granular","biological","composite","environmental","other"}
PHENOMENA={"gravity","inertia","collision","friction","elasticity","plasticity","fracture","deformation","fluid_flow","turbulence","buoyancy","surface_tension","heat_transfer","combustion","phase_change","wind","rain","snow","fire","smoke","vegetation","erosion","sedimentation","other"}
EVIDENCE={"observed","measured","documented","inferred","hypothesis","unknown"}
RIGHTS={"cleared","licensed","public_domain","permission_pending","restricted","unknown"}
USES={"research_only","internal_reference","production"}
def req(v,k):
 if not isinstance(v,str) or not v.strip():raise ValueError(f"{k}: non-empty string required")
 return v.strip()
def arr(v,k,empty=False):
 if not isinstance(v,list) or any(not isinstance(x,str) or not x.strip() for x in v):raise ValueError(f"{k}: string array required")
 a=[x.strip() for x in v]
 if len(a)!=len(set(a)) or (not a and not empty):raise ValueError(f"{k}: duplicate or empty values")
 return a
def compile_physics_research(b):
 if not isinstance(b,dict):raise ValueError("brief must be an object")
 allowed={"project_id","review_completed","team_member_ids","scope","sources","materials","phenomena","open_questions","decision"}
 if set(b)-allowed:raise ValueError("unknown fields: "+str(sorted(set(b)-allowed)))
 project=req(b.get("project_id"),"project_id")
 if not isinstance(b.get("review_completed"),bool):raise ValueError("review_completed must be boolean")
 team=set(arr(b.get("team_member_ids"),"team_member_ids"))
 sc=b.get("scope")
 if not isinstance(sc,dict) or set(sc)!={"application","visual_style","target_platform"}:raise ValueError("scope fields invalid")
 scope={k:req(sc[k],k) for k in sc}
 sources={};sf={"source_id","title","creator","source_url","source_type","published_at","accessed_at","rights_status","permitted_use","reviewer_id","limitations"}
 for s in b.get("sources",[]):
  if not isinstance(s,dict) or set(s)!=sf:raise ValueError("source fields invalid")
  sid=req(s["source_id"],"source_id")
  if sid in sources:raise ValueError("duplicate source_id")
  u=urlsplit(s["source_url"])
  if u.scheme not in {"http","https"} or not u.hostname:raise ValueError("source_url must be absolute http(s)")
  for k in ("title","creator","source_type","published_at","accessed_at"):req(s[k],k)
  if s["rights_status"] not in RIGHTS or s["permitted_use"] not in USES:raise ValueError("invalid rights/use status")
  if s["reviewer_id"] not in team:raise ValueError("reviewer must belong to team")
  if s["rights_status"] not in {"cleared","licensed","public_domain"} and s["permitted_use"]=="production":raise ValueError("unresolved rights block production use")
  sources[sid]={**s,"limitations":arr(s["limitations"],"limitations",True)}
 mats={};mf={"material_id","source_id","name","material_kind","state_and_conditions","physical_properties","response_to_forces","surface_and_optical_properties","thermal_properties","variation_factors","evidence_type","confidence","production_translation","limitations"}
 for m in b.get("materials",[]):
  if not isinstance(m,dict) or set(m)!=mf:raise ValueError("material fields invalid")
  mid=req(m["material_id"],"material_id")
  if mid in mats:raise ValueError("duplicate material_id")
  sid=req(m["source_id"],"source_id")
  if sid not in sources:raise ValueError("material references unknown source")
  if m["material_kind"] not in KINDS:raise ValueError("invalid material_kind")
  if m["evidence_type"] not in EVIDENCE or m["confidence"] not in {"high","medium","low","unrated"}:raise ValueError("invalid material evidence/confidence")
  if m["evidence_type"] in {"hypothesis","unknown"} and m["confidence"]=="high":raise ValueError("hypothesis/unknown cannot be high confidence")
  if m["evidence_type"] in {"observed","measured","documented"} and m["confidence"]=="unrated":raise ValueError("documented evidence needs confidence")
  for k in ("name","state_and_conditions","physical_properties","response_to_forces","surface_and_optical_properties","thermal_properties"):req(m[k],k)
  mats[mid]={**m,"source_id":sid}
 phens={};pf={"phenomenon_id","source_id","name","phenomenon_type","initial_conditions","driving_forces","process_description","temporal_profile","spatial_scale","measurable_parameters","visual_cues","interactions","evidence_type","confidence","production_translation","safety_constraints"}
 for p in b.get("phenomena",[]):
  if not isinstance(p,dict) or set(p)!=pf:raise ValueError("phenomenon fields invalid")
  pid=req(p["phenomenon_id"],"phenomenon_id")
  if pid in phens:raise ValueError("duplicate phenomenon_id")
  sid=req(p["source_id"],"source_id")
  if sid not in sources:raise ValueError("phenomenon references unknown source")
  if p["phenomenon_type"] not in PHENOMENA:raise ValueError("invalid phenomenon_type")
  if p["evidence_type"] not in EVIDENCE or p["confidence"] not in {"high","medium","low","unrated"}:raise ValueError("invalid phenomenon evidence/confidence")
  if p["evidence_type"] in {"hypothesis","unknown"} and p["confidence"]=="high":raise ValueError("hypothesis/unknown cannot be high confidence")
  if p["evidence_type"] in {"observed","measured","documented"} and p["confidence"]=="unrated":raise ValueError("documented evidence needs confidence")
  for k in ("name","initial_conditions","driving_forces","process_description","temporal_profile","spatial_scale"):req(p[k],k)
  for k in ("measurable_parameters","visual_cues","interactions","production_translation","safety_constraints"):arr(p[k],k,k in {"production_translation","safety_constraints"})
  phens[pid]={**p,"source_id":sid}
 questions=arr(b.get("open_questions",[]),"open_questions",True);gaps=[]
 if not b["review_completed"]:gaps.append("review_completed")
 if not sources:gaps.append("sources")
 if not mats and not phens:gaps.append("research_records")
 if any(s["rights_status"] in {"unknown","permission_pending","restricted"} for s in sources.values()):gaps.append("rights_review")
 if any(s["permitted_use"]=="research_only" for s in sources.values()):gaps.append("research_only_sources")
 uncertain=any(x["evidence_type"] in {"hypothesis","unknown"} for x in list(mats.values())+list(phens.values()))
 status="NEEDS_INPUT" if gaps else ("OPEN_ANALYSIS" if questions or uncertain else "READY_FOR_APPROVAL")
 approval=None;d=b.get("decision")
 if d is not None:
  if not isinstance(d,dict) or set(d)!={"status","approved_by","approved_at"} or d["status"]!="APPROVED" or d["approved_by"] not in team:raise ValueError("invalid human approval")
  from datetime import date
  try:date.fromisoformat(d["approved_at"][:10])
  except (ValueError,TypeError):raise ValueError("approved_at must contain ISO date")
  if status!="READY_FOR_APPROVAL":raise ValueError("cannot approve incomplete physics dossier")
  status,approval="LOCKED",d
 out={"item_id":"GEN-PROD-043","project_id":project,"scope":scope,"sources":[sources[k] for k in sorted(sources)],"materials":[mats[k] for k in sorted(mats)],"phenomena":[phens[k] for k in sorted(phens)],"counts":{"sources":len(sources),"materials":len(mats),"phenomena":len(phens),"by_material_kind":{k:sum(m["material_kind"]==k for m in mats.values()) for k in sorted(KINDS)},"by_phenomenon_type":{k:sum(p["phenomenon_type"]==k for p in phens.values()) for k in sorted(PHENOMENA)},"by_evidence_type":{k:sum(x["evidence_type"]==k for x in list(mats.values())+list(phens.values())) for k in sorted(EVIDENCE)}},"gaps":sorted(set(gaps)),"open_questions":questions,"warnings":["Physical properties depend on composition, temperature, pressure, scale, moisture, geometry and other stated conditions.","Numeric measurements must include units and traceable source records; the compiler does not infer missing units.","Visual simplification is a production choice, not a claim of physical accuracy.","Fire, electricity, pressure, chemicals and environmental hazards require qualified safety review before practical production."],"status":status,"approval":approval}
 out["physics_research_sha256"]=hashlib.sha256(json.dumps(out,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 return out
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("input",type=Path);p.add_argument("-o","--output",type=Path);a=p.parse_args(argv)
 try:
  raw=json.dumps(compile_physics_research(json.loads(a.input.read_text(encoding="utf-8"))),ensure_ascii=False,indent=2)+"\n"
  if a.output:a.output.write_text(raw,encoding="utf-8")
  else:sys.stdout.write(raw)
  return 0
 except (OSError,json.JSONDecodeError,ValueError) as e:print("GEN-PROD-043 ERROR:",e,file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
