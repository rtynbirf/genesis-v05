"""Stage 25: animation-ready character validation (575-588)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
REVIEWS=[(575,"scene_compatibility"),(576,"prop_interaction"),(577,"environment_contact"),(578,"production_scene_compatibility"),(579,"prop_interaction_validation"),(580,"environment_contact_validation"),(581,"test_animations"),(582,"pose_expressiveness"),(583,"character_stability"),(584,"deformation_validation"),(585,"character_identity"),(586,"character_identity_package_compliance")]
FIELDS=[(n,f,"artifact_map" if n in (581,587) else "review") for n,f in REVIEWS]+[(587,"animation_ready_asset","artifact_map"),(588,"approval","approval")]
@dataclass(frozen=True)
class ReadinessIssue:
 source_number:int; field:str; code:str; message:str
def _s(v): return isinstance(v,str) and bool(v.strip())
def _a(v): return isinstance(v,Mapping) and all(_s(v.get(k)) for k in ("artifact_id","uri","description","version"))
def validate_animation_readiness(p:Mapping[str,Any]):
 out=[]
 for n,f,k in FIELDS:
  v=p.get(f)
  ok=(isinstance(v,Mapping) and bool(v) and all(_s(x) and _a(y) for x,y in v.items())) if k=="artifact_map" else (isinstance(v,Mapping) and v.get("result")=="pass" and _s(v.get("reviewer")) and _s(v.get("notes"))) if k=="review" else (isinstance(v,Mapping) and v.get("approved") in (True,False) and _s(v.get("approver")) and _s(v.get("decision_id")))
  if f not in p: out.append(ReadinessIssue(n,f,"MISSING",f"Missing source item {n}"))
  elif not ok: out.append(ReadinessIssue(n,f,"INVALID",f"Invalid source item {n}"))
 if isinstance(p.get("approval"),Mapping) and p["approval"].get("approved") is True:
  for n,f,k in FIELDS:
   if k=="review" and (not isinstance(p.get(f),Mapping) or p[f].get("result")!="pass"): out.append(ReadinessIssue(588,"approval","READINESS_GATE_FAILED",f"{f} must pass"))
 return out
def _canon(v): return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str)
def build_animation_ready_package(p:Mapping[str,Any],*,rig_sha256:str,model_sha256:str,character_identity_sha256:str,environment_sha256:str):
 issues=validate_animation_readiness(p); upstream={"rig_sha256":rig_sha256,"model_sha256":model_sha256,"character_identity_sha256":character_identity_sha256,"environment_sha256":environment_sha256}
 for k,v in upstream.items():
  if not _s(v) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v.lower()): issues.append(ReadinessIssue(588,k,"INVALID_UPSTREAM_HASH","Valid upstream SHA-256 required"))
 approved=isinstance(p.get("approval"),Mapping) and p["approval"].get("approved") is True
 r={"artifact_type":"GENESIS_ANIMATION_READY_CHARACTER_PACKAGE","schema_version":"1.0.0","source_items":list(range(575,589)),"upstream":upstream,"payload":dict(p),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_SHOT_ANIMATION" if approved else "HUMAN_APPROVAL_REQUIRED")}
 r["sha256"]=hashlib.sha256(_canon(r).encode()).hexdigest(); return r
