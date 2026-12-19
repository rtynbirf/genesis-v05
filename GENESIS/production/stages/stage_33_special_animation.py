"""Stage 33: special animation systems (745-762)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(745,"crowd_animation","artifact"),(746,"animal_animation","artifact"),(747,"small_creature_animation","artifact"),(748,"vehicle_animation","artifact"),(749,"mechanism_animation","artifact"),(750,"vegetation_animation","artifact"),(751,"natural_object_animation","artifact"),(752,"water_animation","artifact"),(753,"fire_animation","artifact"),(754,"smoke_animation","artifact"),(755,"dust_animation","artifact"),(756,"particle_animation","artifact"),(757,"destruction_animation","artifact"),(758,"deformation_animation","artifact"),(759,"magical_fantastical_animation","artifact"),(760,"abstract_visual_animation","artifact"),(761,"character_special_element_interaction_review","review"),(762,"special_animation_approval","approval")]
@dataclass(frozen=True)
class SpecialAnimationIssue:
 source_number:int; field:str; code:str; message:str
def _s(v): return isinstance(v,str) and bool(v.strip())
def _a(v): return isinstance(v,Mapping) and all(_s(v.get(k)) for k in ("artifact_id","uri","description","version"))
def validate(p:Mapping[str,Any]):
 out=[]
 for n,f,k in FIELDS:
  v=p.get(f); ok=isinstance(v,Mapping) and bool(v) and all(_s(x) and _a(y) for x,y in v.items()) if k=="artifact" else isinstance(v,Mapping) and v.get("result")=="pass" and _s(v.get("reviewer")) and _s(v.get("notes")) if k=="review" else isinstance(v,Mapping) and v.get("approved") in (True,False) and _s(v.get("approver")) and _s(v.get("decision_id"))
  if f not in p: out.append(SpecialAnimationIssue(n,f,"MISSING",f"Missing source item {n}"))
  elif not ok: out.append(SpecialAnimationIssue(n,f,"INVALID",f"Invalid source item {n}"))
 if isinstance(p.get("special_animation_approval"),Mapping) and p["special_animation_approval"].get("approved") is True and (not isinstance(p.get("character_special_element_interaction_review"),Mapping) or p["character_special_element_interaction_review"].get("result")!="pass"): out.append(SpecialAnimationIssue(762,"special_animation_approval","INTERACTION_GATE_FAILED","Character/special-element interaction review must pass"))
 return out
def build_package(p:Mapping[str,Any],**upstream):
 issues=validate(p)
 for k,v in upstream.items():
  if not _s(v) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v.lower()): issues.append(SpecialAnimationIssue(762,k,"INVALID_UPSTREAM_HASH","Valid upstream SHA-256 required"))
 a=p.get("special_animation_approval"); approved=isinstance(a,Mapping) and a.get("approved") is True
 r={"artifact_type":"GENESIS_SPECIAL_ANIMATION_PACKAGE","schema_version":"1.0.0","source_items":list(range(745,763)),"upstream":dict(sorted(upstream.items())),"payload":dict(p),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_EFFECTS_AND_LIGHTING" if approved else "HUMAN_APPROVAL_REQUIRED")}
 r["sha256"]=hashlib.sha256(json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest(); return r
