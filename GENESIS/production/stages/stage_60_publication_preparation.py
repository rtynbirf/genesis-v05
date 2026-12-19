"""GENESIS Stage 60: publication_preparation; source items 1309-1330."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(1309,"platform_selection","artifact"),(1310,"platform_requirements_review","review"),(1311,"account_channel_readiness","artifact"),(1312,"publication_structure","artifact"),(1313,"final_file_upload","artifact"),(1314,"cover_upload","artifact"),(1315,"description_upload","artifact"),(1316,"tag_configuration","artifact"),(1317,"subtitle_upload","artifact"),(1318,"language_configuration","artifact"),(1319,"category_configuration","artifact"),(1320,"age_restriction_configuration","artifact"),(1321,"publication_schedule","artifact"),(1322,"availability_configuration","artifact"),(1323,"copyright_check","review"),(1324,"platform_transcode_review","review"),(1325,"post_upload_playback_review","review"),(1326,"desktop_display_review","review"),(1327,"tv_display_review","review"),(1328,"mobile_display_review","review"),(1329,"cover_description_review","review"),(1330,"publication_readiness_approval","review")]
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
   issues.append(StageIssue(1330,key,"INVALID_UPSTREAM_HASH","Upstream value must be SHA-256"))
 result={"artifact_type":"GENESIS_STAGE_60_PACKAGE","schema_version":"1.0.0","source_items":list(range(1309,1331)),"upstream":dict(sorted(upstream.items())),"payload":dict(payload),"validation_issues":[i.__dict__ for i in issues],"status":"READY_FOR_EXECUTION" if not issues else "NEEDS_INPUT"}
 result["sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest()
 return result
