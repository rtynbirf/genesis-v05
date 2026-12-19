"""Stage 28: animation direction and acting reference (629-645)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(629,"character_intentions","artifact_map"),(630,"emotional_state","artifact_map"),(631,"action_objective","artifact_map"),(632,"movement_sequence","artifact_map"),(633,"acting_reference","artifact_map"),(634,"key_poses","artifact_map"),(635,"movement_quality","artifact_map"),(636,"center_of_gravity","artifact_map"),(637,"gaze_direction","artifact_map"),(638,"gestures","artifact_map"),(639,"facial_expression","artifact_map"),(640,"reaction_timing","artifact_map"),(641,"anticipation_and_delays","artifact_map"),(642,"character_interaction","artifact_map"),(643,"prop_contact","artifact_map"),(644,"animation_brief","artifact_map"),(645,"acting_approval","approval")]
@dataclass(frozen=True)
class ActingIssue:
 source_number:int; field:str; code:str; message:str
def _s(v): return isinstance(v,str) and bool(v.strip())
def _a(v): return isinstance(v,Mapping) and all(_s(v.get(k)) for k in ("artifact_id","uri","description","version"))
def validate_acting(p:Mapping[str,Any]):
 out=[]
 for n,f,k in FIELDS:
  v=p.get(f)
  ok=(isinstance(v,Mapping) and bool(v) and all(_s(x) and _a(y) for x,y in v.items())) if k=="artifact_map" else isinstance(v,Mapping) and v.get("approved") in (True,False) and _s(v.get("approver")) and _s(v.get("decision_id"))
  if f not in p: out.append(ActingIssue(n,f,"MISSING",f"Missing source item {n}"))
  elif not ok: out.append(ActingIssue(n,f,"INVALID",f"Invalid source item {n}"))
 if isinstance(p.get("acting_approval"),Mapping) and p["acting_approval"].get("approved") is True:
  for n,f,k in FIELDS:
   if k=="artifact_map" and (not isinstance(p.get(f),Mapping) or not p[f]): out.append(ActingIssue(645,"acting_approval","ACTING_INPUT_GATE_FAILED",f"{f} required"))
 return out
def _canon(v): return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str)
def build_acting_package(p:Mapping[str,Any],*,layout_sha256:str,character_identity_sha256:str,dialogue_sha256:str,composition_sha256:str):
 issues=validate_acting(p); upstream={"layout_sha256":layout_sha256,"character_identity_sha256":character_identity_sha256,"dialogue_sha256":dialogue_sha256,"composition_sha256":composition_sha256}
 for k,v in upstream.items():
  if not _s(v) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v.lower()): issues.append(ActingIssue(645,k,"INVALID_UPSTREAM_HASH","Valid upstream SHA-256 required"))
 approved=isinstance(p.get("acting_approval"),Mapping) and p["acting_approval"].get("approved") is True
 r={"artifact_type":"GENESIS_ACTING_DIRECTION_PACKAGE","schema_version":"1.0.0","source_items":list(range(629,646)),"upstream":upstream,"payload":dict(p),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_BLOCKING" if approved else "HUMAN_APPROVAL_REQUIRED")}
 r["sha256"]=hashlib.sha256(_canon(r).encode()).hexdigest(); return r
