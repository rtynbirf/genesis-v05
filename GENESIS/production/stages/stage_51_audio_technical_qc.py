"""GENESIS Stage 51: audio_technical_qc; source items 1137-1156."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(1137,"audio_track_presence_review","artifact"),(1138,"av_sync_review","artifact"),(1139,"audio_stream_integrity_review","artifact"),(1140,"sample_rate_review","artifact"),(1141,"bit_depth_review","artifact"),(1142,"channel_count_review","artifact"),(1143,"clipping_review","artifact"),(1144,"true_peak_review","artifact"),(1145,"integrated_loudness_review","artifact"),(1146,"dynamic_range_review","artifact"),(1147,"background_noise_review","artifact"),(1148,"clicks_review","artifact"),(1149,"crackle_review","artifact"),(1150,"dropouts_review","artifact"),(1151,"missing_dialogue_review","artifact"),(1152,"speech_intelligibility_review","artifact"),(1153,"music_dialogue_balance_review","artifact"),(1154,"sound_transitions_review","artifact"),(1155,"audio_head_tail_review","artifact"),(1156,"audio_qc_report","artifact")]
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
  valid=isinstance(value,Mapping) and bool(value) and all(_text(k) and _artifact(v) for k,v in value.items())
  if field not in payload: issues.append(StageIssue(number,field,"MISSING",f"Missing source item {number}"))
  elif not valid: issues.append(StageIssue(number,field,"INVALID",f"Invalid source item {number}"))
 return issues
def build_package(payload:Mapping[str,Any],**upstream):
 issues=validate(payload)
 for key,value in upstream.items():
  if not _text(value) or len(value)!=64 or any(c not in "0123456789abcdef" for c in value.lower()):
   issues.append(StageIssue(1156,key,"INVALID_UPSTREAM_HASH","Upstream value must be SHA-256"))
 result={"artifact_type":"GENESIS_STAGE_51_PACKAGE","schema_version":"1.0.0","source_items":list(range(1137,1157)),"upstream":dict(sorted(upstream.items())),"payload":dict(payload),"validation_issues":[i.__dict__ for i in issues],"status":"READY_FOR_QC_REVIEW" if not issues else "NEEDS_INPUT"}
 result["sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest()
 return result
