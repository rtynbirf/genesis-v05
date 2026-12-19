"""GENESIS Stage 50: picture_technical_qc; source items 1113-1136."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(1113,"video_stream_integrity_review","artifact"),(1114,"per_frame_resolution_review","artifact"),(1115,"frame_rate_review","artifact"),(1116,"duration_review","artifact"),(1117,"frame_sequence_review","artifact"),(1118,"missing_frames_review","artifact"),(1119,"duplicate_frames_review","artifact"),(1120,"black_frames_review","artifact"),(1121,"static_frames_review","artifact"),(1122,"flicker_review","artifact"),(1123,"image_jumps_review","artifact"),(1124,"tears_review","artifact"),(1125,"visual_artifacts_review","artifact"),(1126,"broken_textures_review","artifact"),(1127,"invalid_materials_review","artifact"),(1128,"geometry_intersections_review","artifact"),(1129,"shadow_errors_review","artifact"),(1130,"render_errors_review","artifact"),(1131,"alpha_channels_review","artifact"),(1132,"color_space_review","artifact"),(1133,"gamma_review","artifact"),(1134,"color_transforms_review","artifact"),(1135,"technical_spec_compliance_review","artifact"),(1136,"technical_qc_report","artifact")]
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
 for number,field,kind in FIELDS:
  value=payload.get(field)
  valid=isinstance(value,Mapping) and bool(value) and all(_text(k) and _artifact(v) for k,v in value.items())
  if field not in payload: issues.append(StageIssue(number,field,"MISSING",f"Missing source item {number}"))
  elif not valid: issues.append(StageIssue(number,field,"INVALID",f"Invalid source item {number}"))
 return issues
def build_package(payload:Mapping[str,Any],**upstream):
 issues=validate(payload)
 for key,value in upstream.items():
  if not _text(value) or len(value)!=64 or any(c not in "0123456789abcdef" for c in value.lower()):
   issues.append(StageIssue(1136,key,"INVALID_UPSTREAM_HASH","Upstream value must be SHA-256"))
 result={"artifact_type":"GENESIS_STAGE_50_PACKAGE","schema_version":"1.0.0","source_items":list(range(1113,1137)),"upstream":dict(sorted(upstream.items())),"payload":dict(payload),"validation_issues":[i.__dict__ for i in issues],"status":"READY_FOR_QC_REVIEW" if not issues else "NEEDS_INPUT"}
 result["sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest()
 return result
