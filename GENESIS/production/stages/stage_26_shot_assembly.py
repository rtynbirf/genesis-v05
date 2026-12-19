"""Stage 26: deterministic production shot assembly (589-607)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
ARTIFACTS=[(590,"shot_file_structure"),(591,"imported_assets"),(592,"character_connections"),(593,"prop_connections"),(594,"environment_connections"),(595,"camera_connections"),(596,"audio_connections"),(606,"shot_assembly")]
REVIEWS=[(601,"units_review"),(602,"color_space_review"),(603,"asset_links_review"),(604,"dependency_review"),(605,"scene_integrity_review")]
@dataclass(frozen=True)
class ShotIssue:
 source_number:int; field:str; code:str; message:str
def _s(v): return isinstance(v,str) and bool(v.strip())
def _a(v): return isinstance(v,Mapping) and all(_s(v.get(k)) for k in ("artifact_id","uri","description","version"))
def validate_shot_assembly(p:Mapping[str,Any]):
 out=[]
 required=[(589,"shot_id"),(590,"shot_file_structure"),(591,"imported_assets"),(592,"character_connections"),(593,"prop_connections"),(594,"environment_connections"),(595,"camera_connections"),(596,"audio_connections"),(597,"frame_rate"),(598,"frame_range"),(599,"timecode_map"),(600,"resolution"),(601,"units_review"),(602,"color_space_review"),(603,"asset_links_review"),(604,"dependency_review"),(605,"scene_integrity_review"),(606,"shot_assembly"),(607,"approval")]
 for n,f in required:
  v=p.get(f)
  if f=="shot_id": ok=_s(v)
  elif f in ("frame_rate",): ok=isinstance(v,(int,float)) and v>0
  elif f=="frame_range": ok=isinstance(v,Mapping) and isinstance(v.get("start"),int) and isinstance(v.get("end"),int) and v["end"]>=v["start"]
  elif f=="timecode_map": ok=isinstance(v,Mapping) and bool(v) and all(_s(k) and isinstance(x,(int,float)) and x>=0 for k,x in v.items())
  elif f=="resolution": ok=isinstance(v,Mapping) and all(isinstance(v.get(k),int) and v[k]>0 for k in ("width","height"))
  elif f.endswith("_review"): ok=isinstance(v,Mapping) and v.get("result")=="pass" and _s(v.get("reviewer")) and _s(v.get("notes"))
  elif f=="approval": ok=isinstance(v,Mapping) and v.get("approved") in (True,False) and _s(v.get("approver")) and _s(v.get("decision_id"))
  elif f=="imported_assets": ok=isinstance(v,Mapping) and bool(v) and all(_s(k) and _a(x) for k,x in v.items())
  else: ok=isinstance(v,Mapping) and bool(v) and all(_s(k) and _a(x) for k,x in v.items())
  if f not in p: out.append(ShotIssue(n,f,"MISSING",f"Missing source item {n}"))
  elif not ok: out.append(ShotIssue(n,f,"INVALID",f"Invalid source item {n}"))
 if isinstance(p.get("approval"),Mapping) and p["approval"].get("approved") is True:
  for n,f in [(601,"units_review"),(602,"color_space_review"),(603,"asset_links_review"),(604,"dependency_review"),(605,"scene_integrity_review")]:
   if not isinstance(p.get(f),Mapping) or p[f].get("result")!="pass": out.append(ShotIssue(607,"approval","SCENE_GATE_FAILED",f"{f} must pass"))
 return out
def _canon(v): return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str)
def build_shot_assembly(p:Mapping[str,Any],*,layout_sha256:str,animation_ready_sha256:str,asset_registry_sha256:str,audio_package_sha256:str):
 issues=validate_shot_assembly(p); upstream={"layout_sha256":layout_sha256,"animation_ready_sha256":animation_ready_sha256,"asset_registry_sha256":asset_registry_sha256,"audio_package_sha256":audio_package_sha256}
 for k,v in upstream.items():
  if not _s(v) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v.lower()): issues.append(ShotIssue(607,k,"INVALID_UPSTREAM_HASH","Valid upstream SHA-256 required"))
 approved=isinstance(p.get("approval"),Mapping) and p["approval"].get("approved") is True
 r={"artifact_type":"GENESIS_SHOT_ASSEMBLY_PACKAGE","schema_version":"1.0.0","source_items":list(range(589,608)),"upstream":upstream,"payload":dict(p),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_LAYOUT_AND_ANIMATION" if approved else "HUMAN_APPROVAL_REQUIRED")}
 r["sha256"]=hashlib.sha256(_canon(r).encode()).hexdigest(); return r
