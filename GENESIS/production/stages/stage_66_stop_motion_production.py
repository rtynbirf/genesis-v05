"""GENESIS Stage 66: stop_motion_production; source items 1441-1462."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(1441,"physical_character_designs"),(1442,"puppets_and_maquettes"),(1443,"armatures"),(1444,"physical_sets"),(1445,"props"),(1446,"shooting_stage"),(1447,"camera_setup"),(1448,"lighting_setup"),(1449,"capture_system_calibration"),(1450,"frame_capture_setup"),(1451,"object_stability_review"),(1452,"test_animation"),(1453,"keyframe_capture"),(1454,"inbetween_frame_capture"),(1455,"motion_continuity_review"),(1456,"set_change_prevention"),(1457,"exposure_control"),(1458,"flicker_control"),(1459,"sequence_assembly"),(1460,"retouching"),(1461,"compositing"),(1462,"final_stop_motion_acceptance")]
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
   issues.append(StageIssue(1462,key,"INVALID_UPSTREAM_HASH","Upstream value must be SHA-256"))
 result={"artifact_type":"GENESIS_STAGE_66_PACKAGE","schema_version":"1.0.0","source_items":list(range(1441,1463)),"upstream":dict(sorted(upstream.items())),"payload":dict(payload),"validation_issues":[i.__dict__ for i in issues],"status":"READY_FOR_REVIEW" if not issues else "NEEDS_INPUT"}
 result["sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest()
 return result
