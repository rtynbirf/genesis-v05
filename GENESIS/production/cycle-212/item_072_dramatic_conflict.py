"""GEN-PROD-072: deterministic dramatic-conflict contract compiler."""
from __future__ import annotations
from typing import Any
import hashlib, json

SOURCE_ID=72
SOURCE_TITLE="Определение драматургического конфликта."
VERSION="1.0.0"
CONFLICT_TYPES=("internal","interpersonal","social","environmental","technological","moral","institutional","other")
RESOLUTION_MODES=("win","lose","compromise","transform","endure","deliberately_unresolved")

def canonical_sha256(value:Any)->str:
    raw=json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()

def compile_dramatic_conflict(data:dict[str,Any])->dict[str,Any]:
    errors=[]; warnings=[]
    if not isinstance(data,dict):
        data={}; errors.append("input must be an object")
    required=("project_id","story_arc_ref","story_arc_sha256","central_question","protagonist","goal","opposing_force","stakes","obstacle","incompatibility","escalation","resolution_condition","conflict_type","evidence_refs","prepared_by","prepared_on","human_review")
    for k in required:
        if k not in data: errors.append(f"{k} is required")
    for k in ("project_id","story_arc_ref","central_question","goal","opposing_force","stakes","obstacle","incompatibility","escalation","resolution_condition","prepared_by","prepared_on"):
        if not isinstance(data.get(k),str) or not data[k].strip(): errors.append(f"{k} must be a non-empty string")
    digest=data.get("story_arc_sha256")
    if not isinstance(digest,str) or len(digest)!=64 or any(c not in "0123456789abcdef" for c in digest):
        errors.append("story_arc_sha256 must be a lowercase SHA-256 digest")
    protagonist=data.get("protagonist")
    if not isinstance(protagonist,dict):
        errors.append("protagonist must be an object"); protagonist={}
    for k in ("entity_id","description","want","need"):
        if not isinstance(protagonist.get(k),str) or not protagonist[k].strip(): errors.append(f"protagonist.{k} is required")
    if not isinstance(data.get("conflict_type"),str) or data.get("conflict_type") not in CONFLICT_TYPES: errors.append("conflict_type is invalid")
    refs=data.get("evidence_refs")
    if not isinstance(refs,list) or not refs or any(not isinstance(x,str) or not x.strip() for x in refs): errors.append("evidence_refs must be a non-empty list of strings")
    phases=data.get("phase_alignment")
    if not isinstance(phases,dict):
        errors.append("phase_alignment must be an object"); phases={}
    for p in ("beginning","development","climax","resolution"):
        item=phases.get(p)
        if not isinstance(item,dict): errors.append(f"phase_alignment.{p} must be an object"); continue
        for k in ("conflict_state","change_from_previous","evidence_refs"):
            v=item.get(k)
            if k=="evidence_refs":
                if not isinstance(v,list) or not v or any(not isinstance(x,str) or not x.strip() for x in v): errors.append(f"phase_alignment.{p}.{k} required")
            elif not isinstance(v,str) or not v.strip(): errors.append(f"phase_alignment.{p}.{k} required")
    mode=data.get("resolution_mode")
    if mode is not None and (not isinstance(mode,str) or mode not in RESOLUTION_MODES): errors.append("resolution_mode is invalid")
    if not data.get("resolution_condition"): pass
    if isinstance(data.get("goal"),str) and isinstance(data.get("opposing_force"),str) and data.get("goal","").strip().casefold()==data.get("opposing_force","").strip().casefold():
        errors.append("goal and opposing_force must describe distinct forces")
    if isinstance(data.get("stakes"),str) and data["stakes"].strip().casefold() in {"none","n/a","нет","отсутствуют"}:
        errors.append("stakes must identify a meaningful consequence")
    review=data.get("human_review")
    if not isinstance(review,dict): errors.append("human_review must be an object"); review={}
    if review.get("status") not in {"not_reviewed","revise","approved"}: errors.append("human_review.status invalid")
    if review.get("status")=="approved":
        for k in ("reviewer_id","decision_ref","reviewed_at"):
            if not isinstance(review.get(k),str) or not review[k].strip(): errors.append(f"human_review.{k} required for approval")
    if review.get("status")=="revise": warnings.append("human review requests revision")
    if mode is None: warnings.append("resolution_mode not yet authored")
    result={"source_id":SOURCE_ID,"source_title":SOURCE_TITLE,"version":VERSION,
      "status":"BLOCKED_WITH_EVIDENCE" if errors else ("HUMAN_APPROVAL_REQUIRED" if review.get("status")!="approved" else "IMPLEMENTED"),
      "project_id":data.get("project_id"),"upstream":{"item_71_ref":data.get("story_arc_ref"),"item_71_sha256":digest},
      "conflict":{"central_question":data.get("central_question"),"protagonist":protagonist,"goal":data.get("goal"),
        "opposing_force":data.get("opposing_force"),"stakes":data.get("stakes"),"obstacle":data.get("obstacle"),
        "incompatibility":data.get("incompatibility"),"escalation":data.get("escalation"),
        "resolution_condition":data.get("resolution_condition"),"resolution_mode":mode,"conflict_type":data.get("conflict_type")},
      "phase_alignment":phases,"evidence_refs":refs,"errors":errors,"warnings":warnings,"human_review":review}
    result["output_sha256"]=canonical_sha256(result)
    return result

def validate_dramatic_conflict(data:dict[str,Any])->dict[str,Any]:
    """Pure adapter. Does not write story content or approve creative decisions."""
    return compile_dramatic_conflict(data)
