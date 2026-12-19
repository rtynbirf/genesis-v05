"""GENESIS Stage 54: audience_platform_compliance; source items 1204-1218."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(1204,"age_appropriateness_review","review"),(1205,"content_review","review"),(1206,"undesirable_scenes_review","review"),(1207,"educational_accuracy_review","review"),(1208,"dialogue_clarity_review","review"),(1209,"text_readability_review","review"),(1210,"audio_loudness_review","review"),(1211,"visual_comfort_review","review"),(1212,"flash_safety_review","review"),(1213,"subtitle_accessibility_review","review"),(1214,"language_versions_review","review"),(1215,"platform_requirements_review","review"),(1216,"content_rights_review","review"),(1217,"voice_material_consent_review","review"),(1218,"audience_compliance_report","artifact")]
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
   issues.append(StageIssue(1218,key,"INVALID_UPSTREAM_HASH","Upstream value must be SHA-256"))
 result={"artifact_type":"GENESIS_STAGE_54_PACKAGE","schema_version":"1.0.0","source_items":list(range(1204,1219)),"upstream":dict(sorted(upstream.items())),"payload":dict(payload),"validation_issues":[i.__dict__ for i in issues],"status":"READY_FOR_DECISION" if not issues else "NEEDS_INPUT"}
 result["sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest()
 return result
