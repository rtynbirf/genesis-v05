"""Stage 31: Лицевая анимация и Lip Sync (706-726)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(706,"audio_analysis","artifact"),(707,"phoneme_timing","artifact"),(708,"syllable_timing","artifact"),(709,"stress_markers","artifact"),(710,"mouth_shapes","artifact"),(711,"lip_sync","artifact"),(712,"jaw_animation","artifact"),(713,"tongue_animation","artifact"),(714,"lip_animation","artifact"),(715,"cheek_animation","artifact"),(716,"brow_animation","artifact"),(717,"eyelid_animation","artifact"),(718,"eye_animation","artifact"),(719,"blink_animation","artifact"),(720,"gaze_animation","artifact"),(721,"facial_emotion_animation","artifact"),(722,"speech_expression_sync","artifact"),(723,"body_expression_sync","artifact"),(724,"frame_level_sync_review","review"),(725,"speech_naturalness_review","review"),(726,"facial_animation_approval","approval")]
@dataclass(frozen=True)
class StageIssue:
 source_number:int; field:str; code:str; message:str
def _s(v): return isinstance(v,str) and bool(v.strip())
def _a(v): return isinstance(v,Mapping) and all(_s(v.get(k)) for k in ("artifact_id","uri","description","version"))
def validate(p:Mapping[str,Any]):
 out=[]
 for n,f,k in FIELDS:
  v=p.get(f)
  if k=="artifact": ok=isinstance(v,Mapping) and bool(v) and all(_s(x) and _a(y) for x,y in v.items())
  elif k=="review": ok=isinstance(v,Mapping) and v.get("result")=="pass" and _s(v.get("reviewer")) and _s(v.get("notes"))
  else: ok=isinstance(v,Mapping) and v.get("approved") in (True,False) and _s(v.get("approver")) and _s(v.get("decision_id"))
  if f not in p: out.append(StageIssue(n,f,"MISSING",f"Missing source item {n}"))
  elif not ok: out.append(StageIssue(n,f,"INVALID",f"Invalid source item {n}"))
 if any(k=="approval" for _,_,k in FIELDS):
  af=next(f for _,f,k in FIELDS if k=="approval")
  if isinstance(p.get(af),Mapping) and p[af].get("approved") is True:
   for n,f,k in FIELDS:
    if k=="review" and (not isinstance(p.get(f),Mapping) or p[f].get("result")!="pass"): out.append(StageIssue(726,af,"REVIEW_GATE_FAILED",f"{f} must pass"))
 return out
def build_package(p:Mapping[str,Any],**upstream):
 issues=validate(p)
 for k,v in upstream.items():
  if not _s(v) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v.lower()): issues.append(StageIssue(726,k,"INVALID_UPSTREAM_HASH","Valid upstream SHA-256 required"))
 approval=next((p.get(f) for _,f,k in FIELDS if k=="approval"),None)
 approved=isinstance(approval,Mapping) and approval.get("approved") is True
 r={"artifact_type":"GENESIS_STAGE_31_PACKAGE","schema_version":"1.0.0","source_items":list(range(706,727)),"upstream":dict(sorted(upstream.items())),"payload":dict(p),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_NEXT_STAGE" if approved else "HUMAN_APPROVAL_REQUIRED")}
 canonical=json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str); r["sha256"]=hashlib.sha256(canonical.encode()).hexdigest(); return r
