"""GENESIS Stage 45: dialogue_master; source items 1006-1020."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(1006,"final_voice_tracks","artifact"),(1007,"sync_review","review"),(1008,"intelligibility_review","review"),(1009,"noise_reduction","artifact"),(1010,"click_removal","artifact"),(1011,"technical_defect_cleanup","artifact"),(1012,"speech_level","artifact"),(1013,"dynamics","artifact"),(1014,"equalization","artifact"),(1015,"compression","artifact"),(1016,"spatial_audio","artifact"),(1017,"dialogue_music_balance","artifact"),(1018,"dialogue_effects_balance","artifact"),(1019,"emotional_naturalness_review","review"),(1020,"dialogue_master_approval","approval")]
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
  valid=(isinstance(value,Mapping) and bool(value) and all(_text(k) and _artifact(v) for k,v in value.items())) if kind=="artifact" else (isinstance(value,Mapping) and value.get("result")=="pass" and _text(value.get("reviewer")) and _text(value.get("notes"))) if kind=="review" else (isinstance(value,Mapping) and isinstance(value.get("approved"),bool) and _text(value.get("approver")) and _text(value.get("decision_id")))
  if field not in payload: issues.append(StageIssue(number,field,"MISSING",f"Missing source item {number}"))
  elif not valid: issues.append(StageIssue(number,field,"INVALID",f"Invalid source item {number}"))
 if any(k=="approval" for _,_,k in FIELDS):
  approval=next(f for _,f,k in FIELDS if k=="approval")
  if isinstance(payload.get(approval),Mapping) and payload[approval].get("approved") is True:
   for number,field,kind in FIELDS:
    if kind=="review" and (not isinstance(payload.get(field),Mapping) or payload[field].get("result")!="pass"):
     issues.append(StageIssue(number,approval,"REVIEW_GATE_FAILED",f"{field} must pass before approval"))
 return issues
def build_package(payload:Mapping[str,Any],**upstream):
 issues=validate(payload)
 for key,value in upstream.items():
  if not _text(value) or len(value)!=64 or any(c not in "0123456789abcdef" for c in value.lower()):
   issues.append(StageIssue(1020,key,"INVALID_UPSTREAM_HASH","Upstream value must be SHA-256"))
 approval=next((payload.get(f) for _,f,k in FIELDS if k=="approval"),None)
 approved=isinstance(approval,Mapping) and approval.get("approved") is True
 result={"artifact_type":"GENESIS_STAGE_45_PACKAGE","schema_version":"1.0.0","source_items":list(range(1006,1021)),"upstream":dict(sorted(upstream.items())),"payload":dict(payload),"validation_issues":[i.__dict__ for i in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_NEXT_STAGE" if approved else "HUMAN_APPROVAL_REQUIRED")}
 canonical=json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str)
 result["sha256"]=hashlib.sha256(canonical.encode()).hexdigest()
 return result
