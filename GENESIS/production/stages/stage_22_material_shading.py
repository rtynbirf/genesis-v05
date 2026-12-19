"""Stage 22: materials, textures and shading (498-521)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(498,"material_system","artifact"),(499,"material_properties","map"),(500,"base_colors","artifact_map"),(501,"textures","artifact_map"),(502,"normal_maps","artifact_map"),(503,"roughness_maps","artifact_map"),(504,"metalness_maps","artifact_map"),(505,"transparency_maps","artifact_map"),(506,"displacement_maps","artifact_map"),(507,"reflection_maps","artifact_map"),(508,"procedural_textures","artifact_map"),(509,"shaders","artifact_map"),(510,"skin_materials","artifact_map"),(511,"fabric_materials","artifact_map"),(512,"fur_materials","artifact_map"),(513,"metal_materials","artifact_map"),(514,"wood_materials","artifact_map"),(515,"glass_materials","artifact_map"),(516,"water_materials","artifact_map"),(517,"environment_materials","artifact_map"),(518,"lighting_look_review","review"),(519,"style_compliance_review","review"),(520,"lookdev_scenes","artifact_map"),(521,"approval","approval")]
@dataclass(frozen=True)
class ShadingIssue:
    source_number:int; field:str; code:str; message:str
def _s(v): return isinstance(v,str) and bool(v.strip())
def _a(v): return isinstance(v,Mapping) and all(_s(v.get(k)) for k in ("artifact_id","uri","description","version"))
def validate_shading(p:Mapping[str,Any]):
 out=[]
 for n,f,k in FIELDS:
  v=p.get(f)
  if k=="artifact": ok=_a(v)
  elif k=="artifact_map": ok=isinstance(v,Mapping) and bool(v) and all(_s(x) and _a(y) for x,y in v.items())
  elif k=="map": ok=isinstance(v,Mapping) and bool(v) and all(_s(x) and isinstance(y,(str,Mapping)) for x,y in v.items())
  elif k=="review": ok=isinstance(v,Mapping) and v.get("result")=="pass" and _s(v.get("reviewer")) and _s(v.get("notes"))
  else: ok=isinstance(v,Mapping) and v.get("approved") in (True,False) and _s(v.get("approver")) and _s(v.get("decision_id"))
  if f not in p: out.append(ShadingIssue(n,f,"MISSING",f"Missing source item {n}"))
  elif not ok: out.append(ShadingIssue(n,f,"INVALID",f"Invalid source item {n}"))
 for f in ("lighting_look_review","style_compliance_review"):
  if isinstance(p.get(f),Mapping) and p[f].get("result")!="pass":
   n=next(n for n,name,_ in FIELDS if name==f); out.append(ShadingIssue(n,f,"REVIEW_FAILED","Look development review must pass"))
 if isinstance(p.get("approval"),Mapping) and p["approval"].get("approved") is True:
  for f in ("lighting_look_review","style_compliance_review"):
   if not isinstance(p.get(f),Mapping) or p[f].get("result")!="pass": out.append(ShadingIssue(521,"approval","APPROVAL_GATE_FAILED",f"{f} must pass"))
 return out
def _canon(v): return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str)
def build_shading_package(p:Mapping[str,Any],*,geometry_sha256:str,visual_bible_sha256:str,asset_registry_sha256:str):
 issues=validate_shading(p); upstream={"geometry_sha256":geometry_sha256,"visual_bible_sha256":visual_bible_sha256,"asset_registry_sha256":asset_registry_sha256}
 for k,v in upstream.items():
  if not _s(v) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v.lower()): issues.append(ShadingIssue(521,k,"INVALID_UPSTREAM_HASH","Valid upstream SHA-256 required"))
 approved=isinstance(p.get("approval"),Mapping) and p["approval"].get("approved") is True
 r={"artifact_type":"GENESIS_MATERIAL_SHADING_PACKAGE","schema_version":"1.0.0","source_items":list(range(498,522)),"upstream":upstream,"payload":dict(p),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_RIGGING_AND_LIGHTING" if approved else "HUMAN_APPROVAL_REQUIRED")}
 r["sha256"]=hashlib.sha256(_canon(r).encode()).hexdigest(); return r
