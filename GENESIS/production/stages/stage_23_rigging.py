"""Stage 23: character and prop rigging (522-555)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(522,"skeleton_design","artifact_map"),(523,"bone_system","artifact_map"),(524,"bone_hierarchy","artifact_map"),(525,"rig_controllers","artifact_map"),(526,"body_controls","artifact_map"),(527,"arm_controls","artifact_map"),(528,"leg_controls","artifact_map"),(529,"spine_controls","artifact_map"),(530,"head_controls","artifact_map"),(531,"eye_controls","artifact_map"),(532,"facial_rig","artifact_map"),(533,"lip_controls","artifact_map"),(534,"brow_controls","artifact_map"),(535,"eyelid_controls","artifact_map"),(536,"blend_shapes","artifact_map"),(537,"deformation_systems","artifact_map"),(538,"skin_weights","artifact_map"),(539,"motion_constraints","artifact_map"),(540,"ik_system","artifact_map"),(541,"fk_system","artifact_map"),(542,"ik_fk_switching","artifact_map"),(543,"prop_interaction_systems","artifact_map"),(544,"prop_holding_systems","artifact_map"),(545,"surface_contact_systems","artifact_map"),(546,"cloth_deformation_systems","artifact_map"),(547,"utility_controls","artifact_map"),(548,"animator_ui","artifact_map"),(549,"motion_range_tests","review"),(550,"extreme_pose_tests","review"),(551,"deformation_tests","review"),(552,"facial_expression_tests","review"),(553,"performance_tests","review"),(554,"rig_documentation","review"),(555,"approval","approval")]
@dataclass(frozen=True)
class RigIssue:
 source_number:int; field:str; code:str; message:str
def _s(v): return isinstance(v,str) and bool(v.strip())
def _a(v): return isinstance(v,Mapping) and all(_s(v.get(k)) for k in ("artifact_id","uri","description","version"))
def validate_rig(p:Mapping[str,Any]):
 out=[]
 for n,f,k in FIELDS:
  v=p.get(f)
  if k=="artifact_map": ok=isinstance(v,Mapping) and bool(v) and all(_s(x) and _a(y) for x,y in v.items())
  elif k=="review": ok=isinstance(v,Mapping) and v.get("result")=="pass" and _s(v.get("reviewer")) and _s(v.get("notes"))
  else: ok=isinstance(v,Mapping) and v.get("approved") in (True,False) and _s(v.get("approver")) and _s(v.get("decision_id"))
  if f not in p: out.append(RigIssue(n,f,"MISSING",f"Missing source item {n}: {f}"))
  elif not ok: out.append(RigIssue(n,f,"INVALID",f"Invalid source item {n}: {f}"))
 if isinstance(p.get("approval"),Mapping) and p["approval"].get("approved") is True:
  for n,f,k in FIELDS:
   if k=="review" and (not isinstance(p.get(f),Mapping) or p[f].get("result")!="pass"): out.append(RigIssue(555,"approval","TEST_GATE_FAILED",f"{f} must pass"))
 return out
def _canon(v): return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str)
def build_rig_package(p:Mapping[str,Any],*,model_package_sha256:str,geometry_sha256:str,shading_sha256:str,character_identity_sha256:str):
 issues=validate_rig(p); upstream={"model_package_sha256":model_package_sha256,"geometry_sha256":geometry_sha256,"shading_sha256":shading_sha256,"character_identity_sha256":character_identity_sha256}
 for k,v in upstream.items():
  if not _s(v) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v.lower()): issues.append(RigIssue(555,k,"INVALID_UPSTREAM_HASH","Valid upstream SHA-256 required"))
 approved=isinstance(p.get("approval"),Mapping) and p["approval"].get("approved") is True
 r={"artifact_type":"GENESIS_RIG_PACKAGE","schema_version":"1.0.0","source_items":list(range(522,556)),"upstream":upstream,"payload":dict(p),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_ANIMATION" if approved else "HUMAN_APPROVAL_REQUIRED")}
 r["sha256"]=hashlib.sha256(_canon(r).encode()).hexdigest(); return r
