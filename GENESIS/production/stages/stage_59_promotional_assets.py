"""GENESIS Stage 59: promotional_assets; source items 1291-1308."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(1291,"official_poster","artifact"),(1292,"cover_art","artifact"),(1293,"youtube_thumbnail","artifact"),(1294,"teaser","artifact"),(1295,"trailer","artifact"),(1296,"short_promotional_clips","artifact"),(1297,"vertical_promos","artifact"),(1298,"horizontal_promos","artifact"),(1299,"character_promotional_assets","artifact"),(1300,"publication_stills","artifact"),(1301,"work_description","artifact"),(1302,"short_announcement","artifact"),(1303,"metadata","artifact"),(1304,"keywords","artifact"),(1305,"categories","artifact"),(1306,"age_rating","artifact"),(1307,"promo_package","artifact"),(1308,"promo_package_approval","review")]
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
   issues.append(StageIssue(1308,key,"INVALID_UPSTREAM_HASH","Upstream value must be SHA-256"))
 result={"artifact_type":"GENESIS_STAGE_59_PACKAGE","schema_version":"1.0.0","source_items":list(range(1291,1309)),"upstream":dict(sorted(upstream.items())),"payload":dict(payload),"validation_issues":[i.__dict__ for i in issues],"status":"READY_FOR_REVIEW" if not issues else "NEEDS_INPUT"}
 result["sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest()
 return result
