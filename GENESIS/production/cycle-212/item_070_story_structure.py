"""GEN-PROD-070: validate and compile the overall story structure."""
from __future__ import annotations
import hashlib,json
from typing import Any

ITEM_ID="GEN-PROD-070"
ACTS=("setup","development","resolution")
REQUIRED_GATES=("approved_concept_linked","major_turning_points_defined","character_arcs_mapped","causal_continuity_reviewed","runtime_estimate_reviewed")

def compile_story_structure(data:dict[str,Any])->dict[str,Any]:
    errors=[];warnings=[]
    if not isinstance(data,dict): data={};errors.append("input must be an object")
    for k in ("project_id","work_title","concept_id","structure_version","structure_owner_id","prepared_on"):
        if not isinstance(data.get(k),str) or not data[k].strip():errors.append(f"{k} is required")
    team=data.get("team_member_ids")
    if not isinstance(team,list) or not team or any(not isinstance(x,str) or not x.strip() for x in team):
        errors.append("team_member_ids must be a non-empty list");team=[]
    if data.get("structure_owner_id") not in team:errors.append("structure_owner_id must belong to team_member_ids")
    acts=data.get("acts")
    if not isinstance(acts,list) or len(acts)!=3:errors.append("acts must contain exactly three structural acts");acts=[]
    act_names=[]
    beat_ids=set();beat_count=0;duration=0
    for i,act in enumerate(acts):
        if not isinstance(act,dict):errors.append(f"acts[{i}] must be an object");continue
        name=act.get("act_id")
        if name not in ACTS:errors.append(f"acts[{i}].act_id must be one of {ACTS}")
        act_names.append(name)
        if not isinstance(act.get("purpose"),str) or not act["purpose"].strip():errors.append(f"acts[{i}].purpose is required")
        beats=act.get("beats")
        if not isinstance(beats,list) or not beats:errors.append(f"acts[{i}].beats must be a non-empty list");continue
        for j,beat in enumerate(beats):
            beat_count+=1
            if not isinstance(beat,dict):errors.append(f"acts[{i}].beats[{j}] must be an object");continue
            bid=beat.get("beat_id")
            if not isinstance(bid,str) or not bid.strip():errors.append(f"acts[{i}].beats[{j}].beat_id required")
            elif bid in beat_ids:errors.append(f"duplicate beat_id: {bid}")
            else:beat_ids.add(bid)
            for k in ("title","description","dramatic_function","owner_id"):
                if not isinstance(beat.get(k),str) or not beat[k].strip():errors.append(f"acts[{i}].beats[{j}].{k} required")
            if beat.get("owner_id") not in team:errors.append(f"acts[{i}].beats[{j}].owner_id must belong to team")
            mins=beat.get("estimated_minutes")
            if not isinstance(mins,(int,float)) or isinstance(mins,bool) or mins<=0:errors.append(f"acts[{i}].beats[{j}].estimated_minutes must be positive")
            else:duration+=mins
            if not isinstance(beat.get("evidence_refs"),list) or not beat["evidence_refs"] or any(not isinstance(x,str) or not x.strip() for x in beat["evidence_refs"]):
                errors.append(f"acts[{i}].beats[{j}].evidence_refs required")
    if len(set(act_names))!=3 or set(act_names)!=set(ACTS):errors.append("each of setup, development and resolution must appear exactly once")
    arcs=data.get("character_arcs")
    if not isinstance(arcs,list) or not arcs:errors.append("character_arcs must be a non-empty list");arcs=[]
    arc_ids=set()
    for i,arc in enumerate(arcs):
        if not isinstance(arc,dict):errors.append(f"character_arcs[{i}] must be an object");continue
        for k in ("character_id","starting_state","ending_state","change_description","owner_id"):
            if not isinstance(arc.get(k),str) or not arc[k].strip():errors.append(f"character_arcs[{i}].{k} required")
        if arc.get("character_id") in arc_ids:errors.append("character_id values in character_arcs must be unique")
        arc_ids.add(arc.get("character_id"))
        if arc.get("owner_id") not in team:errors.append(f"character_arcs[{i}].owner_id must belong to team")
        refs=arc.get("beat_refs")
        if not isinstance(refs,list) or not refs or any(x not in beat_ids for x in refs):errors.append(f"character_arcs[{i}].beat_refs must reference existing beats")
    links=data.get("causal_links")
    if not isinstance(links,list) or not links:errors.append("causal_links must be a non-empty list");links=[]
    for i,link in enumerate(links):
        if not isinstance(link,dict):errors.append(f"causal_links[{i}] must be an object");continue
        for k in ("from_beat_id","to_beat_id","causal_explanation"):
            if not isinstance(link.get(k),str) or not link[k].strip():errors.append(f"causal_links[{i}].{k} required")
        if link.get("from_beat_id") not in beat_ids or link.get("to_beat_id") not in beat_ids:errors.append(f"causal_links[{i}] references unknown beat")
        if link.get("from_beat_id")==link.get("to_beat_id"):errors.append(f"causal_links[{i}] cannot link a beat to itself")
    if len(beat_ids)>1 and len(links)<len(beat_ids)-1:warnings.append("causal link coverage is sparse; review story continuity")
    target=data.get("target_runtime_minutes")
    if not isinstance(target,(int,float)) or isinstance(target,bool) or target<=0:errors.append("target_runtime_minutes must be positive")
    elif duration and abs(duration-target)/target>0.15:warnings.append("estimated beat runtime differs from target by more than 15 percent")
    gates=data.get("gates")
    if not isinstance(gates,dict):errors.append("gates must be an object");gates={}
    for k in REQUIRED_GATES:
        if gates.get(k) not in {"pass","revise","not_assessed"}:errors.append(f"gates.{k} invalid")
    ready=not errors and all(gates.get(k)=="pass" for k in REQUIRED_GATES)
    if not ready and not errors:warnings.append("story structure remains in development until all gates pass")
    result={"item_id":ITEM_ID,"project_id":data.get("project_id"),"work_title":data.get("work_title"),"concept_id":data.get("concept_id"),"structure_version":data.get("structure_version"),"acts":acts,"beat_count":beat_count,"estimated_runtime_minutes":round(duration,2),"target_runtime_minutes":target,"character_arcs":arcs,"causal_links":links,"gates":gates,"status":"NEEDS_INPUT" if errors else "READY_FOR_HANDOFF" if ready else "IN_DEVELOPMENT","errors":errors,"warnings":warnings}
    result["structure_sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    return result

def compile_dossier(data:dict[str,Any])->dict[str,Any]:
    return compile_story_structure(data)
