"""Stage 38: render_preparation (859-884)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(859,"asset_readiness","artifact"),(860,"final_animation_readiness","artifact"),(861,"simulation_readiness","artifact"),(862,"material_readiness","artifact"),(863,"texture_readiness","artifact"),(864,"camera_readiness","artifact"),(865,"lighting_readiness","artifact"),(866,"color_management","artifact"),(867,"renderer_settings","artifact"),(868,"sampling_quality","artifact"),(869,"output_resolution","artifact"),(870,"frame_range","artifact"),(871,"output_format","artifact"),(872,"render_layers","artifact"),(873,"render_passes","artifact"),(874,"aov_configuration","artifact"),(875,"masks_auxiliary_channels","artifact"),(876,"motion_blur","artifact"),(877,"denoising","artifact"),(878,"memory_management","artifact"),(879,"distributed_rendering","artifact"),(880,"test_frames","artifact"),(881,"test_frame_analysis","artifact"),(882,"render_time_review","review"),(883,"technical_error_review","review"),(884,"render_setup_approval","approval")]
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
    if k=="review" and (not isinstance(p.get(f),Mapping) or p[f].get("result")!="pass"): out.append(StageIssue(884,af,"REVIEW_GATE_FAILED",f"{f} must pass"))
 return out
def build_package(p:Mapping[str,Any],**upstream):
 issues=validate(p)
 for k,v in upstream.items():
  if not _s(v) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v.lower()): issues.append(StageIssue(884,k,"INVALID_UPSTREAM_HASH","Valid SHA-256 required"))
 a=next((p.get(f) for _,f,k in FIELDS if k=="approval"),None); approved=isinstance(a,Mapping) and a.get("approved") is True
 r={"artifact_type":"GENESIS_STAGE_38_PACKAGE","schema_version":"1.0.0","source_items":list(range(859,885)),"upstream":dict(sorted(upstream.items())),"payload":dict(p),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_NEXT_STAGE" if approved else "HUMAN_APPROVAL_REQUIRED")}
 r["sha256"]=hashlib.sha256(json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest(); return r
