#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEN-PROD-028: compile a quality plan and evidence-backed gate assessments."""
from __future__ import annotations
import argparse, hashlib, json, re, sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any

ITEM_ID="GEN-PROD-028"
VERSION="1.0.0"
DOMAINS={"technical","visual","audio","narrative","accessibility","localization","delivery","security","legal","other"}
SEVERITIES={"blocker","major","minor","info"}
RESULTS={"PASS","FAIL","BLOCKED","NOT_RUN"}
FAILURE_ACTIONS={"BLOCK","REWORK","ESCALATE","WAIVER_REQUIRES_APPROVAL"}
CRITERION_FIELDS={"criterion_id","domain","description","verification_method","acceptance_condition","severity","owner_id","mandatory","evidence_required","evidence"}
GATE_FIELDS={"gate_id","name","applies_to","criterion_ids","owner_id","min_passed","failure_action","evidence"}
ASSESSMENT_FIELDS={"assessment_id","gate_id","criterion_id","result","reviewer_id","assessed_at","evidence","notes"}


def _text(v:Any,f:str)->str:
    if not isinstance(v,str) or not v.strip(): raise ValueError(f"{f}: требуется непустая строка")
    return v.strip()


def _ids(v:Any,f:str,required:bool=False)->list[str]:
    if not isinstance(v,list) or any(not isinstance(x,str) or not x.strip() for x in v):
        raise ValueError(f"{f} должен быть списком ID")
    out=[x.strip() for x in v]
    if len(out)!=len(set(out)): raise ValueError(f"{f}: повторные ID")
    if required and not out: raise ValueError(f"{f} не может быть пустым")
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


