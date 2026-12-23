#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEN-PROD-027: compile evidence-backed material approval policies."""
from __future__ import annotations
import argparse, hashlib, json, re, sys
from datetime import datetime
from pathlib import Path
from typing import Any

ITEM_ID="GEN-PROD-027"
VERSION="1.0.0"
CATEGORIES={"source","working","approved","delivery","archive"}
FIELDS={"policy_id","applies_to","owner_id","reviewer_ids","approver_ids","min_approvals",
        "separation_of_duties","required_evidence","required_checks","rejection_requires_reason","evidence"}


def _text(v: Any, field: str) -> str:
    if not isinstance(v,str) or not v.strip(): raise ValueError(f"{field}: требуется непустая строка")
    return v.strip()


def _ids(v: Any, field: str, required: bool=False) -> list[str]:
    if not isinstance(v,list) or any(not isinstance(x,str) or not x.strip() for x in v):
        raise ValueError(f"{field} должен быть списком ID")
    values=[x.strip() for x in v]
    if len(values)!=len(set(values)): raise ValueError(f"{field}: повторные ID")
    if required and not values: raise ValueError(f"{field} не может быть пустым")
    return sorted(values)


def _timestamp(v: Any) -> str:
    raw=_text(v,"decision.approved_at")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})",raw):
        raise ValueError("decision.approved_at: требуется timezone-aware ISO-8601")
    try: parsed=datetime.fromisoformat(raw.replace("Z","+00:00"))
    except ValueError as exc: raise ValueError("decision.approved_at: некорректная дата") from exc
    if parsed.utcoffset() is None: raise ValueError("decision.approved_at: часовой пояс обязателен")
    return raw


def _digest(obj: dict[str,Any]) -> str:
    raw=json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(",",":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def compile_material_approval_rules(brief: dict[str,Any]) -> dict[str,Any]:
    if not isinstance(brief,dict): raise ValueError("Approval Rules Brief должен быть JSON-объектом")
    allowed={"project_id","approval_rules_reviewed","team_member_ids","policies","decision"}
    unknown=sorted(set(brief)-allowed)
    if unknown: raise ValueError(f"неизвестные поля верхнего уровня: {unknown}")
    project_id=_text(brief.get("project_id"),"project_id")
    reviewed=brief.get("approval_rules_reviewed")
    if not isinstance(reviewed,bool): raise ValueError("approval_rules_reviewed должен быть boolean")
    team=set(_ids(brief.get("team_member_ids"),"team_member_ids",required=True))
    raw=brief.get("policies")
    if not isinstance(raw,list): raise ValueError("policies должен быть массивом")
    missing=[]
    if not raw: missing.append("policies")
    policies=[]; seen_ids=set(); seen_categories=set()
    for i,p in enumerate(raw):
        label=f"policies[{i}]"
        if not isinstance(p,dict): raise ValueError(f"{label} должен быть объектом")
        extra=sorted(set(p)-FIELDS)
        if extra: raise ValueError(f"{label}: неизвестные поля {extra}")
        pid=_text(p.get("policy_id"),f"{label}.policy_id")
        if pid in seen_ids: raise ValueError(f"Повторный policy_id: {pid}")
        seen_ids.add(pid)
        category=_text(p.get("applies_to"),f"{label}.applies_to")
        if category not in CATEGORIES: raise ValueError(f"{label}.applies_to: допустимы {sorted(CATEGORIES)}")
        if category in seen_categories: raise ValueError(f"Для категории {category} уже задана политика")
        seen_categories.add(category)
        owner=_text(p.get("owner_id"),f"{label}.owner_id")
        if owner not in team: raise ValueError(f"{pid}: owner_id отсутствует в team roster")
        reviewers=_ids(p.get("reviewer_ids"),f"{label}.reviewer_ids",True)
        approvers=_ids(p.get("approver_ids"),f"{label}.approver_ids",True)
        for member in reviewers+approvers:
            if member not in team: raise ValueError(f"{pid}: неизвестный участник {member}")
        quorum=p.get("min_approvals")
        if isinstance(quorum,bool) or not isinstance(quorum,int) or not 1<=quorum<=len(approvers):
            raise ValueError(f"{pid}.min_approvals должен быть от 1 до числа approvers")
        separation=p.get("separation_of_duties")
        rejection_reason=p.get("rejection_requires_reason")
        if not isinstance(separation,bool) or not isinstance(rejection_reason,bool):
            raise ValueError(f"{pid}: separation_of_duties и rejection_requires_reason должны быть boolean")
        overlap=set(reviewers)&set(approvers)
        if separation and overlap: raise ValueError(f"{pid}: нарушение separation_of_duties для {sorted(overlap)}")
        required_evidence=_ids(p.get("required_evidence"),f"{label}.required_evidence",True)
        required_checks=_ids(p.get("required_checks"),f"{label}.required_checks",True)
        evidence=_ids(p.get("evidence"),f"{label}.evidence")
        if not evidence: missing.append(f"{pid}.evidence")
        policies.append({"policy_id":pid,"applies_to":category,"owner_id":owner,
            "reviewer_ids":reviewers,"approver_ids":approvers,"min_approvals":quorum,
            "separation_of_duties":separation,"required_evidence":required_evidence,
            "required_checks":required_checks,"rejection_requires_reason":rejection_reason,
            "evidence":evidence})
    if not reviewed: missing.append("approval_rules_reviewed")
    policies.sort(key=lambda x:x["policy_id"])
    result={"item_id":ITEM_ID,"algorithm_version":VERSION,"project_id":project_id,
        "policies":policies,"policy_count":len(policies),"category_count":len(seen_categories),
        "reviewer_assignment_count":sum(len(p["reviewer_ids"]) for p in policies),
        "approver_assignment_count":sum(len(p["approver_ids"]) for p in policies),
        "status":"NEEDS_INPUT" if missing else "READY_FOR_APPROVAL",
        "missing_fields":sorted(set(missing)),
        "warnings":["Правила задают требуемый процесс; они не означают, что материал фактически рассмотрен или утверждён."],
        "requires_human_approval":True}
    decision=brief.get("decision")
    if decision is not None:
        if not isinstance(decision,dict) or set(decision)-{"status","approved_by","approved_at"}:
            raise ValueError("decision: ожидаются status, approved_by, approved_at")
        state=decision.get("status")
        if state=="APPROVED" and not missing:
            result["status"]="LOCKED"
            result["approval"]={"status":"APPROVED","approved_by":_text(decision.get("approved_by"),"decision.approved_by"),
                "approved_at":_timestamp(decision.get("approved_at")),"identity_verified":False}
        elif state not in {"APPROVED","PENDING","REJECTED",None}:
            raise ValueError("decision.status: допустимы APPROVED, PENDING, REJECTED")
    result["approval_rules_sha256"]=_digest(result)
    return result


def main(argv: list[str]|None=None) -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args(argv)
    try: result=compile_material_approval_rules(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError,json.JSONDecodeError,ValueError) as exc:
        print(f"ERROR: {exc}",file=sys.stderr); return 2
    output=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
    if args.output: args.output.parent.mkdir(parents=True,exist_ok=True); args.output.write_text(output,encoding="utf-8")
    else: sys.stdout.write(output)
    return 0


if __name__=="__main__": raise SystemExit(main())
