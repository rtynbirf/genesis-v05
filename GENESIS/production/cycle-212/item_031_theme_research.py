#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEN-PROD-031: compile a traceable research dossier for a creative work's theme."""
from __future__ import annotations
import argparse, hashlib, json, re, sys
from datetime import datetime
from pathlib import Path
from typing import Any

ITEM_ID="GEN-PROD-031"
VERSION="1.0.0"
QUESTION_PRIORITIES={"critical","high","medium","low"}
QUESTION_STATES={"open","in_progress","answered","deferred"}
SOURCE_TYPES={"book","paper","report","article","archive","interview","dataset","website","film","artwork","other"}
ACCESS_STATES={"available","restricted","unavailable","not_checked"}
FINDING_TYPES={"fact","interpretation","hypothesis","opinion","unknown"}
CONFIDENCE={"high","medium","low","unrated"}
QUESTION_FIELDS={"question_id","question","priority","status","owner_id"}
SOURCE_FIELDS={"source_id","title","creator","publisher","publication_date","source_type","url","accessed_at","access_status","reliability_assessment","notes"}
FINDING_FIELDS={"finding_id","question_id","statement","source_ids","finding_type","confidence","limitations"}


def _text(v:Any, field:str)->str:
    if not isinstance(v,str) or not v.strip(): raise ValueError(f"{field}: требуется непустая строка")
    return v.strip()


def _list(v:Any, field:str)->list[str]:
    if not isinstance(v,list) or any(not isinstance(x,str) or not x.strip() for x in v):
        raise ValueError(f"{field} должен быть массивом непустых строк")
    out=[x.strip() for x in v]
    if len(out)!=len(set(out)): raise ValueError(f"{field}: повторные значения")
    return out


def _timestamp(v:Any, field:str)->str:
    raw=_text(v,field)
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})",raw):
        raise ValueError(f"{field}: требуется timezone-aware ISO-8601")
    try: parsed=datetime.fromisoformat(raw.replace("Z","+00:00"))
    except ValueError as exc: raise ValueError(f"{field}: некорректная дата") from exc
    if parsed.utcoffset() is None: raise ValueError(f"{field}: часовой пояс обязателен")
    return raw


