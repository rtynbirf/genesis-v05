"""Stage 32: Взаимодействие персонажей (727-744)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(727,"character_positions","artifact"),(728,"interaction_sequence","artifact"),(729,"inter_character_distance","artifact"),(730,"hand_body_contact","artifact"),(731,"object_handoffs","artifact"),(732,"prop_holding","artifact"),(733,"shared_actions","artifact"),(734,"collision_reactions","artifact"),(735,"physical_contact","artifact"),(736,"eye_contact","artifact"),(737,"character_reactions","artifact"),(738,"action_turn_taking","artifact"),(739,"motion_sync_review","review"),(740,"intersection_review","review"),(741,"contact_continuity_review","review"),(742,"emotional_authenticity_review","review"),(743,"group_silhouette_review","review"),(744,"interaction_approval","approval")]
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
    if k=="review" and (not isinstance(p.get(f),Mapping) or p[f].get("result")!="pass"): out.append(StageIssue(744,af,"REVIEW_GATE_FAILED",f"{f} must pass"))
 return out
def build_package(p:Mapping[str,Any],**upstream):
 issues=validate(p)
 for k,v in upstream.items():
  if not _s(v) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v.lower()): issues.append(StageIssue(744,k,"INVALID_UPSTREAM_HASH","Valid upstream SHA-256 required"))
 approval=next((p.get(f) for _,f,k in FIELDS if k=="approval"),None)
 approved=isinstance(approval,Mapping) and approval.get("approved") is True
 r={"artifact_type":"GENESIS_STAGE_32_PACKAGE","schema_version":"1.0.0","source_items":list(range(727,745)),"upstream":dict(sorted(upstream.items())),"payload":dict(p),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_NEXT_STAGE" if approved else "HUMAN_APPROVAL_REQUIRED")}
 canonical=json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str); r["sha256"]=hashlib.sha256(canonical.encode()).hexdigest(); return r
