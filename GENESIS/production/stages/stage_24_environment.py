"""Stage 24: environment and set construction (556-574)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(556,"location_geometry","artifact_map"),(557,"architectural_elements","artifact_map"),(558,"natural_assets","artifact_map"),(559,"vegetation","artifact_map"),(560,"background_elements","artifact_map"),(561,"environment_details","artifact_map"),(562,"interactive_objects","artifact_map"),(563,"set_dressing","artifact_map"),(564,"layered_scenes","artifact_map"),(565,"reusable_element_systems","artifact_map"),(566,"procedural_elements","artifact_map"),(567,"distribution_systems","artifact_map"),(568,"scale_review","review"),(569,"composition_review","review"),(570,"camera_navigation_review","review"),(571,"character_compatibility_review","review"),(572,"lighting_review","review"),(573,"environment_optimization","review"),(574,"approval","approval")]
@dataclass(frozen=True)
class EnvironmentIssue:
 source_number:int; field:str; code:str; message:str
def _s(v): return isinstance(v,str) and bool(v.strip())
def _a(v): return isinstance(v,Mapping) and all(_s(v.get(k)) for k in ("artifact_id","uri","description","version"))
def validate_environment(p:Mapping[str,Any]):
 out=[]
 for n,f,k in FIELDS:
  v=p.get(f)
  if k=="artifact_map": ok=isinstance(v,Mapping) and bool(v) and all(_s(x) and _a(y) for x,y in v.items())
  elif k=="review": ok=isinstance(v,Mapping) and v.get("result")=="pass" and _s(v.get("reviewer")) and _s(v.get("notes"))
  else: ok=isinstance(v,Mapping) and v.get("approved") in (True,False) and _s(v.get("approver")) and _s(v.get("decision_id"))
  if f not in p: out.append(EnvironmentIssue(n,f,"MISSING",f"Missing source item {n}"))
  elif not ok: out.append(EnvironmentIssue(n,f,"INVALID",f"Invalid source item {n}"))
 if isinstance(p.get("approval"),Mapping) and p["approval"].get("approved") is True:
  for n,f,k in FIELDS:
   if k=="review" and (not isinstance(p.get(f),Mapping) or p[f].get("result")!="pass"): out.append(EnvironmentIssue(574,"approval","REVIEW_GATE_FAILED",f"{f} must pass"))
 return out
def _canon(v): return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str)
def build_environment_package(p:Mapping[str,Any],*,asset_registry_sha256:str,previs_sha256:str,visual_bible_sha256:str):
 issues=validate_environment(p); upstream={"asset_registry_sha256":asset_registry_sha256,"previs_sha256":previs_sha256,"visual_bible_sha256":visual_bible_sha256}
 for k,v in upstream.items():
  if not _s(v) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v.lower()): issues.append(EnvironmentIssue(574,k,"INVALID_UPSTREAM_HASH","Valid upstream SHA-256 required"))
 approved=isinstance(p.get("approval"),Mapping) and p["approval"].get("approved") is True
 r={"artifact_type":"GENESIS_ENVIRONMENT_SET_PACKAGE","schema_version":"1.0.0","source_items":list(range(556,575)),"upstream":upstream,"payload":dict(p),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_LAYOUT_AND_ANIMATION" if approved else "HUMAN_APPROVAL_REQUIRED")}
 r["sha256"]=hashlib.sha256(_canon(r).encode()).hexdigest(); return r
