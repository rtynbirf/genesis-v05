#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEN-PROD-030: compile project completion criteria and final acceptance evidence."""
from __future__ import annotations
import argparse, hashlib, json, re, sys
from datetime import datetime
from pathlib import Path
from typing import Any

ITEM_ID="GEN-PROD-030"
VERSION="1.0.0"
EVALUATION_RESULTS={"PASS","FAIL","BLOCKED","NOT_ASSESSED","WAIVED"}
DELIVERABLE_FIELDS={"deliverable_id","name","required","owner_id","evidence"}
CRITERION_FIELDS={"criterion_id","deliverable_id","statement","verification_method","mandatory","evidence_required","evidence"}
EVALUATION_FIELDS={"evaluation_id","criterion_id","result","reviewer_id","assessed_at","evidence","notes",
                   "waived_by","waived_at","waiver_reason"}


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


def _digest(obj:dict[str,Any])->str:
    raw=json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(",",":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def compile_acceptance_manifest(brief:dict[str,Any])->dict[str,Any]:
    if not isinstance(brief,dict): raise ValueError("Acceptance Brief должен быть JSON-объектом")
    allowed={"project_id","acceptance_reviewed","team_member_ids","deliverables","criteria","evaluations","final_acceptance","decision"}
    extra=sorted(set(brief)-allowed)
    if extra: raise ValueError(f"неизвестные поля верхнего уровня: {extra}")
    project_id=_text(brief.get("project_id"),"project_id")
    reviewed=brief.get("acceptance_reviewed")
    if not isinstance(reviewed,bool): raise ValueError("acceptance_reviewed должен быть boolean")
    team=set(_ids(brief.get("team_member_ids"),"team_member_ids"))
    raw_d=brief.get("deliverables"); raw_c=brief.get("criteria"); raw_e=brief.get("evaluations",[])
    if not isinstance(raw_d,list) or not isinstance(raw_c,list) or not isinstance(raw_e,list):
        raise ValueError("deliverables, criteria и evaluations должны быть массивами")
    missing=[]
    if not raw_d: missing.append("deliverables")
    if not raw_c: missing.append("criteria")
    deliverables={}
    for i,d in enumerate(raw_d):
        label=f"deliverables[{i}]"
        if not isinstance(d,dict): raise ValueError(f"{label} должен быть объектом")
        extra=sorted(set(d)-DELIVERABLE_FIELDS)
        if extra: raise ValueError(f"{label}: неизвестные поля {extra}")
        did=_text(d.get("deliverable_id"),f"{label}.deliverable_id")
        if did in deliverables: raise ValueError(f"Повторный deliverable_id: {did}")
        required=d.get("required")
        if not isinstance(required,bool): raise ValueError(f"{did}.required должен быть boolean")
        owner=_text(d.get("owner_id"),f"{label}.owner_id")
        if owner not in team: raise ValueError(f"{did}: owner отсутствует в team roster")
        evidence=_ids(d.get("evidence",[]),f"{label}.evidence")
        if required and not evidence: missing.append(f"{did}.evidence")
        deliverables[did]={"deliverable_id":did,"name":_text(d.get("name"),f"{label}.name"),
            "required":required,"owner_id":owner,"evidence":evidence}
    criteria={}
    for i,c in enumerate(raw_c):
        label=f"criteria[{i}]"
        if not isinstance(c,dict): raise ValueError(f"{label} должен быть объектом")
        extra=sorted(set(c)-CRITERION_FIELDS)
        if extra: raise ValueError(f"{label}: неизвестные поля {extra}")
        cid=_text(c.get("criterion_id"),f"{label}.criterion_id")
        if cid in criteria: raise ValueError(f"Повторный criterion_id: {cid}")
        did=_text(c.get("deliverable_id"),f"{label}.deliverable_id")
        if did not in deliverables: raise ValueError(f"{cid}: неизвестный deliverable_id {did}")
        mandatory=c.get("mandatory"); evidence_required=c.get("evidence_required")
        if not isinstance(mandatory,bool) or not isinstance(evidence_required,bool):
            raise ValueError(f"{cid}: mandatory/evidence_required должны быть boolean")
        evidence=_ids(c.get("evidence",[]),f"{label}.evidence")
        if not evidence: missing.append(f"{cid}.evidence")
        criteria[cid]={"criterion_id":cid,"deliverable_id":did,
            "statement":_text(c.get("statement"),f"{label}.statement"),
            "verification_method":_text(c.get("verification_method"),f"{label}.verification_method"),
            "mandatory":mandatory,"evidence_required":evidence_required,"evidence":evidence}
    for did in deliverables:
        if not any(c["deliverable_id"]==did for c in criteria.values()):
            missing.append(f"{did}.criteria")

    evaluations={}
    assessed_criteria=set()
    for i,e in enumerate(raw_e):
        label=f"evaluations[{i}]"
        if not isinstance(e,dict): raise ValueError(f"{label} должен быть объектом")
        extra=sorted(set(e)-EVALUATION_FIELDS)
        if extra: raise ValueError(f"{label}: неизвестные поля {extra}")
        eid=_text(e.get("evaluation_id"),f"{label}.evaluation_id")
        if eid in evaluations: raise ValueError(f"Повторный evaluation_id: {eid}")
        cid=_text(e.get("criterion_id"),f"{label}.criterion_id")
        if cid not in criteria: raise ValueError(f"{eid}: неизвестный criterion_id {cid}")
        if cid in assessed_criteria: raise ValueError(f"{cid}: допускается одна актуальная оценка")
        assessed_criteria.add(cid)
        result=_text(e.get("result"),f"{label}.result")
        if result not in EVALUATION_RESULTS: raise ValueError(f"{eid}: неизвестный result")
        reviewer=_text(e.get("reviewer_id"),f"{label}.reviewer_id")
        if reviewer not in team: raise ValueError(f"{eid}: reviewer отсутствует в team roster")
        assessed_at=_timestamp(e.get("assessed_at"),f"{label}.assessed_at")
        evidence=_ids(e.get("evidence",[]),f"{label}.evidence")
        notes=e.get("notes","")
        if not isinstance(notes,str): raise ValueError(f"{eid}.notes должен быть строкой")
        waived_by=e.get("waived_by"); waived_at=e.get("waived_at"); waiver_reason=e.get("waiver_reason")
        if result=="PASS" and criteria[cid]["evidence_required"] and not evidence:
            missing.append(f"{eid}.evidence")
        if result=="BLOCKED" and not notes.strip(): missing.append(f"{eid}.notes")
        if result=="WAIVED":
            waived_by=_text(waived_by,f"{label}.waived_by")
            if waived_by not in team: raise ValueError(f"{eid}: waived_by отсутствует в team roster")
            waived_at=_timestamp(waived_at,f"{label}.waived_at")
            waiver_reason=_text(waiver_reason,f"{label}.waiver_reason")
            if not evidence: missing.append(f"{eid}.evidence")
        elif any(x not in (None,"") for x in (waived_by,waived_at,waiver_reason)):
            raise ValueError(f"{eid}: waiver fields допустимы только для WAIVED")
        evaluations[eid]={"evaluation_id":eid,"criterion_id":cid,"result":result,
            "reviewer_id":reviewer,"assessed_at":assessed_at,"evidence":evidence,
            "notes":notes.strip(),"waived_by":waived_by,"waived_at":waived_at,"waiver_reason":waiver_reason}

    by_criterion={e["criterion_id"]:e for e in evaluations.values()}
    mandatory=[c for c in criteria.values() if c["mandatory"]]
    missing_evaluations=[c["criterion_id"] for c in mandatory if c["criterion_id"] not in by_criterion]
    if not evaluations: completion="NOT_ASSESSED"
    elif any(by_criterion.get(c["criterion_id"],{}).get("result")=="BLOCKED" for c in mandatory): completion="BLOCKED"
    elif any(by_criterion.get(c["criterion_id"],{}).get("result")=="FAIL" for c in mandatory): completion="FAILED"
    elif missing_evaluations or any(by_criterion.get(c["criterion_id"],{}).get("result") not in {"PASS","WAIVED"} for c in mandatory): completion="INCOMPLETE"
    else: completion="READY_FOR_ACCEPTANCE"
    if missing_evaluations: missing.extend(f"{cid}.evaluation" for cid in missing_evaluations)
    if not reviewed: missing.append("acceptance_reviewed")

    final=brief.get("final_acceptance")
    acceptance_status="PENDING"
    final_record=None
    if final is not None:
        if not isinstance(final,dict) or set(final)-{"status","accepted_by","accepted_at","evidence","notes"}:
            raise ValueError("final_acceptance: неизвестные поля")
        state=_text(final.get("status"),"final_acceptance.status")
        if state not in {"ACCEPTED","REJECTED","PENDING"}: raise ValueError("final_acceptance.status: допустимы ACCEPTED, REJECTED, PENDING")
        final_evidence=_ids(final.get("evidence",[]),"final_acceptance.evidence")
        notes=final.get("notes","")
        if not isinstance(notes,str): raise ValueError("final_acceptance.notes должен быть строкой")
        if state=="ACCEPTED":
            if completion!="READY_FOR_ACCEPTANCE": raise ValueError("Финальная приёмка невозможна: обязательные критерии не пройдены")
            if not final_evidence: raise ValueError("ACCEPTED требует evidence")
            accepted_by=_text(final.get("accepted_by"),"final_acceptance.accepted_by")
            if accepted_by not in team: raise ValueError("accepted_by отсутствует в team roster")
            accepted_at=_timestamp(final.get("accepted_at"),"final_acceptance.accepted_at")
            acceptance_status="ACCEPTED"
            final_record={"status":state,"accepted_by":accepted_by,"accepted_at":accepted_at,"evidence":final_evidence,"notes":notes.strip()}
        elif state=="REJECTED":
            if not notes.strip() or not final_evidence: raise ValueError("REJECTED требует notes и evidence")
            acceptance_status="REJECTED"
            final_record={"status":state,"accepted_by":None,"accepted_at":None,"evidence":final_evidence,"notes":notes.strip()}
        else:
            final_record={"status":"PENDING","evidence":final_evidence,"notes":notes.strip()}

    result={"item_id":ITEM_ID,"algorithm_version":VERSION,"project_id":project_id,
        "deliverables":[deliverables[k] for k in sorted(deliverables)],
        "criteria":[criteria[k] for k in sorted(criteria)],
        "evaluations":[evaluations[k] for k in sorted(evaluations)],
        "final_acceptance":final_record,
        "deliverable_count":len(deliverables),"criterion_count":len(criteria),"evaluation_count":len(evaluations),
        "mandatory_criterion_count":len(mandatory),"missing_evaluations":sorted(missing_evaluations),
        "completion_state":completion,"acceptance_status":acceptance_status,
        "status":"NEEDS_INPUT" if missing else "READY_FOR_APPROVAL",
        "missing_fields":sorted(set(missing)),
        "warnings":["Framework approval, quality gate PASS and final acceptance are separate states.",
            "Evidence and signatory authority are recorded but not independently verified."],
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
    result["acceptance_manifest_sha256"]=_digest(result)
    return result


def main(argv:list[str]|None=None)->int:
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument("input",type=Path); parser.add_argument("--output",type=Path)
    args=parser.parse_args(argv)
    try: result=compile_acceptance_manifest(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError,json.JSONDecodeError,ValueError) as exc: print(f"ERROR: {exc}",file=sys.stderr); return 2
    output=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
    if args.output: args.output.parent.mkdir(parents=True,exist_ok=True); args.output.write_text(output,encoding="utf-8")
    else: sys.stdout.write(output)
    return 0


if __name__=="__main__": raise SystemExit(main())
