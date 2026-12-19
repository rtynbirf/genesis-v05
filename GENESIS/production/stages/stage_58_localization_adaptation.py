"""GENESIS Stage 58: localization_adaptation; source items 1277-1290."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(1277,"distribution_languages","artifact"),(1278,"script_translation","artifact"),(1279,"dialogue_adaptation","artifact"),(1280,"humor_cultural_adaptation","artifact"),(1281,"voice_re_recording","artifact"),(1282,"localized_audio_tracks","artifact"),(1283,"localized_subtitles","artifact"),(1284,"on_screen_text_translation","artifact"),(1285,"localized_credits","artifact"),(1286,"pronunciation_review","review"),(1287,"localization_sync_review","review"),(1288,"semantic_fidelity_review","review"),(1289,"language_version_review","review"),(1290,"localization_package","artifact")]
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
   issues.append(StageIssue(1290,key,"INVALID_UPSTREAM_HASH","Upstream value must be SHA-256"))
 result={"artifact_type":"GENESIS_STAGE_58_PACKAGE","schema_version":"1.0.0","source_items":list(range(1277,1291)),"upstream":dict(sorted(upstream.items())),"payload":dict(payload),"validation_issues":[i.__dict__ for i in issues],"status":"READY_FOR_REVIEW" if not issues else "NEEDS_INPUT"}
 result["sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest()
 return result
