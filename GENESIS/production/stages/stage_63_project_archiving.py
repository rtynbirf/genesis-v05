"""GENESIS Stage 63: project_archiving; source items 1363-1387."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(1363,"source_files_collection"),(1364,"final_assets_collection"),(1365,"models_collection"),(1366,"textures_collection"),(1367,"rigs_collection"),(1368,"animations_collection"),(1369,"production_scenes_collection"),(1370,"render_sequences_collection"),(1371,"compositing_projects_collection"),(1372,"source_audio_collection"),(1373,"music_sources_collection"),(1374,"editing_project_collection"),(1375,"final_video_collection"),(1376,"technical_documentation_collection"),(1377,"production_reports_collection"),(1378,"approvals_collection"),(1379,"version_history_collection"),(1380,"file_integrity_verification"),(1381,"checksums_generation"),(1382,"backup_creation"),(1383,"restore_test"),(1384,"archive_master_package"),(1385,"archive_manifest"),(1386,"storage_location_registration"),(1387,"archive_package_approval")]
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
   issues.append(StageIssue(1387,key,"INVALID_UPSTREAM_HASH","Upstream value must be SHA-256"))
 result={"artifact_type":"GENESIS_STAGE_63_PACKAGE","schema_version":"1.0.0","source_items":list(range(1363,1388)),"upstream":dict(sorted(upstream.items())),"payload":dict(payload),"validation_issues":[i.__dict__ for i in issues],"status":"READY_FOR_REVIEW" if not issues else "NEEDS_INPUT"}
 result["sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest()
 return result
