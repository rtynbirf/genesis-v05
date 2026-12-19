"""GENESIS Stage 46: audio_master; source items 1021-1048."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(1021,"audio_tracks","artifact"),(1022,"channel_layout","artifact"),(1023,"groups_buses","artifact"),(1024,"dialogue_mix","artifact"),(1025,"sound_effects_mix","artifact"),(1026,"foley_mix","artifact"),(1027,"atmosphere_mix","artifact"),(1028,"music_mix","artifact"),(1029,"loudness","artifact"),(1030,"dynamics","artifact"),(1031,"frequency_balance","artifact"),(1032,"panning","artifact"),(1033,"spatial_effects","artifact"),(1034,"phase_review","review"),(1035,"peak_review","review"),(1036,"integrated_loudness_review","review"),(1037,"true_peak_review","review"),(1038,"clipping_review","review"),(1039,"stereo_mix","artifact"),(1040,"multichannel_mix","artifact"),(1041,"me_mix","artifact"),(1042,"audio_stems","artifact"),(1043,"multi_system_listening","artifact"),(1044,"headphone_review","review"),(1045,"tv_speaker_review","review"),(1046,"mobile_device_review","review"),(1047,"audio_master","artifact"),(1048,"final_mix_approval","approval")]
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
   issues.append(StageIssue(1048,key,"INVALID_UPSTREAM_HASH","Upstream value must be SHA-256"))
 approval=next((payload.get(f) for _,f,k in FIELDS if k=="approval"),None)
 approved=isinstance(approval,Mapping) and approval.get("approved") is True
 result={"artifact_type":"GENESIS_STAGE_46_PACKAGE","schema_version":"1.0.0","source_items":list(range(1021,1049)),"upstream":dict(sorted(upstream.items())),"payload":dict(payload),"validation_issues":[i.__dict__ for i in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_NEXT_STAGE" if approved else "HUMAN_APPROVAL_REQUIRED")}
 canonical=json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str)
 result["sha256"]=hashlib.sha256(canonical.encode()).hexdigest()
 return result
