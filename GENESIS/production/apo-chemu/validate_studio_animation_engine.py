#!/usr/bin/env python3
"""Validate the studio-grade GENESIS animation production contract (stdlib only)."""
import json, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
CONTRACT = BASE / "STUDIO_ANIMATION_ENGINE.json"
REQUIRED_PHASES = ["development","visual_development","story","layout","animation","backgrounds_lighting","compositing","editorial_sound","mastering_delivery"]
REQUIRED_QC = ["character_identity","model_sheet_conformity","motion_arcs","facial_performance","lip_sync","dialogue_comprehension","music_dialogue_balance","caption_alignment","av_sync","measured_runtime","human_final_signoff"]

def main():
    try:
        data=json.loads(CONTRACT.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"FAIL contract unreadable: {exc}"); return 2
    phases=data.get("phases",[])
    ids=[p.get("id") for p in phases]
    errors=[]
    if data.get("schema")!="genesis-studio-animation-engine": errors.append("wrong schema")
    if ids!=REQUIRED_PHASES: errors.append(f"phase order mismatch: {ids}")
    if [p.get("order") for p in phases]!=list(range(1,10)): errors.append("phase order numbers invalid")
    for p in phases:
        for field in ("departments","inputs","outputs","exit"):
            if not p.get(field): errors.append(f"{p.get('id')}: empty {field}")
    shot=data.get("shot_contract",{})
    for field in ("required","statuses","review_rule","identity_rule"):
        if not shot.get(field): errors.append(f"shot_contract missing {field}")
    if not {"shot_id","duration_frames","asset_versions","source_provenance","review_history"}.issubset(set(shot.get("required",[]))):
        errors.append("shot contract lacks traceability fields")
    qc=data.get("qc",{})
    for domain in ("visual","audio","editorial","technical"):
        if not qc.get(domain): errors.append(f"QC domain missing: {domain}")
    qc_items=set(sum((v for v in qc.values()),[]))
    for item in REQUIRED_QC:
        if item not in qc_items: errors.append(f"QC check missing: {item}")
    runtime=data.get("runtime_policy",{})
    if runtime.get("target_seconds")!=260 or runtime.get("measure")!="ffprobe rendered master duration and decoded audio duration" or runtime.get("must_match") is not True:
        errors.append("runtime policy must measure rendered master and audio")
    evidence=data.get("evidence_policy",{})
    if evidence.get("agent_claim_is_not_evidence") is not True: errors.append("agent claims cannot count as evidence")
    loops=data.get("review_loops",[])
    if len(loops)<4 or any(not x.get("must_log") for x in loops): errors.append("revision loops incomplete")
    if errors:
        print("FAIL studio animation engine")
        for e in errors: print(" -",e)
        return 1
    print(f"PASS studio animation engine: {len(phases)} phases, {len(shot.get('required',[]))} shot fields, {len(qc_items)} QC checks, {len(loops)} revision loops")
    print("NOTE: validates production contract only; does not certify any episode, render, audio, runtime, or human approval.")
    return 0
if __name__=="__main__": raise SystemExit(main())
