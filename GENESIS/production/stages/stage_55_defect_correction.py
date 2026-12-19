"""GENESIS Stage 55: defect_correction; source items 1219-1236."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(1219,"defect_classification","artifact"),(1220,"severity_assessment","review"),(1221,"production_impact_assessment","review"),(1222,"affected_shots","artifact"),(1223,"affected_assets","artifact"),(1224,"dependency_impact_map","artifact"),(1225,"correction_tasks","artifact"),(1226,"owner_assignments","artifact"),(1227,"correction_records","artifact"),(1228,"reproduced_materials","artifact"),(1229,"rerender_records","artifact"),(1230,"recompositing_records","artifact"),(1231,"reedit_records","artifact"),(1232,"remix_records","artifact"),(1233,"retest_results","artifact"),(1234,"correction_log","artifact"),(1235,"defect_closure_records","artifact"),(1236,"critical_defect_clearance","artifact")]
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
   issues.append(StageIssue(1236,key,"INVALID_UPSTREAM_HASH","Upstream value must be SHA-256"))
 result={"artifact_type":"GENESIS_STAGE_55_PACKAGE","schema_version":"1.0.0","source_items":list(range(1219,1237)),"upstream":dict(sorted(upstream.items())),"payload":dict(payload),"validation_issues":[i.__dict__ for i in issues],"status":"READY_FOR_DECISION" if not issues else "NEEDS_INPUT"}
 result["sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest()
 return result