def compile_quality_system(brief:dict[str,Any])->dict[str,Any]:
    if not isinstance(brief,dict): raise ValueError("Quality Brief должен быть JSON-объектом")
    allowed={"project_id","quality_system_reviewed","team_member_ids","criteria","gates","assessments","decision"}
    extra=sorted(set(brief)-allowed)
    if extra: raise ValueError(f"неизвестные поля верхнего уровня: {extra}")
    project_id=_text(brief.get("project_id"),"project_id")
    reviewed=brief.get("quality_system_reviewed")
    if not isinstance(reviewed,bool): raise ValueError("quality_system_reviewed должен быть boolean")
    team=set(_ids(brief.get("team_member_ids"),"team_member_ids",True))
    missing=[]
    raw_criteria=brief.get("criteria")
    raw_gates=brief.get("gates")
    raw_assessments=brief.get("assessments",[])
    if not isinstance(raw_criteria,list) or not isinstance(raw_gates,list) or not isinstance(raw_assessments,list):
        raise ValueError("criteria, gates и assessments должны быть массивами")
    if not raw_criteria: missing.append("criteria")
    if not raw_gates: missing.append("gates")
    criteria={}
    for i,c in enumerate(raw_criteria):
        label=f"criteria[{i}]"
        if not isinstance(c,dict): raise ValueError(f"{label} должен быть объектом")
        extra=sorted(set(c)-CRITERION_FIELDS)
        if extra: raise ValueError(f"{label}: неизвестные поля {extra}")
        cid=_text(c.get("criterion_id"),f"{label}.criterion_id")
        if cid in criteria: raise ValueError(f"Повторный criterion_id: {cid}")
        domain=_text(c.get("domain"),f"{label}.domain")
        if domain not in DOMAINS: raise ValueError(f"{cid}: неизвестный domain")
        severity=_text(c.get("severity"),f"{label}.severity")
        if severity not in SEVERITIES: raise ValueError(f"{cid}: неизвестный severity")
        owner=_text(c.get("owner_id"),f"{label}.owner_id")
        if owner not in team: raise ValueError(f"{cid}: owner отсутствует в team roster")
        mandatory=c.get("mandatory"); evidence_required=c.get("evidence_required")
        if not isinstance(mandatory,bool) or not isinstance(evidence_required,bool):
            raise ValueError(f"{cid}: mandatory и evidence_required должны быть boolean")
        evidence=_ids(c.get("evidence",[]),f"{label}.evidence")
        if not evidence: missing.append(f"{cid}.evidence")
        criteria[cid]={"criterion_id":cid,"domain":domain,"description":_text(c.get("description"),f"{label}.description"),
            "verification_method":_text(c.get("verification_method"),f"{label}.verification_method"),
            "acceptance_condition":_text(c.get("acceptance_condition"),f"{label}.acceptance_condition"),
            "severity":severity,"owner_id":owner,"mandatory":mandatory,
            "evidence_required":evidence_required,"evidence":evidence}
    gates={}; gate_criteria=set()
    for i,g in enumerate(raw_gates):
        label=f"gates[{i}]"
        if not isinstance(g,dict): raise ValueError(f"{label} должен быть объектом")
        extra=sorted(set(g)-GATE_FIELDS)
        if extra: raise ValueError(f"{label}: неизвестные поля {extra}")
        gid=_text(g.get("gate_id"),f"{label}.gate_id")
        if gid in gates: raise ValueError(f"Повторный gate_id: {gid}")
        refs=_ids(g.get("criterion_ids"),f"{label}.criterion_ids",True)
        for cid in refs:
            if cid not in criteria:
                if criteria: raise ValueError(f"{gid}: неизвестный criterion {cid}")
                continue
            gate_criteria.add(cid)
        owner=_text(g.get("owner_id"),f"{label}.owner_id")
        if owner not in team: raise ValueError(f"{gid}: owner отсутствует в team roster")
        minimum=g.get("min_passed")
        if isinstance(minimum,bool) or not isinstance(minimum,int) or not 1<=minimum<=len(refs):
            raise ValueError(f"{gid}.min_passed должен быть от 1 до количества критериев")
        action=_text(g.get("failure_action"),f"{label}.failure_action")
        if action not in FAILURE_ACTIONS: raise ValueError(f"{gid}: неизвестный failure_action")
        evidence=_ids(g.get("evidence",[]),f"{label}.evidence")
        if not evidence: missing.append(f"{gid}.evidence")
        gates[gid]={"gate_id":gid,"name":_text(g.get("name"),f"{label}.name"),
            "applies_to":_text(g.get("applies_to"),f"{label}.applies_to"),
            "criterion_ids":refs,"owner_id":owner,"min_passed":minimum,
            "failure_action":action,"evidence":evidence}
    if criteria and gate_criteria != set(criteria):
        unassigned=sorted(set(criteria)-gate_criteria)
        if unassigned: missing.extend(f"{cid}.gate_assignment" for cid in unassigned)

    assessments={}; assessment_pairs=set()
    for i,a in enumerate(raw_assessments):
        label=f"assessments[{i}]"
        if not isinstance(a,dict): raise ValueError(f"{label} должен быть объектом")
        extra=sorted(set(a)-ASSESSMENT_FIELDS)
        if extra: raise ValueError(f"{label}: неизвестные поля {extra}")
        aid=_text(a.get("assessment_id"),f"{label}.assessment_id")
        if aid in assessments: raise ValueError(f"Повторный assessment_id: {aid}")
        gid=_text(a.get("gate_id"),f"{label}.gate_id")
        cid=_text(a.get("criterion_id"),f"{label}.criterion_id")
        if gid not in gates: raise ValueError(f"{aid}: неизвестный gate_id {gid}")
        if cid not in criteria or cid not in gates[gid]["criterion_ids"]:
            raise ValueError(f"{aid}: criterion не принадлежит указанному gate")
        if (gid,cid) in assessment_pairs: raise ValueError(f"{gid}/{cid}: допускается один текущий assessment")
        assessment_pairs.add((gid,cid))
        result=_text(a.get("result"),f"{label}.result")
        if result not in RESULTS: raise ValueError(f"{aid}: неизвестный result")
        reviewer=_text(a.get("reviewer_id"),f"{label}.reviewer_id")
        if reviewer not in team: raise ValueError(f"{aid}: reviewer отсутствует в team roster")
        assessed_at=_timestamp(a.get("assessed_at"),f"{label}.assessed_at")
        evidence=_ids(a.get("evidence",[]),f"{label}.evidence")
        notes=a.get("notes","")
        if not isinstance(notes,str): raise ValueError(f"{aid}.notes должен быть строкой")
        if result in {"PASS","FAIL"} and criteria[cid]["evidence_required"] and not evidence:
            missing.append(f"{aid}.evidence")
        if result=="BLOCKED" and not notes.strip(): missing.append(f"{aid}.notes")
        assessments[aid]={"assessment_id":aid,"gate_id":gid,"criterion_id":cid,"result":result,
            "reviewer_id":reviewer,"assessed_at":assessed_at,"evidence":evidence,"notes":notes.strip()}

    gate_outputs=[]
    for gid,g in sorted(gates.items()):
        records={a["criterion_id"]:a for a in assessments.values() if a["gate_id"]==gid}
        mandatory=[cid for cid in g["criterion_ids"] if cid in criteria and criteria[cid]["mandatory"]]
        passed=sum(records.get(cid,{}).get("result")=="PASS" for cid in g["criterion_ids"])
        if not records: state="NOT_ASSESSED"
        elif any(records.get(cid,{}).get("result")=="BLOCKED" for cid in mandatory): state="BLOCKED"
        elif any(records.get(cid,{}).get("result")=="FAIL" for cid in mandatory): state="FAIL"
        elif any(records.get(cid,{}).get("result")!="PASS" for cid in mandatory): state="INCOMPLETE"
        elif passed<g["min_passed"]: state="INCOMPLETE"
        else: state="PASS"
        gate_outputs.append({**g,"execution_state":state,"passed_count":passed,
            "assessment_count":len(records),"missing_assessments":sorted(set(g["criterion_ids"])-set(records))})
    if not reviewed: missing.append("quality_system_reviewed")
    result={"item_id":ITEM_ID,"algorithm_version":VERSION,"project_id":project_id,
        "criteria":[criteria[k] for k in sorted(criteria)],"gates":gate_outputs,
        "assessments":[assessments[k] for k in sorted(assessments)],
        "criterion_count":len(criteria),"gate_count":len(gates),"assessment_count":len(assessments),
        "gate_state_counts":dict(sorted(Counter(g["execution_state"] for g in gate_outputs).items())),
        "status":"NEEDS_INPUT" if missing else "READY_FOR_APPROVAL",
        "missing_fields":sorted(set(missing)),
        "warnings":["READY_FOR_APPROVAL describes the quality system plan; it does not mean any quality gate passed.",
                    "Assessment evidence is recorded but not independently verified."],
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
    result["quality_system_sha256"]=_digest(result)
    return result


def main(argv:list[str]|None=None)->int:
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument("input",type=Path); parser.add_argument("--output",type=Path)
    args=parser.parse_args(argv)
    try: result=compile_quality_system(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError,json.JSONDecodeError,ValueError) as exc: print(f"ERROR: {exc}",file=sys.stderr); return 2
    output=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
    if args.output: args.output.parent.mkdir(parents=True,exist_ok=True); args.output.write_text(output,encoding="utf-8")
    else: sys.stdout.write(output)
    return 0


if __name__=="__main__": raise SystemExit(main())
