#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEN-PROD-029: compile an append-only, hash-chained change/decision ledger."""
from __future__ import annotations
import argparse, hashlib, json, re, sys
from datetime import datetime
from pathlib import Path
from typing import Any

ITEM_ID="GEN-PROD-029"
VERSION="1.0.0"
EVENT_TYPES={"change_request","decision","approval","rejection","implementation","review","rollback","exception"}
STATES={"proposed","approved","rejected","implemented","rolled_back","recorded"}
IMPACT_AREAS={"scope","schedule","budget","resources","quality","risk","technical","creative","legal","delivery","security","operations","other"}
EVENT_FIELDS={"event_id","sequence","event_type","subject_type","subject_id","summary","rationale",
 "actor_id","occurred_at","impact_areas","state","causal_parent_ids","supersedes_event_id",
 "evidence","approved_by","approved_at"}


def _text(v:Any,f:str)->str:
    if not isinstance(v,str) or not v.strip(): raise ValueError(f"{f}: требуется непустая строка")
    return v.strip()


def _ids(v:Any,f:str)->list[str]:
    if not isinstance(v,list) or any(not isinstance(x,str) or not x.strip() for x in v):
        raise ValueError(f"{f} должен быть списком ID")
    out=[x.strip() for x in v]
    if len(out)!=len(set(out)): raise ValueError(f"{f}: повторные ID")
    return sorted(out)


def _timestamp(v:Any,f:str)->str:
    raw=_text(v,f)
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})",raw):
        raise ValueError(f"{f}: требуется timezone-aware ISO-8601")
    try: parsed=datetime.fromisoformat(raw.replace("Z","+00:00"))
    except ValueError as exc: raise ValueError(f"{f}: некорректная дата") from exc
    if parsed.utcoffset() is None: raise ValueError(f"{f}: часовой пояс обязателен")
    return raw


