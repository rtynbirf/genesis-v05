#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEN-PROD-004: define and validate the intended viewer age group."""
from __future__ import annotations
import argparse, json, sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

ITEM_ID="GEN-PROD-004"
VERSION="1.0.0"
@dataclass
class AgeDecision:
    item_id:str
    algorithm_version:str
    status:str
    minimum_age:int|None
    maximum_age:int|None
    age_label:str|None
    age_rationale:str|None
    content_suitability_review:dict[str,Any]
    confidence:float
    reasons:list[str]
    warnings:list[str]
    required_followups:list[str]
    requires_human_approval:bool=True
    decision:dict[str,Any]|None=None

def classify(brief:dict[str,Any])->AgeDecision:
    if not isinstance(brief,dict): raise ValueError("brief должен быть JSON-объектом")
    raw=brief.get("age_group")
    if raw is not None and not isinstance(raw,dict): raise ValueError("age_group должен быть объектом")
    raw=raw or {}
    lo,hi=raw.get("minimum_age"),raw.get("maximum_age")
    for name,value in (("minimum_age",lo),("maximum_age",hi)):
        if value is not None and (isinstance(value,bool) or not isinstance(value,int) or value<0 or value>120):
            raise ValueError(f"{name} должен быть целым числом от 0 до 120")
    if lo is not None and hi is not None and lo>hi: raise ValueError("minimum_age не может превышать maximum_age")
    label=raw.get("label")
    rationale=raw.get("rationale")
    for name,value in (("label",label),("rationale",rationale)):
        if value is not None and (not isinstance(value,str) or not value.strip()): raise ValueError(f"{name} должен быть непустой строкой")
    review=brief.get("content_suitability_review",{})
    if not isinstance(review,dict): raise ValueError("content_suitability_review должен быть объектом")
    dimensions=("violence","fear","language","sexual_content","substances","dangerous_imitation","complexity","accessibility")
    clean={}
    allowed={"NOT_ASSESSED","NONE","LOW","MODERATE","HIGH","NOT_APPLICABLE"}
    for key in dimensions:
        value=review.get(key,"NOT_ASSESSED")
        if not isinstance(value, str) or value not in allowed: raise ValueError(f"Недопустимое значение {key}: {value}")
        clean[key]=value
    follow=[]; warnings=[]; reasons=[]
    if lo is None or hi is None: follow.append("Указать нижнюю и верхнюю границы возрастной группы.")
    if not label: follow.append("Задать понятную возрастную маркировку/название группы.")
    if not rationale: follow.append("Обосновать возрастную группу с учётом аудитории и содержания.")
    unassessed=[k for k,v in clean.items() if v=="NOT_ASSESSED"]
    if unassessed: follow.append("Завершить проверку уместности содержания: "+", ".join(unassessed)+".")
    if lo is not None and hi is not None: reasons.append("Возрастной диапазон задан явно; автоматическая система не назначает возраст по жанру или платформе.")
    if any(v in {"MODERATE","HIGH"} for v in clean.values()):
        warnings.append("Обнаружены содержательные факторы, требующие отдельной экспертной оценки возрастной уместности.")
    status="NEEDS_INPUT" if follow else ("NEEDS_REVIEW" if warnings else "READY_FOR_APPROVAL")
    approval=brief.get("decision")
    approved=(isinstance(approval,dict) and approval.get("status")=="APPROVED" and isinstance(approval.get("approved_by"),str) and approval["approved_by"].strip() and isinstance(approval.get("approved_at"),str) and approval["approved_at"].strip())
    if approved and status=="READY_FOR_APPROVAL": status="LOCKED"
    elif approved: warnings.append("Утверждение не принято: остаются вопросы или предупреждения.")
    return AgeDecision(ITEM_ID,VERSION,status,lo,hi,label.strip() if label else None,rationale.strip() if rationale else None,clean,1.0 if lo is not None and hi is not None and rationale else 0.0,reasons,warnings,follow,True,approval if status=="LOCKED" else None)

def main()->int:
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("brief",type=Path);p.add_argument("--output",type=Path);a=p.parse_args()
    try:
        result=json.dumps(asdict(classify(json.loads(a.brief.read_text(encoding="utf-8")))),ensure_ascii=False,indent=2)+"\n"
        if a.output:a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(result,encoding="utf-8")
        else:print(result,end="")
        return 0 if json.loads(result)["status"] in {"READY_FOR_APPROVAL","LOCKED"} else 2
    except Exception as e: print(f"ERROR: {e}",file=sys.stderr);return 1
if __name__=="__main__": raise SystemExit(main())