def _digest(obj:dict[str,Any])->str:
    raw=json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(",",":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def compile_theme_research(brief:dict[str,Any])->dict[str,Any]:
    if not isinstance(brief,dict): raise ValueError("Theme Research Brief должен быть JSON-объектом")
    allowed={"project_id","topic","research_brief_reviewed","team_member_ids","research_questions","scope","sources","findings","synthesis","decision"}
    extra=sorted(set(brief)-allowed)
    if extra: raise ValueError(f"неизвестные поля верхнего уровня: {extra}")
    project_id=_text(brief.get("project_id"),"project_id")
    topic=_text(brief.get("topic"),"topic")
    reviewed=brief.get("research_brief_reviewed")
    if not isinstance(reviewed,bool): raise ValueError("research_brief_reviewed должен быть boolean")
    team=set(_list(brief.get("team_member_ids"),"team_member_ids"))
    raw_q,raw_s,raw_f=brief.get("research_questions"),brief.get("sources"),brief.get("findings")
    if not all(isinstance(x,list) for x in (raw_q,raw_s,raw_f)):
        raise ValueError("research_questions, sources и findings должны быть массивами")
    missing=[]
    for key,items in (("research_questions",raw_q),("sources",raw_s),("findings",raw_f)):
        if not items: missing.append(key)
    scope=brief.get("scope")
    if not isinstance(scope,dict) or set(scope)-{"included","excluded","time_period","geography","languages"}:
        raise ValueError("scope должен содержать included, excluded, time_period, geography, languages")
    normalized_scope={k:_list(scope.get(k),f"scope.{k}") for k in ("included","excluded","languages")}
    for k in ("time_period","geography"):
        v=scope.get(k)
        if v is not None and not isinstance(v,str): raise ValueError(f"scope.{k} должен быть строкой или null")
        normalized_scope[k]=v.strip() if isinstance(v,str) else None
    if not normalized_scope["included"]: missing.append("scope.included")

    questions={}
    for i,q in enumerate(raw_q):
        label=f"research_questions[{i}]"
        if not isinstance(q,dict): raise ValueError(f"{label} должен быть объектом")
        if set(q)-QUESTION_FIELDS: raise ValueError(f"{label}: неизвестные поля {sorted(set(q)-QUESTION_FIELDS)}")
        qid=_text(q.get("question_id"),f"{label}.question_id")
        if qid in questions: raise ValueError(f"Повторный question_id: {qid}")
        priority=_text(q.get("priority"),f"{label}.priority")
        state=_text(q.get("status"),f"{label}.status")
        if priority not in QUESTION_PRIORITIES or state not in QUESTION_STATES: raise ValueError(f"{qid}: некорректные priority/status")
        owner=_text(q.get("owner_id"),f"{label}.owner_id")
        if owner not in team: raise ValueError(f"{qid}: owner отсутствует в team roster")
        questions[qid]={"question_id":qid,"question":_text(q.get("question"),f"{label}.question"),"priority":priority,"status":state,"owner_id":owner}

    sources={}
    for i,s in enumerate(raw_s):
        label=f"sources[{i}]"
        if not isinstance(s,dict): raise ValueError(f"{label} должен быть объектом")
        if set(s)-SOURCE_FIELDS: raise ValueError(f"{label}: неизвестные поля {sorted(set(s)-SOURCE_FIELDS)}")
        sid=_text(s.get("source_id"),f"{label}.source_id")
        if sid in sources: raise ValueError(f"Повторный source_id: {sid}")
        stype=_text(s.get("source_type"),f"{label}.source_type")
        access=_text(s.get("access_status"),f"{label}.access_status")
        if stype not in SOURCE_TYPES or access not in ACCESS_STATES: raise ValueError(f"{sid}: некорректные source_type/access_status")
        accessed=s.get("accessed_at")
        if accessed is not None: accessed=_timestamp(accessed,f"{label}.accessed_at")
        url=s.get("url")
        if url is not None:
            url=_text(url,f"{label}.url")
            if not re.match(r"^https?://",url,re.I): raise ValueError(f"{sid}.url должен быть HTTP(S) URL")
        creator=s.get("creator"); publisher=s.get("publisher"); pubdate=s.get("publication_date"); notes=s.get("notes","")
        if any(v is not None and not isinstance(v,str) for v in (creator,publisher,pubdate)) or not isinstance(notes,str):
            raise ValueError(f"{sid}: библиографические поля должны быть строками")
        sources[sid]={"source_id":sid,"title":_text(s.get("title"),f"{label}.title"),
          "creator":creator,"publisher":publisher,"publication_date":pubdate,"source_type":stype,
          "url":url,"accessed_at":accessed,"access_status":access,
          "reliability_assessment":_text(s.get("reliability_assessment"),f"{label}.reliability_assessment"),"notes":notes}

    findings={}
    for i,f in enumerate(raw_f):
        label=f"findings[{i}]"
        if not isinstance(f,dict): raise ValueError(f"{label} должен быть объектом")
        if set(f)-FINDING_FIELDS: raise ValueError(f"{label}: неизвестные поля {sorted(set(f)-FINDING_FIELDS)}")
        fid=_text(f.get("finding_id"),f"{label}.finding_id")
        if fid in findings: raise ValueError(f"Повторный finding_id: {fid}")
        qid=_text(f.get("question_id"),f"{label}.question_id")
        if qid not in questions:
            if not raw_q: missing.append(f"{fid}.question_id:research_questions_empty")
            else: raise ValueError(f"{fid}: неизвестный question_id")
        source_ids=_list(f.get("source_ids"),f"{label}.source_ids")
        if not source_ids: raise ValueError(f"{fid}: требуется хотя бы один source_id")
        for sid in source_ids:
            if sid not in sources:
                if not raw_s: missing.append(f"{fid}.source_id:{sid}:sources_empty")
                else: raise ValueError(f"{fid}: неизвестный source_id {sid}")
            elif sources[sid]["access_status"]=="unavailable": raise ValueError(f"{fid}: unavailable source {sid} не может подтверждать finding")
        kind=_text(f.get("finding_type"),f"{label}.finding_type")
        confidence=_text(f.get("confidence"),f"{label}.confidence")
        if kind not in FINDING_TYPES or confidence not in CONFIDENCE: raise ValueError(f"{fid}: некорректные type/confidence")
        limitations=_list(f.get("limitations"),f"{label}.limitations")
        if not limitations: missing.append(f"{fid}.limitations")
        findings[fid]={"finding_id":fid,"question_id":qid,"statement":_text(f.get("statement"),f"{label}.statement"),
          "source_ids":sorted(source_ids),"finding_type":kind,"confidence":confidence,"limitations":limitations}

    synthesis=brief.get("synthesis")
    allowed_syn={"themes","contradictions","knowledge_gaps","next_questions"}
    if not isinstance(synthesis,dict) or set(synthesis)!=allowed_syn: raise ValueError("synthesis должен содержать themes, contradictions, knowledge_gaps, next_questions")
    themes=synthesis["themes"]; contradictions=synthesis["contradictions"]
    if not isinstance(themes,list) or not isinstance(contradictions,list): raise ValueError("themes и contradictions должны быть массивами")
    normalized_themes=[]
    for i,t in enumerate(themes):
        if not isinstance(t,dict) or set(t)!={"theme_id","label","finding_ids"}: raise ValueError(f"themes[{i}]: неверная структура")
        ids=_list(t["finding_ids"],f"themes[{i}].finding_ids")
        if not ids or (raw_f and any(fid not in findings for fid in ids)):
            if not raw_f and ids: missing.append(f"themes[{i}]:findings_empty")
            else: raise ValueError("Тема должна ссылаться на существующие findings")
        normalized_themes.append({"theme_id":_text(t["theme_id"],"theme_id"),"label":_text(t["label"],"theme.label"),"finding_ids":sorted(ids)})
    if len({x["theme_id"] for x in normalized_themes})!=len(normalized_themes): raise ValueError("Повторный theme_id")
    normalized_contradictions=[]
    for i,c in enumerate(contradictions):
        if not isinstance(c,dict) or set(c)!={"contradiction_id","description","finding_ids","resolution_status"}: raise ValueError(f"contradictions[{i}]: неверная структура")
        ids=_list(c["finding_ids"],f"contradictions[{i}].finding_ids")
        if len(ids)<2 or (raw_f and any(fid not in findings for fid in ids)):
            if not raw_f and len(ids)>=2: missing.append(f"contradictions[{i}]:findings_empty")
            else: raise ValueError("Противоречие должно ссылаться минимум на две существующие finding")
        state=_text(c["resolution_status"],"resolution_status")
        if state not in {"unresolved","partially_resolved","resolved"}: raise ValueError("Некорректный resolution_status")
        normalized_contradictions.append({"contradiction_id":_text(c["contradiction_id"],"contradiction_id"),
          "description":_text(c["description"],"contradiction.description"),"finding_ids":sorted(ids),"resolution_status":state})
    if len({x["contradiction_id"] for x in normalized_contradictions})!=len(normalized_contradictions): raise ValueError("Повторный contradiction_id")
    gaps=_list(synthesis["knowledge_gaps"],"synthesis.knowledge_gaps")
    next_questions=_list(synthesis["next_questions"],"synthesis.next_questions")
    if not gaps: missing.append("synthesis.knowledge_gaps")
    open_questions=sorted(qid for qid,q in questions.items() if q["status"]!="answered")
    if not reviewed: missing.append("research_brief_reviewed")
    structural_missing=bool(missing)
    missing.extend(f"{qid}.answer" for qid in open_questions)
    status="NEEDS_INPUT" if structural_missing else ("OPEN_RESEARCH" if open_questions else "READY_FOR_APPROVAL")
    dossier={"item_id":ITEM_ID,"algorithm_version":VERSION,"project_id":project_id,"topic":topic,"scope":normalized_scope,
      "research_questions":[questions[k] for k in sorted(questions)],"sources":[sources[k] for k in sorted(sources)],
      "findings":[findings[k] for k in sorted(findings)],
      "synthesis":{"themes":sorted(normalized_themes,key=lambda x:x["theme_id"]),
        "contradictions":sorted(normalized_contradictions,key=lambda x:x["contradiction_id"]),
        "knowledge_gaps":gaps,"next_questions":next_questions},
      "question_count":len(questions),"source_count":len(sources),"finding_count":len(findings),
      "open_question_ids":open_questions,"status":status,"missing_fields":sorted(set(missing)),
      "warnings":["Source metadata, access and researcher confidence are not independently verified.",
        "A citation does not by itself establish the truth of a finding.","This compiler does not perform web or archive searches."],
      "requires_human_approval":True}
    decision=brief.get("decision")
    if decision is not None:
        if not isinstance(decision,dict) or set(decision)-{"status","approved_by","approved_at"}: raise ValueError("decision: ожидаются status, approved_by, approved_at")
        state=decision.get("status")
        if state=="APPROVED" and status=="READY_FOR_APPROVAL":
            dossier["status"]="LOCKED"
            dossier["approval"]={"status":"APPROVED","approved_by":_text(decision.get("approved_by"),"decision.approved_by"),
              "approved_at":_timestamp(decision.get("approved_at"),"decision.approved_at"),"identity_verified":False}
        elif state not in {"APPROVED","PENDING","REJECTED",None}: raise ValueError("decision.status: недопустимый статус")
    dossier["dossier_sha256"]=_digest(dossier)
    return dossier


def main(argv:list[str]|None=None)->int:
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument("input",type=Path); parser.add_argument("--output",type=Path)
    args=parser.parse_args(argv)
    try: result=compile_theme_research(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError,json.JSONDecodeError,ValueError) as exc: print(f"ERROR: {exc}",file=sys.stderr); return 2
    output=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
    if args.output: args.output.parent.mkdir(parents=True,exist_ok=True); args.output.write_text(output,encoding="utf-8")
    else: sys.stdout.write(output)
    return 0


if __name__=="__main__": raise SystemExit(main())
