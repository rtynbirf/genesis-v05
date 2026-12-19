"""GENESIS Stage 65: traditional_2d_animation; source items 1412-1440."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(1412,"clean_character_models"),(1413,"construction_sheets"),(1414,"animation_layers"),(1415,"key_animation_drawings"),(1416,"in_between_drawings"),(1417,"exposure_sheets"),(1418,"timing_setup"),(1419,"spacing_setup"),(1420,"frame_sequence_review"),(1421,"rough_animation"),(1422,"rough_animation_review"),(1423,"cleanup_animation"),(1424,"line_cleanliness_review"),(1425,"character_model_consistency_review"),(1426,"drawing_continuity_review"),(1427,"final_line_art"),(1428,"color_fills"),(1429,"color_layers"),(1430,"character_coloring"),(1431,"object_coloring"),(1432,"multiplane_backgrounds"),(1433,"depth_planes"),(1434,"camera_moves"),(1435,"digital_exposure_sheets"),(1436,"animation_layer_assembly"),(1437,"line_flicker_review"),(1438,"color_break_review"),(1439,"character_stability_review"),(1440,"final_2d_acceptance")]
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
   issues.append(StageIssue(1440,key,"INVALID_UPSTREAM_HASH","Upstream value must be SHA-256"))
 result={"artifact_type":"GENESIS_STAGE_65_PACKAGE","schema_version":"1.0.0","source_items":list(range(1412,1441)),"upstream":dict(sorted(upstream.items())),"payload":dict(payload),"validation_issues":[i.__dict__ for i in issues],"status":"READY_FOR_REVIEW" if not issues else "NEEDS_INPUT"}
 result["sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest()
 return result
