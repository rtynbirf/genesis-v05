"""Stage 36: effects_simulation (805-832)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(805,"effects_analysis","artifact"),(806,"physical_parameters","artifact"),(807,"simulation_scale","artifact"),(808,"collision_geometry","artifact"),(809,"motion_sources","artifact"),(810,"particle_systems","artifact"),(811,"cloth_simulation","artifact"),(812,"hair_simulation","artifact"),(813,"fur_simulation","artifact"),(814,"fluid_simulation","artifact"),(815,"water_simulation","artifact"),(816,"fire_simulation","artifact"),(817,"smoke_simulation","artifact"),(818,"dust_simulation","artifact"),(819,"snow_simulation","artifact"),(820,"rain_simulation","artifact"),(821,"wind_simulation","artifact"),(822,"destruction_simulation","artifact"),(823,"collision_simulation","artifact"),(824,"soft_body_simulation","artifact"),(825,"rigid_body_simulation","artifact"),(826,"procedural_effects","artifact"),(827,"art_directed_simulation_adjustments","artifact"),(828,"compute_optimization","artifact"),(829,"simulation_stability_review","review"),(830,"simulation_repeatability_review","review"),(831,"animation_sync_review","review"),(832,"simulation_approval","approval")]
@dataclass(frozen=True)
class StageIssue:
 source_number:int; field:str; code:str; message:str
def _s(v): return isinstance(v,str) and bool(v.strip())
def _a(v): return isinstance(v,Mapping) and all(_s(v.get(k)) for k in ("artifact_id","uri","description","version"))
def validate(p:Mapping[str,Any]):
 out=[]
 for n,f,k in FIELDS:
  v=p.get(f); ok=isinstance(v,Mapping) and bool(v) and all(_s(x) and _a(y) for x,y in v.items()) if k=="artifact" else isinstance(v,Mapping) and v.get("result")=="pass" and _s(v.get("reviewer")) and _s(v.get("notes")) if k=="review" else isinstance(v,Mapping) and v.get("approved") in (True,False) and _s(v.get("approver")) and _s(v.get("decision_id"))
  if f not in p: out.append(StageIssue(n,f,"MISSING",f"Missing source item {n}"))
  elif not ok: out.append(StageIssue(n,f,"INVALID",f"Invalid source item {n}"))
 if any(k=="approval" for _,_,k in FIELDS):
  af=next(f for _,f,k in FIELDS if k=="approval")
  if isinstance(p.get(af),Mapping) and p[af].get("approved") is True:
   for n,f,k in FIELDS:
    if k=="review" and (not isinstance(p.get(f),Mapping) or p[f].get("result")!="pass"): out.append(StageIssue(832,af,"REVIEW_GATE_FAILED",f"{f} must pass"))
 return out
def build_package(p:Mapping[str,Any],**upstream):
 issues=validate(p)
 for k,v in upstream.items():
  if not _s(v) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v.lower()): issues.append(StageIssue(832,k,"INVALID_UPSTREAM_HASH","Valid SHA-256 required"))
 a=next((p.get(f) for _,f,k in FIELDS if k=="approval"),None); approved=isinstance(a,Mapping) and a.get("approved") is True
 r={"artifact_type":"GENESIS_STAGE_36_PACKAGE","schema_version":"1.0.0","source_items":list(range(805,833)),"upstream":dict(sorted(upstream.items())),"payload":dict(p),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_NEXT_STAGE" if approved else "HUMAN_APPROVAL_REQUIRED")}
 r["sha256"]=hashlib.sha256(json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest(); return r
