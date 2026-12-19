"""Stage 27: shot layout and staging (608-628)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(608,"approved_shot","artifact_map"),(609,"director_brief","artifact_map"),(610,"composition_blueprint","artifact_map"),(611,"camera_package","artifact_map"),(612,"animatic_reference","artifact_map"),(613,"character_placements","artifact_map"),(614,"object_placements","artifact_map"),(615,"environment_placements","artifact_map"),(616,"camera_setup","artifact_map"),(617,"shot_scale","artifact_map"),(618,"camera_angle","artifact_map"),(619,"camera_motion","artifact_map"),(620,"character_trajectories","artifact_map"),(621,"occlusion_map","artifact_map"),(622,"spatial_depth_review","review"),(623,"staging_review","review"),(624,"action_readability_review","review"),(625,"layout_playblast","artifact_map"),(626,"director_review","review"),(627,"revision_record","artifact_map"),(628,"layout_approval","approval")]
@dataclass(frozen=True)
class LayoutIssue:
 source_number:int; field:str; code:str; message:str
def _s(v): return isinstance(v,str) and bool(v.strip())
def _a(v): return isinstance(v,Mapping) and all(_s(v.get(k)) for k in ("artifact_id","uri","description","version"))
def validate_layout(p:Mapping[str,Any]):
 out=[]
 for n,f,k in FIELDS:
  v=p.get(f)
  if k=="artifact_map": ok=isinstance(v,Mapping) and bool(v) and all(_s(x) and _a(y) for x,y in v.items())
  elif k=="review": ok=isinstance(v,Mapping) and v.get("result")=="pass" and _s(v.get("reviewer")) and _s(v.get("notes"))
  else: ok=isinstance(v,Mapping) and v.get("approved") in (True,False) and _s(v.get("approver")) and _s(v.get("decision_id"))
  if f not in p: out.append(LayoutIssue(n,f,"MISSING",f"Missing source item {n}"))
  elif not ok: out.append(LayoutIssue(n,f,"INVALID",f"Invalid source item {n}"))
 if isinstance(p.get("layout_approval"),Mapping) and p["layout_approval"].get("approved") is True:
  for n,f,k in FIELDS:
   if k=="review" and (not isinstance(p.get(f),Mapping) or p[f].get("result")!="pass"): out.append(LayoutIssue(628,"layout_approval","LAYOUT_GATE_FAILED",f"{f} must pass"))
 return out
def _canon(v): return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str)
def build_layout_package(p:Mapping[str,Any],*,shot_assembly_sha256:str,composition_sha256:str,camera_sha256:str,animatic_sha256:str):
 issues=validate_layout(p); upstream={"shot_assembly_sha256":shot_assembly_sha256,"composition_sha256":composition_sha256,"camera_sha256":camera_sha256,"animatic_sha256":animatic_sha256}
 for k,v in upstream.items():
  if not _s(v) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v.lower()): issues.append(LayoutIssue(628,k,"INVALID_UPSTREAM_HASH","Valid upstream SHA-256 required"))
 approved=isinstance(p.get("layout_approval"),Mapping) and p["layout_approval"].get("approved") is True
 r={"artifact_type":"GENESIS_SHOT_LAYOUT_PACKAGE","schema_version":"1.0.0","source_items":list(range(608,629)),"upstream":upstream,"payload":dict(p),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_ANIMATION" if approved else "HUMAN_APPROVAL_REQUIRED")}
 r["sha256"]=hashlib.sha256(_canon(r).encode()).hexdigest(); return r
