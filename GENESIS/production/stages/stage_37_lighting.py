"""Stage 37: lighting (833-858)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(833,"lighting_concept","artifact"),(834,"light_sources","artifact"),(835,"light_direction","artifact"),(836,"light_intensity","artifact"),(837,"color_temperature","artifact"),(838,"key_light","artifact"),(839,"fill_light","artifact"),(840,"rim_light","artifact"),(841,"ambient_light","artifact"),(842,"shadows","artifact"),(843,"reflections","artifact"),(844,"global_illumination","artifact"),(845,"volumetric_light","artifact"),(846,"atmosphere","artifact"),(847,"character_lighting","artifact"),(848,"environment_lighting","artifact"),(849,"plane_separation_lighting","artifact"),(850,"subject_emphasis","artifact"),(851,"emotional_lighting","artifact"),(852,"color_unity_review","review"),(853,"character_readability_review","review"),(854,"overexposure_review","review"),(855,"shadow_artifact_review","review"),(856,"lighting_preview","artifact"),(857,"director_review","review"),(858,"lighting_approval","approval")]
@dataclass(frozen=True)
class StageIssue:
 source_number:int; field:str; code:str; message:str
def _s(v): return isinstance(v,str) and bool(v.strip())
def _a(v): return isinstance(v,Mapping) and all(_s(v.get(k)) for k in ("artifact_id","uri","description","version"))
def validate(p:Mapping[str,Any]):
 out=[]
 for n,f,k in FIELDS:
  v=p.get(f); ok=isinstance(v,Mapping) and bool(v) and all(_s(x) and _a(y) for x,y in v.items()) if k=="artifact" else isinstance(v,Mapping) and v.get("result")=="pass" and _s(v.get("reviewer")) and _s(v.get("notes")) if k=="review" else isinstance(v,Mapping) and v.get("approved") in (True,False) and _s(v.get("approver")) and _s(v.get("decision_id"))
  if f not in p: out.append(StageIssue(n,f,"MISSING",f"Missing source item {n}"))
  elif not ok: out.append(StageIssue(n,f,"INVALID",f"Invalid source item {n}"))
 if any(k=="approval" for _,_,k in FIELDS):
  af=next(f for _,f,k in FIELDS if k=="approval")
  if isinstance(p.get(af),Mapping) and p[af].get("approved") is True:
   for n,f,k in FIELDS:
    if k=="review" and (not isinstance(p.get(f),Mapping) or p[f].get("result")!="pass"): out.append(StageIssue(858,af,"REVIEW_GATE_FAILED",f"{f} must pass"))
 return out
def build_package(p:Mapping[str,Any],**upstream):
 issues=validate(p)
 for k,v in upstream.items():
  if not _s(v) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v.lower()): issues.append(StageIssue(858,k,"INVALID_UPSTREAM_HASH","Valid SHA-256 required"))
 a=next((p.get(f) for _,f,k in FIELDS if k=="approval"),None); approved=isinstance(a,Mapping) and a.get("approved") is True
 r={"artifact_type":"GENESIS_STAGE_37_PACKAGE","schema_version":"1.0.0","source_items":list(range(833,859)),"upstream":dict(sorted(upstream.items())),"payload":dict(p),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_NEXT_STAGE" if approved else "HUMAN_APPROVAL_REQUIRED")}
 r["sha256"]=hashlib.sha256(json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest(); return r
