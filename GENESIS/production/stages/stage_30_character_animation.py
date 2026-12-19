"""Stage 30: Основная анимация персонажей (669-705)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(669,"inbetween_poses","artifact"),(670,"connecting_motion","artifact"),(671,"interpolation","artifact"),(672,"motion_curves","artifact"),(673,"timing","artifact"),(674,"spacing","artifact"),(675,"squash_stretch","artifact"),(676,"anticipation","artifact"),(677,"follow_through","artifact"),(678,"overlapping_action","artifact"),(679,"arcs","artifact"),(680,"slow_in_out","artifact"),(681,"secondary_action","artifact"),(682,"exaggeration","artifact"),(683,"staging","artifact"),(684,"appeal","artifact"),(685,"torso_animation","artifact"),(686,"arm_animation","artifact"),(687,"leg_animation","artifact"),(688,"head_animation","artifact"),(689,"eye_animation","artifact"),(690,"facial_animation","artifact"),(691,"finger_animation","artifact"),(692,"hair_secondary_animation","artifact"),(693,"walk_cycle","artifact"),(694,"run_cycle","artifact"),(695,"jump_animation","artifact"),(696,"fall_animation","artifact"),(697,"turn_animation","artifact"),(698,"gesture_animation","artifact"),(699,"reaction_animation","artifact"),(700,"emotional_transitions","artifact"),(701,"physical_plausibility_review","review"),(702,"character_motion_review","review"),(703,"smoothness_review","review"),(704,"mechanical_motion_review","review"),(705,"animation_polish_pass","artifact")]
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
    if k=="review" and (not isinstance(p.get(f),Mapping) or p[f].get("result")!="pass"): out.append(StageIssue(705,af,"REVIEW_GATE_FAILED",f"{f} must pass"))
 return out
def build_package(p:Mapping[str,Any],**upstream):
 issues=validate(p)
 for k,v in upstream.items():
  if not _s(v) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v.lower()): issues.append(StageIssue(705,k,"INVALID_UPSTREAM_HASH","Valid upstream SHA-256 required"))
 approval=next((p.get(f) for _,f,k in FIELDS if k=="approval"),None)
 approved=isinstance(approval,Mapping) and approval.get("approved") is True
 r={"artifact_type":"GENESIS_STAGE_30_PACKAGE","schema_version":"1.0.0","source_items":list(range(669,706)),"upstream":dict(sorted(upstream.items())),"payload":dict(p),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_NEXT_STAGE" if approved else "HUMAN_APPROVAL_REQUIRED")}
 canonical=json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str); r["sha256"]=hashlib.sha256(canonical.encode()).hexdigest(); return r
