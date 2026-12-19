"""GENESIS Stage 64: production_improvement; source items 1388-1411."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(1388,"actual_production_time_analysis"),(1389,"production_cost_analysis"),(1390,"iteration_count_analysis"),(1391,"correction_cause_analysis"),(1392,"recurring_error_analysis"),(1393,"tool_effectiveness_analysis"),(1394,"automation_effectiveness_analysis"),(1395,"asset_quality_analysis"),(1396,"animation_quality_analysis"),(1397,"editing_quality_analysis"),(1398,"audio_quality_analysis"),(1399,"qc_effectiveness_analysis"),(1400,"delay_analysis"),(1401,"bottleneck_analysis"),(1402,"resource_waste_analysis"),(1403,"optimization_opportunities"),(1404,"production_rules_update"),(1405,"libraries_update"),(1406,"templates_update"),(1407,"instructions_update"),(1408,"automated_checks_update"),(1409,"production_agents_update"),(1410,"postmortem_report"),(1411,"improvement_actions_register")]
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
   issues.append(StageIssue(1411,key,"INVALID_UPSTREAM_HASH","Upstream value must be SHA-256"))
 result={"artifact_type":"GENESIS_STAGE_64_PACKAGE","schema_version":"1.0.0","source_items":list(range(1388,1412)),"upstream":dict(sorted(upstream.items())),"payload":dict(payload),"validation_issues":[i.__dict__ for i in issues],"status":"READY_FOR_REVIEW" if not issues else "NEEDS_INPUT"}
 result["sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest()
 return result
