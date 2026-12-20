"""GEN-PROD-071: deterministic four-phase narrative arc compiler."""
from __future__ import annotations
from typing import Any
import hashlib, json
SOURCE_ID=71
SOURCE_TITLE="Определение начала, развития, кульминации и завершения."
ALGORITHM_VERSION="1.0.0"
PHASES=("beginning","development","climax","resolution")
MAX_BEATS=120

def canonical_sha256(value: Any) -> str:
    raw=json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()

def compile_four_phase_arc(data: dict[str,Any]) -> dict[str,Any]:
    errors=[]; warnings=[]
    if not isinstance(data,dict):
        data={}; errors.append("input must be an object")
    required=("project_id","story_structure_ref","story_structure_sha256","target_duration_seconds","prepared_by","prepared_on","beats","phase_notes","human_review")
    for k in required:
        if k not in data: errors.append(f"{k} is required")
    for k in ("project_id","story_structure_ref","prepared_by","prepared_on"):
        if not isinstance(data.get(k),str) or not data[k].strip(): errors.append(f"{k} must be a non-empty string")
    upstream=data.get("story_structure_sha256")
    if not isinstance(upstream,str) or len(upstream)!=64 or any(c not in "0123456789abcdef" for c in upstream):
        errors.append("story_structure_sha256 must be a lowercase SHA-256 hex digest")
    target=data.get("target_duration_seconds")
    if not isinstance(target,int) or isinstance(target,bool) or target<=0: errors.append("target_duration_seconds must be a positive integer")
    beats=data.get("beats")
    if not isinstance(beats,list) or not beats:
        errors.append("beats must be a non-empty list"); beats=[]
    if len(beats)>MAX_BEATS: errors.append(f"beats exceeds maximum of {MAX_BEATS}")
    ids=set(); previous_order=0; seen=[]; durations={p:0 for p in PHASES}; phase_beats={p:[] for p in PHASES}; total=0; valid_tensions=[]; climax_tensions=[]
    for i,b in enumerate(beats):
        if not isinstance(b,dict): errors.append(f"beats[{i}] must be an object"); continue
        for k in ("beat_id","phase","dramatic_function","causal_link"):
            if not isinstance(b.get(k),str) or not b[k].strip(): errors.append(f"beats[{i}].{k} is required")
        bid=b.get("beat_id")
        if isinstance(bid,str):
            if bid in ids: errors.append(f"duplicate beat_id: {bid}")
            ids.add(bid)
        p=b.get("phase")
        if p not in PHASES: errors.append(f"beats[{i}].phase is invalid")
        else:
            if not seen or seen[-1]!=p:
                if p in seen: errors.append(f"phase {p} is non-contiguous")
                seen.append(p); phase_beats[p].append(bid)
            else: phase_beats[p].append(bid)
        order=b.get("order")
        if not isinstance(order,int) or isinstance(order,bool) or order<=previous_order: errors.append(f"beats[{i}].order must strictly increase")
        else: previous_order=order
        sec=b.get("duration_seconds")
        if not isinstance(sec,int) or isinstance(sec,bool) or sec<=0: errors.append(f"beats[{i}].duration_seconds must be positive")
        else:
            total+=sec
            if isinstance(p,str) and p in durations: durations[p]+=sec
        tension=b.get("tension_score")
        if not isinstance(tension,int) or isinstance(tension,bool) or not 1<=tension<=10: errors.append(f"beats[{i}].tension_score must be integer 1..10")
        else:
            valid_tensions.append(tension)
            if p=="climax": climax_tensions.append(tension)
        refs=b.get("evidence_refs")
        if not isinstance(refs,list) or not refs or any(not isinstance(x,str) or not x.strip() for x in refs): errors.append(f"beats[{i}].evidence_refs must be non-empty strings")
    if seen!=list(PHASES): errors.append("beats must traverse beginning, development, climax, resolution exactly in order")
    for p in PHASES:
        if not phase_beats[p]: errors.append(f"phase {p} must contain at least one beat")
    if isinstance(target,int) and not isinstance(target,bool) and target>0:
        if total>target: errors.append("sum of beat durations exceeds target_duration_seconds")
        elif total<target: warnings.append(f"{target-total} seconds are unallocated")
    notes=data.get("phase_notes")
    if not isinstance(notes,dict): errors.append("phase_notes must be an object"); notes={}
    if set(notes)!=set(PHASES): errors.append("phase_notes must contain exactly the four phases")
    for p in PHASES:
        n=notes.get(p)
        if not isinstance(n,dict): errors.append(f"phase_notes.{p} must be an object"); continue
        for k in ("objective","entry_condition","exit_condition","transition_rationale"):
            if not isinstance(n.get(k),str) or not n[k].strip(): errors.append(f"phase_notes.{p}.{k} is required")
        refs=n.get("evidence_refs")
        if not isinstance(refs,list) or not refs or any(not isinstance(x,str) or not x.strip() for x in refs): errors.append(f"phase_notes.{p}.evidence_refs required")
    res=notes.get("resolution",{})
    if isinstance(res,dict) and res.get("closure") not in {"resolved","deliberately_open"}: errors.append("phase_notes.resolution.closure must be resolved or deliberately_open")
    if valid_tensions and climax_tensions and max(climax_tensions)<max(valid_tensions): warnings.append("climax phase does not contain the highest tension score")
    if durations["resolution"]>durations["climax"] and durations["climax"]: warnings.append("resolution exceeds climax duration; review pacing")
    review=data.get("human_review")
    if not isinstance(review,dict): errors.append("human_review must be an object"); review={}
    if review.get("status") not in {"not_reviewed","revise","approved"}: errors.append("human_review.status invalid")
    if review.get("status")=="approved":
        for k in ("reviewer_id","decision_ref","reviewed_at"):
            if not isinstance(review.get(k),str) or not review[k].strip(): errors.append(f"human_review.{k} required for approval")
    if review.get("status")=="revise": warnings.append("human review requests revision")
    result={"source_id":SOURCE_ID,"source_title":SOURCE_TITLE,"algorithm_version":ALGORITHM_VERSION,
      "status":"BLOCKED_WITH_EVIDENCE" if errors else ("HUMAN_APPROVAL_REQUIRED" if review.get("status")!="approved" else "IMPLEMENTED"),
      "project_id":data.get("project_id"),"upstream":{"item_70_ref":data.get("story_structure_ref"),"item_70_sha256":upstream},
      "target_duration_seconds":target,"allocated_duration_seconds":total,"phase_order":list(PHASES),
      "phase_beats":phase_beats,"phase_duration_seconds":durations,"phase_notes":notes,"beats":beats,
      "errors":errors,"warnings":warnings,"human_review":review}
    result["output_sha256"]=canonical_sha256(result)
    return result

def validate_four_phase_arc(data:dict[str,Any])->dict[str,Any]:
    """Pure adapter: no external I/O, retries or mutations."""
    return compile_four_phase_arc(data)
