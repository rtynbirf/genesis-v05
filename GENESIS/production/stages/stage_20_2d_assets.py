"""Stage 20: 2D and traditional animation model assets (467-484)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[
(467,"model_sheets"),(468,"turnaround_sheets"),(469,"proportion_sheets"),(470,"expression_sheets"),
(471,"pose_sheets"),(472,"motion_sheets"),(473,"angle_sheets"),(474,"construction_templates"),
(475,"element_libraries"),(476,"backgrounds"),(477,"layered_sets"),(478,"foreground_elements"),
(479,"midground_elements"),(480,"background_elements"),(481,"prop_libraries"),(482,"animation_ready_models")]
@dataclass(frozen=True)
class Art2DIssue:
    source_number:int; field:str; code:str; message:str
def _s(x): return isinstance(x,str) and bool(x.strip())
def _a(x): return isinstance(x,Mapping) and all(_s(x.get(k)) for k in ("artifact_id","uri","description","version"))
def validate_2d_assets(p:Mapping[str,Any]):
    out=[]
    for n,f in FIELDS:
        v=p.get(f)
        if not isinstance(v,Mapping) or not v or not all(_s(k) and _a(a) for k,a in v.items()):
            out.append(Art2DIssue(n,f,"MISSING_OR_INVALID",f"Source item {n} requires an artifact map"))
    review=p.get("model_sheet_compliance")
    if not isinstance(review,Mapping) or review.get("result") not in ("pass","fail") or not _s(review.get("reviewer")) or not _s(review.get("notes")):
        out.append(Art2DIssue(483,"model_sheet_compliance","INVALID","Model-sheet compliance review is required"))
    elif review["result"]!="pass": out.append(Art2DIssue(483,"model_sheet_compliance","COMPLIANCE_FAILED","Animation-ready models must match approved model sheets"))
    approval=p.get("approval")
    if not isinstance(approval,Mapping) or approval.get("approved") not in (True,False) or not _s(approval.get("approver")) or not _s(approval.get("decision_id")):
        out.append(Art2DIssue(484,"approval","INVALID","Human approval decision is required"))
    elif approval["approved"] and (not isinstance(review,Mapping) or review.get("result")!="pass"):
        out.append(Art2DIssue(484,"approval","APPROVAL_GATE_FAILED","Model-sheet compliance must pass before approval"))
    return out
def _canon(v): return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str)
def build_2d_asset_package(p:Mapping[str,Any],*,visual_bible_sha256:str,character_identity_sha256:str,storyboard_sha256:str):
    issues=validate_2d_assets(p)
    upstream={"visual_bible_sha256":visual_bible_sha256,"character_identity_sha256":character_identity_sha256,"storyboard_sha256":storyboard_sha256}
    for k,v in upstream.items():
        if not _s(v) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v.lower()): issues.append(Art2DIssue(484,k,"INVALID_UPSTREAM_HASH","Valid upstream SHA-256 required"))
    approved=isinstance(p.get("approval"),Mapping) and p["approval"].get("approved") is True
    r={"artifact_type":"GENESIS_2D_MODEL_ASSET_PACKAGE","schema_version":"1.0.0","source_items":list(range(467,485)),"upstream":upstream,"payload":dict(p),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_2D_ANIMATION" if approved else "HUMAN_APPROVAL_REQUIRED")}
    r["sha256"]=hashlib.sha256(_canon(r).encode()).hexdigest()
    return r
