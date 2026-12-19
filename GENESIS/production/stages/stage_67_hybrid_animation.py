"""GENESIS Stage 67: hybrid_animation; source items 1463-1480."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(1463,"2d_3d_mix_definition"),(1464,"integration_methods"),(1465,"art_style_alignment"),(1466,"perspective_alignment"),(1467,"scale_alignment"),(1468,"frame_rate_alignment"),(1469,"3d_base_for_2d"),(1470,"2d_over_3d_elements"),(1471,"drawn_animation_integration"),(1472,"3d_character_integration"),(1473,"2d_background_integration"),(1474,"3d_environment_integration"),(1475,"shadow_alignment"),(1476,"lighting_alignment"),(1477,"outline_alignment"),(1478,"image_unity_review"),(1479,"hybrid_compositing"),(1480,"final_hybrid_image_review")]
@dataclass(frozen=True)
class StageIssue:
 source_number:int
 field:str
 code:str
 message:str
def _text(v): return isinstance(v,str) and bool(v.strip())
def _artifact(v): return isinstance(v,Mapping) and all(_text(v.get(k)) for k in ("artifact_id","uri","description","version"))
def validate(payload:Mapping[str,Any]):
 issues=[]
 for number,field in FIELDS:
  value=payload.get(field)
  valid=isinstance(value,Mapping) and bool(value) and all(_text(k) and _artifact(v) for k,v in value.items())
  if field not in payload: issues.append(StageIssue(number,field,"MISSING",f"Missing source item {number}"))
  elif not valid: issues.append(StageIssue(number,field,"INVALID",f"Invalid source item {number}"))
 return issues
def build_package(payload:Mapping[str,Any],**upstream):
 issues=validate(payload)
 for key,value in upstream.items():
  if not _text(value) or len(value)!=64 or any(c not in "0123456789abcdef" for c in value.lower()):
   issues.append(StageIssue(1480,key,"INVALID_UPSTREAM_HASH","Upstream value must be SHA-256"))
 result={"artifact_type":"GENESIS_STAGE_67_PACKAGE","schema_version":"1.0.0","source_items":list(range(1463,1481)),"upstream":dict(sorted(upstream.items())),"payload":dict(payload),"validation_issues":[i.__dict__ for i in issues],"status":"READY_FOR_REVIEW" if not issues else "NEEDS_INPUT"}
 result["sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest()
 return result
