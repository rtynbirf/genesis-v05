"""GENESIS Stage 71: intellectual_property_legal_readiness; source items 1547-1560."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(1547,"script_rights_review"),(1548,"character_rights_review"),(1549,"image_rights_review"),(1550,"music_rights_review"),(1551,"sound_effect_rights_review"),(1552,"font_rights_review"),(1553,"software_license_review"),(1554,"model_asset_license_review"),(1555,"voice_usage_consent_review"),(1556,"contractual_restrictions_review"),(1557,"author_credits"),(1558,"rights_holder_information"),(1559,"legal_rights_registry"),(1560,"distribution_legal_readiness_approval")]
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
   issues.append(StageIssue(1560,key,"INVALID_UPSTREAM_HASH","Upstream value must be SHA-256"))
 result={"artifact_type":"GENESIS_STAGE_71_PACKAGE","schema_version":"1.0.0","source_items":list(range(1547,1561)),"upstream":dict(sorted(upstream.items())),"payload":dict(payload),"validation_issues":[i.__dict__ for i in issues],"status":"READY_FOR_REVIEW" if not issues else "NEEDS_INPUT"}
 result["sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest()
 return result
