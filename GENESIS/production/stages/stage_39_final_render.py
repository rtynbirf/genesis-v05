"""Stage 39: final_render (885-902)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(885,"render_queue","artifact"),(886,"frame_job_partition","artifact"),(887,"compute_resource_assignment","artifact"),(888,"render_execution","artifact"),(889,"execution_monitoring","artifact"),(890,"time_monitoring","artifact"),(891,"resource_monitoring","artifact"),(892,"error_monitoring","artifact"),(893,"failed_job_retry","artifact"),(894,"sequence_completeness","artifact"),(895,"corrupt_file_review","review"),(896,"frame_numbering","artifact"),(897,"resolution_review","review"),(898,"color_space_review","review"),(899,"missing_frame_review","review"),(900,"render_sequence","artifact"),(901,"render_report","artifact"),(902,"final_render_approval","approval")]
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
    if k=="review" and (not isinstance(p.get(f),Mapping) or p[f].get("result")!="pass"): out.append(StageIssue(902,af,"REVIEW_GATE_FAILED",f"{f} must pass"))
 return out
def build_package(p:Mapping[str,Any],**upstream):
 issues=validate(p)
 for k,v in upstream.items():
  if not _s(v) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v.lower()): issues.append(StageIssue(902,k,"INVALID_UPSTREAM_HASH","Valid SHA-256 required"))
 a=next((p.get(f) for _,f,k in FIELDS if k=="approval"),None); approved=isinstance(a,Mapping) and a.get("approved") is True
 r={"artifact_type":"GENESIS_STAGE_39_PACKAGE","schema_version":"1.0.0","source_items":list(range(885,903)),"upstream":dict(sorted(upstream.items())),"payload":dict(p),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_NEXT_STAGE" if approved else "HUMAN_APPROVAL_REQUIRED")}
 r["sha256"]=hashlib.sha256(json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest(); return r
