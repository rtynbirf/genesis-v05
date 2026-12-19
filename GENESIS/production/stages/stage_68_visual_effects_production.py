"""GENESIS Stage 68: visual_effects_production; source items 1481-1499."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(1481,"vfx_concepts"),(1482,"technical_briefs"),(1483,"effect_prototypes"),(1484,"procedural_systems"),(1485,"particle_systems"),(1486,"fluid_systems"),(1487,"destruction_systems"),(1488,"volumetric_smoke_systems"),(1489,"fire_systems"),(1490,"atmospheric_effects"),(1491,"stylized_effects"),(1492,"magic_effects"),(1493,"transition_effects"),(1494,"transformation_effects"),(1495,"interaction_effects"),(1496,"artistic_integration_review"),(1497,"performance_review"),(1498,"compositing_integrity_review"),(1499,"vfx_package_approval")]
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
   issues.append(StageIssue(1499,key,"INVALID_UPSTREAM_HASH","Upstream value must be SHA-256"))
 result={"artifact_type":"GENESIS_STAGE_68_PACKAGE","schema_version":"1.0.0","source_items":list(range(1481,1500)),"upstream":dict(sorted(upstream.items())),"payload":dict(payload),"validation_issues":[i.__dict__ for i in issues],"status":"READY_FOR_REVIEW" if not issues else "NEEDS_INPUT"}
 result["sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest()
 return result
