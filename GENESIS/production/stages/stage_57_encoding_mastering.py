"""GENESIS Stage 57: encoding_mastering; source items 1255-1276."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(1255,"master_format","artifact"),(1256,"distribution_format","artifact"),(1257,"video_codec","artifact"),(1258,"audio_codec","artifact"),(1259,"bitrate_profile","artifact"),(1260,"encoding_profile","artifact"),(1261,"color_format","artifact"),(1262,"color_bit_depth","artifact"),(1263,"frame_rate","artifact"),(1264,"resolution","artifact"),(1265,"aspect_ratio","artifact"),(1266,"audio_parameters","artifact"),(1267,"master_export","artifact"),(1268,"distribution_export","artifact"),(1269,"additional_resolutions","artifact"),(1270,"lightweight_versions","artifact"),(1271,"archive_version","artifact"),(1272,"encoding_validation","artifact"),(1273,"compression_quality_review","review"),(1274,"av_sync_review","review"),(1275,"exported_files_review","review"),(1276,"delivery_master_approval","artifact")]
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
  valid=(isinstance(value,Mapping) and bool(value) and all(_text(k) and _artifact(v) for k,v in value.items())) if kind=="artifact" else (isinstance(value,Mapping) and value.get("result")=="pass" and _text(value.get("reviewer")) and _text(value.get("notes")))
  if field not in payload: issues.append(StageIssue(number,field,"MISSING",f"Missing source item {number}"))
  elif not valid: issues.append(StageIssue(number,field,"INVALID",f"Invalid source item {number}"))
 return issues
def build_package(payload:Mapping[str,Any],**upstream):
 issues=validate(payload)
 for key,value in upstream.items():
  if not _text(value) or len(value)!=64 or any(c not in "0123456789abcdef" for c in value.lower()):
   issues.append(StageIssue(1276,key,"INVALID_UPSTREAM_HASH","Upstream value must be SHA-256"))
 result={"artifact_type":"GENESIS_STAGE_57_PACKAGE","schema_version":"1.0.0","source_items":list(range(1255,1277)),"upstream":dict(sorted(upstream.items())),"payload":dict(payload),"validation_issues":[i.__dict__ for i in issues],"status":"READY_FOR_REVIEW" if not issues else "NEEDS_INPUT"}
 result["sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest()
 return result
