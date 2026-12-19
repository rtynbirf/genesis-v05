"""Stage 29: animation blocking pass (646-668)."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
from typing import Any,Mapping
FIELDS=[(646,"key_poses","artifact_map"),(647,"keyframe_placement","artifact_map"),(648,"action_start","artifact_map"),(649,"action_climax","artifact_map"),(650,"action_end","artifact_map"),(651,"major_translations","artifact_map"),(652,"limb_positions","artifact_map"),(653,"head_positions","artifact_map"),(654,"gaze_positions","artifact_map"),(655,"facial_key_poses","artifact_map"),(656,"timing","artifact_map"),(657,"spacing","artifact_map"),(658,"pauses","artifact_map"),(659,"accents","artifact_map"),(660,"blocking_playblast","artifact_map"),(661,"motion_dramaturgy_review","review"),(662,"action_readability_review","review"),(663,"silhouette_review","review"),(664,"composition_review","review"),(665,"dialogue_sync_review","review"),(666,"director_review","artifact_map"),(667,"blocking_revisions","artifact_map"),(668,"blocking_approval","approval")]
@dataclass(frozen=True)
class BlockingIssue:
 source_number:int; field:str; code:str; message:str
def _s(v): return isinstance(v,str) and bool(v.strip())
def _a(v): return isinstance(v,Mapping) and all(_s(v.get(k)) for k in ("artifact_id","uri","description","version"))
def validate_blocking(p:Mapping[str,Any]):
 out=[]
 for n,f,k in FIELDS:
  v=p.get(f)
  if k=="artifact_map": ok=isinstance(v,Mapping) and bool(v) and all(_s(x) and _a(y) for x,y in v.items())
  elif k=="review": ok=isinstance(v,Mapping) and v.get("result")=="pass" and _s(v.get("reviewer")) and _s(v.get("notes"))
  else: ok=isinstance(v,Mapping) and v.get("approved") in (True,False) and _s(v.get("approver")) and _s(v.get("decision_id"))
  if f not in p: out.append(BlockingIssue(n,f,"MISSING",f"Missing source item {n}"))
  elif not ok: out.append(BlockingIssue(n,f,"INVALID",f"Invalid source item {n}"))
 if isinstance(p.get("blocking_approval"),Mapping) and p["blocking_approval"].get("approved") is True:
  for n,f,k in FIELDS:
   if k=="review" and (not isinstance(p.get(f),Mapping) or p[f].get("result")!="pass"): out.append(BlockingIssue(668,"blocking_approval","BLOCKING_GATE_FAILED",f"{f} must pass"))
 return out
def _canon(v): return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str)
def build_blocking_package(p:Mapping[str,Any],*,acting_sha256:str,layout_sha256:str,dialogue_sha256:str,shot_assembly_sha256:str):
 issues=validate_blocking(p); upstream={"acting_sha256":acting_sha256,"layout_sha256":layout_sha256,"dialogue_sha256":dialogue_sha256,"shot_assembly_sha256":shot_assembly_sha256}
 for k,v in upstream.items():
  if not _s(v) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v.lower()): issues.append(BlockingIssue(668,k,"INVALID_UPSTREAM_HASH","Valid upstream SHA-256 required"))
 approved=isinstance(p.get("blocking_approval"),Mapping) and p["blocking_approval"].get("approved") is True
 r={"artifact_type":"GENESIS_ANIMATION_BLOCKING_PACKAGE","schema_version":"1.0.0","source_items":list(range(646,669)),"upstream":upstream,"payload":dict(p),"validation_issues":[x.__dict__ for x in issues],"status":"NEEDS_INPUT" if issues else ("APPROVED_FOR_SPLINING" if approved else "HUMAN_APPROVAL_REQUIRED")}
 r["sha256"]=hashlib.sha256(_canon(r).encode()).hexdigest(); return r
