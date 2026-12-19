"""GENESIS Stage 70: production_management_communications; source items 1521-1546."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(1521,"production_task_planning"),(1522,"task_allocation"),(1523,"priority_management"),(1524,"deadline_management"),(1525,"dependency_management"),(1526,"workload_management"),(1527,"task_status_tracking"),(1528,"intermediate_result_tracking"),(1529,"review_screenings"),(1530,"approval_sessions"),(1531,"comment_registration"),(1532,"issue_registration"),(1533,"decision_registration"),(1534,"change_implementation_tracking"),(1535,"version_management"),(1536,"risk_management"),(1537,"budget_change_management"),(1538,"production_deviation_management"),(1539,"daily_reports"),(1540,"summary_reports"),(1541,"production_readiness_tracking"),(1542,"department_handoff_tracking"),(1543,"material_handoffs"),(1544,"production_blocker_management"),(1545,"issue_escalation"),(1546,"process_compliance_tracking")]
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
   issues.append(StageIssue(1546,key,"INVALID_UPSTREAM_HASH","Upstream value must be SHA-256"))
 result={"artifact_type":"GENESIS_STAGE_70_PACKAGE","schema_version":"1.0.0","source_items":list(range(1521,1547)),"upstream":dict(sorted(upstream.items())),"payload":dict(payload),"validation_issues":[i.__dict__ for i in issues],"status":"READY_FOR_REVIEW" if not issues else "NEEDS_INPUT"}
 result["sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest()
 return result