def _hash(obj:dict[str,Any])->str:
    raw=json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(",",":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def compile_change_ledger(brief:dict[str,Any])->dict[str,Any]:
    if not isinstance(brief,dict): raise ValueError("Change Ledger Brief должен быть JSON-объектом")
    allowed={"project_id","change_log_reviewed","team_member_ids","events","decision"}
    extra=sorted(set(brief)-allowed)
    if extra: raise ValueError(f"неизвестные поля верхнего уровня: {extra}")
    project_id=_text(brief.get("project_id"),"project_id")
    reviewed=brief.get("change_log_reviewed")
    if not isinstance(reviewed,bool): raise ValueError("change_log_reviewed должен быть boolean")
    team=set(_ids(brief.get("team_member_ids"),"team_member_ids"))
    raw_events=brief.get("events")
    if not isinstance(raw_events,list): raise ValueError("events должен быть массивом")
    if not raw_events: missing=["events"]
    else: missing=[]
    events={}; sequences=set()
    for i,e in enumerate(raw_events):
        label=f"events[{i}]"
        if not isinstance(e,dict): raise ValueError(f"{label} должен быть объектом")
        extra=sorted(set(e)-EVENT_FIELDS)
        if extra: raise ValueError(f"{label}: неизвестные поля {extra}")
        eid=_text(e.get("event_id"),f"{label}.event_id")
        if eid in events: raise ValueError(f"Повторный event_id: {eid}")
        seq=e.get("sequence")
        if isinstance(seq,bool) or not isinstance(seq,int) or seq<1 or seq in sequences:
            raise ValueError(f"{eid}.sequence должен быть уникальным положительным целым")
        sequences.add(seq)
        etype=_text(e.get("event_type"),f"{label}.event_type")
        if etype not in EVENT_TYPES: raise ValueError(f"{eid}: неизвестный event_type")
        state=_text(e.get("state"),f"{label}.state")
        if state not in STATES: raise ValueError(f"{eid}: неизвестный state")
        actor=_text(e.get("actor_id"),f"{label}.actor_id")
        if actor not in team: raise ValueError(f"{eid}: actor отсутствует в team roster")
        parents=_ids(e.get("causal_parent_ids",[]),f"{label}.causal_parent_ids")
        supersedes=e.get("supersedes_event_id")
        if supersedes is not None: supersedes=_text(supersedes,f"{label}.supersedes_event_id")
        areas=_ids(e.get("impact_areas"),f"{label}.impact_areas")
        if not areas: raise ValueError(f"{eid}.impact_areas не может быть пустым")
        unknown_areas=sorted(set(areas)-IMPACT_AREAS)
        if unknown_areas: raise ValueError(f"{eid}: неизвестные impact_areas {unknown_areas}")
        evidence=_ids(e.get("evidence"),f"{label}.evidence")
        if not evidence: missing.append(f"{eid}.evidence")
        approved_by=e.get("approved_by"); approved_at=e.get("approved_at")
        if state=="approved":
            approved_by=_text(approved_by,f"{label}.approved_by")
            approved_at=_timestamp(approved_at,f"{label}.approved_at")
        elif approved_by not in (None,"") or approved_at not in (None,""):
            raise ValueError(f"{eid}: approval fields допустимы только при state=approved")
        events[eid]={"event_id":eid,"sequence":seq,"event_type":etype,
            "subject_type":_text(e.get("subject_type"),f"{label}.subject_type"),
            "subject_id":_text(e.get("subject_id"),f"{label}.subject_id"),
            "summary":_text(e.get("summary"),f"{label}.summary"),
            "rationale":_text(e.get("rationale"),f"{label}.rationale"),
            "actor_id":actor,"occurred_at":_timestamp(e.get("occurred_at"),f"{label}.occurred_at"),
            "impact_areas":areas,"state":state,"causal_parent_ids":parents,
            "supersedes_event_id":supersedes,"evidence":evidence,
            "approved_by":approved_by,"approved_at":approved_at}
    if sequences and sequences!=set(range(1,len(sequences)+1)):
        raise ValueError("sequence должен быть непрерывным от 1 без пропусков")
    by_sequence={e["sequence"]:e for e in events.values()}
    hash_by_id={}; ordered=[]
    for seq in sorted(by_sequence):
        event=by_sequence[seq]
        for parent_id in event["causal_parent_ids"]+([event["supersedes_event_id"]] if event["supersedes_event_id"] else []):
            if parent_id not in events: raise ValueError(f"{event['event_id']}: неизвестная ссылка {parent_id}")
            if events[parent_id]["sequence"]>=seq: raise ValueError(f"{event['event_id']}: ссылка должна вести к более раннему событию")
        if event["supersedes_event_id"]:
            prior=events[event["supersedes_event_id"]]
            if (prior["subject_type"],prior["subject_id"])!=(event["subject_type"],event["subject_id"]):
                raise ValueError(f"{event['event_id']}: supersedes должен ссылаться на то же subject")
        payload=dict(event)
        payload["previous_event_hash"]=hash_by_id.get(by_sequence[seq-1]["event_id"]) if seq>1 else None
        event_hash=_hash(payload)
        payload["event_hash"]=event_hash
        hash_by_id[event["event_id"]]=event_hash
        ordered.append(payload)
    if not reviewed: missing.append("change_log_reviewed")
    head_hash=ordered[-1]["event_hash"] if ordered else None
    result={"item_id":ITEM_ID,"algorithm_version":VERSION,"project_id":project_id,
        "events":ordered,"event_count":len(ordered),
        "event_type_counts":dict(sorted({k:sum(e["event_type"]==k for e in ordered) for k in EVENT_TYPES}.items())),
        "state_counts":dict(sorted({k:sum(e["state"]==k for e in ordered) for k in STATES}.items())),
        "ledger_head_hash":head_hash,
        "status":"NEEDS_INPUT" if missing else "READY_FOR_APPROVAL",
        "missing_fields":sorted(set(missing)),
        "warnings":["Hash-chain integrity requires comparison with a previously trusted head hash.",
          "Hashes do not authenticate actors or independently verify evidence."],
        "requires_human_approval":True}
    decision=brief.get("decision")
    if decision is not None:
        if not isinstance(decision,dict) or set(decision)-{"status","approved_by","approved_at"}:
            raise ValueError("decision: ожидаются status, approved_by, approved_at")
        state=decision.get("status")
        if state=="APPROVED" and not missing:
            result["status"]="LOCKED"
            result["approval"]={"status":"APPROVED","approved_by":_text(decision.get("approved_by"),"decision.approved_by"),
              "approved_at":_timestamp(decision.get("approved_at"),"decision.approved_at"),"identity_verified":False}
        elif state not in {"APPROVED","PENDING","REJECTED",None}:
            raise ValueError("decision.status: допустимы APPROVED, PENDING, REJECTED")
    result["ledger_sha256"]=_hash(result)
    return result


def main(argv:list[str]|None=None)->int:
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument("input",type=Path); parser.add_argument("--output",type=Path)
    args=parser.parse_args(argv)
    try: result=compile_change_ledger(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError,json.JSONDecodeError,ValueError) as exc: print(f"ERROR: {exc}",file=sys.stderr); return 2
    output=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
    if args.output: args.output.parent.mkdir(parents=True,exist_ok=True); args.output.write_text(output,encoding="utf-8")
    else: sys.stdout.write(output)
    return 0


if __name__=="__main__": raise SystemExit(main())
