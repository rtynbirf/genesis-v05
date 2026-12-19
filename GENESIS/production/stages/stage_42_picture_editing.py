"""Stage 42: picture editing (944-960)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(944,"approved_shot_import","artifact"),(945,"shot_list_compliance","artifact"),(946,"edit_point_review","review"),(947,"final_sequence","artifact"),(948,"runtime_review","review"),(949,"edit_rhythm","artifact"),(950,"transitions","artifact"),(951,"cuts","artifact"),(952,"edit_pauses","artifact"),(953,"action_sequence_review","review"),(954,"motion_continuity_review","review"),(955,"screen_axis_review","review"),(956,"animatic_compliance_review","review"),(957,"approved_change_record","artifact"),(958,"whole_film_scene_review","review"),(959,"picture_lock","artifact"),(960,"picture_edit_approval","approval")]
@dataclass(frozen=True)
class StageIssue:
 source_number:int; field:str; code:str; message:str
def _s(v): return isinstance(v,str) and bool(v.strip())
def _a(v): return isinstance(v,Mapping) and all(_s(v.get(k)) for k in ("artifact_id","uri","description","version"))
def validate(p:Mapping[str,Any]):
 out=[]
 for n,f,k in FIELDS:
  v=p.get(f)
  ok=isinstance(v,Mapping) and bool(v) and all(_s(x) and _a(y) for x,y in v.items()) if k=="artifact" else isinstance(v,Mapping) and v.get("result")=="pass" and _s(v.get("reviewer")) and _s(v.get("notes")) if k=="review" else isinstance(v,Mapping) and v.get("approved") in (True,False) and _s(v.get("approver")) and _s(v.get("decision_id"))
  if f not in p: out.append(StageIssue(n,f,"MISSING",f"Missing source item {n}"))
  elif not ok: out.append(StageIssue(n,f,"INVALID",f"Invalid source item {n}"))
 if isinstance(p.get("picture_edit_approval"),Mapping) and p["picture_edit_approval"].get("approved") is True:
  for n,f,k in FIELDS:
   if k=="review" and (not isinstance(p.get(f),Mapping) or p[f].get("result")!="pass"): out.append(StageIssue(960,"picture_edit_approval","REVIEW_GATE_FAILED",f"{f} must pass"))
 return out
def build_package(p:Mapping[str,Any],**upstream):
 issues=validate(p)
 for k,v in upstream.items():
  if not _s(v) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v.lower()): issues.append(StageIssue(960,k,"INVALID_UPSTREAM_HASH","Valid SHA-256 required"))
 approved=isinstance(p.get("picture_edit_approval"),Mapping) and p["picture_edit_approval"].get("approved") is True
 r={"artifact_type":"GENESIS_STAGE_42_PACKAGE","schema_version":"1.0.0","source_items":list(range(944,961)),"upstream":dict(sorted(upstream.items())),"payload":dict(p),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_NEXT_STAGE" if approved else "HUMAN_APPROVAL_REQUIRED")}
 r["sha256"]=hashlib.sha256(json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest(); return r
