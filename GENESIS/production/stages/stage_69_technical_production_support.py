"""GENESIS Stage 69: technical_production_support; source items 1500-1520."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(1500,"technical_architecture"),(1501,"software_environment"),(1502,"tool_installation"),(1503,"software_version_management"),(1504,"dependency_management"),(1505,"automation_tools"),(1506,"production_scripts"),(1507,"import_export_systems"),(1508,"file_validation_systems"),(1509,"preview_generation_systems"),(1510,"automated_scene_build_systems"),(1511,"batch_rendering_systems"),(1512,"failure_recovery_systems"),(1513,"compute_resource_monitoring"),(1514,"disk_space_monitoring"),(1515,"performance_monitoring"),(1516,"license_management"),(1517,"backup_management"),(1518,"security_management"),(1519,"technical_decision_documentation"),(1520,"production_infrastructure_support")]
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
   issues.append(StageIssue(1520,key,"INVALID_UPSTREAM_HASH","Upstream value must be SHA-256"))
 result={"artifact_type":"GENESIS_STAGE_69_PACKAGE","schema_version":"1.0.0","source_items":list(range(1500,1521)),"upstream":dict(sorted(upstream.items())),"payload":dict(payload),"validation_issues":[i.__dict__ for i in issues],"status":"READY_FOR_REVIEW" if not issues else "NEEDS_INPUT"}
 result["sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest()
 return result
