"""Stage 19: 3D character, prop and environment modeling (441-466)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping

FIELDS=[
(441,"base_forms","artifact_map"),(442,"high_poly_models","artifact_map"),(443,"low_poly_models","artifact_map"),
(444,"primary_topology","artifact_map"),(445,"deformable_topology","artifact_map"),(446,"edge_flow_review","review"),
(447,"symmetry_review","review"),(448,"faces","artifact_map"),(449,"eyes","artifact_map"),(450,"mouths","artifact_map"),
(451,"teeth_tongues","artifact_map"),(452,"hair","artifact_map"),(453,"clothing","artifact_map"),(454,"footwear","artifact_map"),
(455,"accessories","artifact_map"),(456,"detail_parts","artifact_map"),(457,"prop_models","artifact_map"),
(458,"environment_models","artifact_map"),(459,"proportion_review","review"),(460,"silhouette_review","review"),
(461,"deformation_tests","review"),(462,"geometry_optimization","artifact_map"),(463,"normal_review","review"),
(464,"geometry_error_review","review"),(465,"final_models","artifact_map"),(466,"approval","approval")]
@dataclass(frozen=True)
class ModelIssue:
    source_number:int; field:str; code:str; message:str
def _s(x): return isinstance(x,str) and bool(x.strip())
def _a(x): return isinstance(x,Mapping) and all(_s(x.get(k)) for k in ("artifact_id","uri","description","version"))
def validate_3d_modeling(p:Mapping[str,Any]):
    out=[]
    for n,f,k in FIELDS:
        v=p.get(f)
        ok=(_a(v) if k=="artifact" else
            isinstance(v,Mapping) and bool(v) and all(_s(a) and _a(b) for a,b in v.items()) if k=="artifact_map" else
            isinstance(v,Mapping) and v.get("result")=="pass" and _s(v.get("reviewer")) and _s(v.get("notes")) if k=="review" else
            isinstance(v,Mapping) and v.get("approved") in (True,False) and _s(v.get("approver")) and _s(v.get("decision_id")))
        if f not in p: out.append(ModelIssue(n,f,"MISSING",f"Missing source item {n}: {f}"))
        elif not ok: out.append(ModelIssue(n,f,"INVALID",f"Invalid source item {n}: {f}"))
    groups=("base_forms","primary_topology","deformable_topology","faces","eyes","mouths","teeth_tongues","hair","clothing","footwear","accessories","detail_parts","geometry_optimization","final_models")
    keys=set(p.get("base_forms",{})) if isinstance(p.get("base_forms"),Mapping) else set()
    for f in groups[1:]:
        v=p.get(f)
        if isinstance(v,Mapping) and keys and set(v)!=keys:
            n=next(n for n,name,_ in FIELDS if name==f)
            out.append(ModelIssue(n,f,"ASSET_COVERAGE_MISMATCH","Character component coverage must match base-form inventory"))
    for f in ("edge_flow_review","symmetry_review","proportion_review","silhouette_review","deformation_tests","normal_review","geometry_error_review"):
        if isinstance(p.get(f),Mapping) and p[f].get("result")!="pass":
            n=next(n for n,name,_ in FIELDS if name==f)
            out.append(ModelIssue(n,f,"REVIEW_FAILED","Required modeling review must pass"))
    if isinstance(p.get("approval"),Mapping) and p["approval"].get("approved") is True:
        for f in ("edge_flow_review","symmetry_review","proportion_review","silhouette_review","deformation_tests","normal_review","geometry_error_review"):
            if not isinstance(p.get(f),Mapping) or p[f].get("result")!="pass":
                out.append(ModelIssue(466,"approval","APPROVAL_GATE_FAILED",f"{f} must pass before model approval"))
    return out
def _canon(v): return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str)
def build_3d_model_package(p:Mapping[str,Any],*,previs_sha256:str,asset_registry_sha256:str,character_identity_sha256:str,visual_bible_sha256:str):
    issues=validate_3d_modeling(p)
    upstream={"previs_sha256":previs_sha256,"asset_registry_sha256":asset_registry_sha256,"character_identity_sha256":character_identity_sha256,"visual_bible_sha256":visual_bible_sha256}
    for k,v in upstream.items():
        if not _s(v) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v.lower()): issues.append(ModelIssue(466,k,"INVALID_UPSTREAM_HASH","Valid upstream SHA-256 required"))
    approved=isinstance(p.get("approval"),Mapping) and p["approval"].get("approved") is True
    result={"artifact_type":"GENESIS_3D_MODEL_PACKAGE","schema_version":"1.0.0","source_items":list(range(441,467)),"upstream":upstream,"payload":dict(p),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_RIGGING" if approved else "HUMAN_APPROVAL_REQUIRED")}
    result["sha256"]=hashlib.sha256(_canon(result).encode()).hexdigest()
    return result
