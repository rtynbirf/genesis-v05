"""GENESIS Stage 47: captions_titles_graphics; source items 1049-1067."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(1049,"opening_credits","artifact"),(1050,"end_credits","artifact"),(1051,"production_credits","artifact"),(1052,"logos","artifact"),(1053,"opening_sequence","artifact"),(1054,"end_card","artifact"),(1055,"on_screen_text","artifact"),(1056,"information_inserts","artifact"),(1057,"graphic_elements","artifact"),(1058,"subtitles","artifact"),(1059,"subtitle_timecodes","artifact"),(1060,"subtitle_sync_review","review"),(1061,"spelling_review","review"),(1062,"punctuation_review","review"),(1063,"readability_review","review"),(1064,"safe_area_review","review"),(1065,"localized_versions","artifact"),(1066,"caption_package","artifact"),(1067,"screen_graphics_approval","approval")]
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
 if any(kind=="approval" for _,_,kind in FIELDS):
  approval=next(field for _,field,kind in FIELDS if kind=="approval")
  if isinstance(payload.get(approval),Mapping) and payload[approval].get("approved") is True:
   for number,field,kind in FIELDS:
    if kind=="review" and (not isinstance(payload.get(field),Mapping) or payload[field].get("result")!="pass"):
     issues.append(StageIssue(number,approval,"REVIEW_GATE_FAILED",f"{field} must pass before approval"))
 return issues
def build_package(payload:Mapping[str,Any],**upstream):
 issues=validate(payload)
 for key,value in upstream.items():
  if not _text(value) or len(value)!=64 or any(c not in "0123456789abcdef" for c in value.lower()):
   issues.append(StageIssue(1067,key,"INVALID_UPSTREAM_HASH","Upstream value must be SHA-256"))
 approval=next((payload.get(field) for _,field,kind in FIELDS if kind=="approval"),None)
 approved=isinstance(approval,Mapping) and approval.get("approved") is True
 result={"artifact_type":"GENESIS_STAGE_47_PACKAGE","schema_version":"1.0.0","source_items":list(range(1049,1068)),"upstream":dict(sorted(upstream.items())),"payload":dict(payload),"validation_issues":[i.__dict__ for i in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_NEXT_STAGE" if approved else "HUMAN_APPROVAL_REQUIRED")}
 result["sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest()
 return result
