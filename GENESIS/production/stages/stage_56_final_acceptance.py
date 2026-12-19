"""GENESIS Stage 56: final_acceptance; source items 1237-1254."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(1237,"review_screening_plan","artifact"),(1238,"full_work_screening","artifact"),(1239,"scene_acceptance_reviews","artifact"),(1240,"shot_acceptance_reviews","artifact"),(1241,"voice_track_acceptance","review"),(1242,"music_track_acceptance","review"),(1243,"sound_effects_acceptance","review"),(1244,"titles_acceptance","review"),(1245,"subtitles_acceptance","review"),(1246,"technical_parameters_acceptance","review"),(1247,"deliverables_completeness_review","review"),(1248,"qc_report_review","review"),(1249,"correction_list_review","review"),(1250,"artistic_quality_approval","review"),(1251,"technical_quality_approval","review"),(1252,"legal_readiness_approval","review"),(1253,"production_approval_signature","artifact"),(1254,"final_approved_status","artifact")]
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
   issues.append(StageIssue(1254,key,"INVALID_UPSTREAM_HASH","Upstream value must be SHA-256"))
 result={"artifact_type":"GENESIS_STAGE_56_PACKAGE","schema_version":"1.0.0","source_items":list(range(1237,1255)),"upstream":dict(sorted(upstream.items())),"payload":dict(payload),"validation_issues":[i.__dict__ for i in issues],"status":"READY_FOR_DECISION" if not issues else "NEEDS_INPUT"}
 result["sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest()
 return result
