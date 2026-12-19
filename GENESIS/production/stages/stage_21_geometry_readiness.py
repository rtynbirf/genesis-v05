"""Stage 21: retopology, UV and geometry readiness (485-497)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(485,"mesh_density_review","review"),(486,"uv_layouts","artifact_map"),(487,"uv_island_review","review"),(488,"uv_overlap_review","review"),(489,"uv_space_optimization","artifact_map"),(490,"texture_coordinates","artifact_map"),(491,"deformation_suitability_review","review"),(492,"subdivision_geometry_review","review"),(493,"subdivision_surface_review","review"),(494,"detail_level_review","review"),(495,"lod_assets","optional_artifact_map"),(496,"technical_reports","artifact_map"),(497,"approval","approval")]
@dataclass(frozen=True)
class GeometryIssue:
    source_number:int; field:str; code:str; message:str
def _s(v): return isinstance(v,str) and bool(v.strip())
def _a(v): return isinstance(v,Mapping) and all(_s(v.get(k)) for k in ("artifact_id","uri","description","version"))
def validate_geometry(p:Mapping[str,Any]):
    out=[]
    for n,f,k in FIELDS:
        v=p.get(f)
        if f not in p and k=="optional_artifact_map": continue
        if k=="review": ok=isinstance(v,Mapping) and v.get("result")=="pass" and _s(v.get("reviewer")) and _s(v.get("notes"))
        elif k in ("artifact_map","optional_artifact_map"): ok=(v is None or (isinstance(v,Mapping) and all(_s(x) and _a(y) for x,y in v.items()))) if k=="optional_artifact_map" else (isinstance(v,Mapping) and bool(v) and all(_s(x) and _a(y) for x,y in v.items()))
        else: ok=isinstance(v,Mapping) and v.get("approved") in (True,False) and _s(v.get("approver")) and _s(v.get("decision_id"))
        if not ok: out.append(GeometryIssue(n,f,"INVALID",f"Source item {n} is missing or invalid"))
    for f in ("uv_island_review","uv_overlap_review","deformation_suitability_review","subdivision_geometry_review","subdivision_surface_review","detail_level_review","mesh_density_review"):
        if isinstance(p.get(f),Mapping) and p[f].get("result")!="pass":
            n=next(n for n,name,_ in FIELDS if name==f)
            out.append(GeometryIssue(n,f,"REVIEW_FAILED","Geometry readiness review must pass"))
    if isinstance(p.get("approval"),Mapping) and p["approval"].get("approved") is True:
        for f in ("mesh_density_review","uv_island_review","uv_overlap_review","deformation_suitability_review","subdivision_geometry_review","subdivision_surface_review","detail_level_review"):
            if not isinstance(p.get(f),Mapping) or p[f].get("result")!="pass": out.append(GeometryIssue(497,"approval","APPROVAL_GATE_FAILED",f"{f} must pass"))
    return out
def _canon(v): return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str)
def build_geometry_package(p:Mapping[str,Any],*,model_package_sha256:str,asset_registry_sha256:str):
    issues=validate_geometry(p); upstream={"model_package_sha256":model_package_sha256,"asset_registry_sha256":asset_registry_sha256}
    for k,v in upstream.items():
        if not _s(v) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v.lower()): issues.append(GeometryIssue(497,k,"INVALID_UPSTREAM_HASH","Valid upstream SHA-256 required"))
    approved=isinstance(p.get("approval"),Mapping) and p["approval"].get("approved") is True
    r={"artifact_type":"GENESIS_GEOMETRY_READINESS_PACKAGE","schema_version":"1.0.0","source_items":list(range(485,498)),"upstream":upstream,"payload":dict(p),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_SURFACING" if approved else "HUMAN_APPROVAL_REQUIRED")}
    r["sha256"]=hashlib.sha256(_canon(r).encode()).hexdigest(); return r
