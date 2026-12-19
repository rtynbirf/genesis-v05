"""GENESIS cross-cutting production systems; source items 1561-1585 (not a sequential stage)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(1561,"story_continuity_management"),(1562,"character_identity_management"),(1563,"style_identity_management"),(1564,"visual_bible_management"),(1565,"asset_management"),(1566,"version_control"),(1567,"quality_assurance"),(1568,"technical_validation"),(1569,"production_tracking"),(1570,"change_management"),(1571,"risk_management"),(1572,"dependency_management"),(1573,"feedback_management"),(1574,"approval_management"),(1575,"documentation_management"),(1576,"backup_management"),(1577,"performance_monitoring"),(1578,"cost_management"),(1579,"schedule_management"),(1580,"rights_management"),(1581,"data_integrity_management"),(1582,"production_knowledge_management"),(1583,"error_detection_recovery"),(1584,"automated_regression_testing"),(1585,"production_reporting")]
@dataclass(frozen=True)
class SystemIssue:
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
  if field not in payload: issues.append(SystemIssue(number,field,"MISSING",f"Missing cross-cutting system {number}"))
  elif not valid: issues.append(SystemIssue(number,field,"INVALID",f"Invalid cross-cutting system {number}"))
 return issues
def build_package(payload:Mapping[str,Any],**upstream):
 issues=validate(payload)
 for key,value in upstream.items():
  if not _text(value) or len(value)!=64 or any(c not in "0123456789abcdef" for c in value.lower()):
   issues.append(SystemIssue(1585,key,"INVALID_UPSTREAM_HASH","Upstream value must be SHA-256"))
 result={"artifact_type":"GENESIS_CROSS_CUTTING_SYSTEMS_PACKAGE","schema_version":"1.0.0","source_items":list(range(1561,1586)),"upstream":dict(sorted(upstream.items())),"payload":dict(payload),"validation_issues":[i.__dict__ for i in issues],"status":"READY_FOR_INTEGRATION" if not issues else "NEEDS_INPUT"}
 result["sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest()
 return result
