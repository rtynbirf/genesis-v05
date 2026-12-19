"""GENESIS Stage 43: sound_effects; source items 961-984."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(961,"sound_event_list","artifact"),(962,"sound_concept","artifact"),(963,"original_sound_effects","artifact"),(964,"foley_recordings","artifact"),(965,"footsteps","artifact"),(966,"object_contacts","artifact"),(967,"clothing_movement","artifact"),(968,"environment_interactions","artifact"),(969,"nature_sounds","artifact"),(970,"animal_sounds","artifact"),(971,"mechanical_sounds","artifact"),(972,"fantasy_sounds","artifact"),(973,"sound_accents","artifact"),(974,"background_atmosphere","artifact"),(975,"spatial_audio","artifact"),(976,"sound_transitions","artifact"),(977,"movement_effects","artifact"),(978,"comedy_sounds","artifact"),(979,"emotional_sounds","artifact"),(980,"sound_libraries","artifact"),(981,"picture_sync","artifact"),(982,"spatial_match_review","review"),(983,"loudness_review","review"),(984,"sound_effects_approval","approval")]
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
   issues.append(StageIssue(984,key,"INVALID_UPSTREAM_HASH","Upstream value must be SHA-256"))
 approval=next((payload.get(f) for _,f,k in FIELDS if k=="approval"),None)
 approved=isinstance(approval,Mapping) and approval.get("approved") is True
 result={"artifact_type":"GENESIS_STAGE_43_PACKAGE","schema_version":"1.0.0","source_items":list(range(961,985)),"upstream":dict(sorted(upstream.items())),"payload":dict(payload),"validation_issues":[i.__dict__ for i in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_NEXT_STAGE" if approved else "HUMAN_APPROVAL_REQUIRED")}
 canonical=json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str)
 result["sha256"]=hashlib.sha256(canonical.encode()).hexdigest()
 return result
