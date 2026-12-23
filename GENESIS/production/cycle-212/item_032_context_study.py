#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEN-PROD-032: compile a source-linked historical/scientific/cultural/artistic context graph."""
from __future__ import annotations
import argparse, hashlib, json, re, sys
from datetime import date, datetime
from pathlib import Path
from typing import Any

ITEM_ID="GEN-PROD-032"
VERSION="1.0.0"
NODE_TYPES={"historical_event","period","person","institution","movement","scientific_concept","cultural_practice","artwork","technology","place","other"}
RELATIONS={"occurred_during","influenced","developed_from","opposed","participated_in","located_in","represents","related_to","preceded","followed","enabled","other"}
CERTAINTY={"established","probable","contested","uncertain","unknown"}
QUESTION_STATES={"open","in_progress","answered","deferred"}
SOURCE_TYPES={"book","paper","report","article","archive","interview","dataset","website","film","artwork","other"}
ACCESS={"available","restricted","unavailable","not_checked"}


def _text(v:Any, field:str)->str:
    if not isinstance(v,str) or not v.strip(): raise ValueError(f"{field}: требуется непустая строка")
    return v.strip()


def _strings(v:Any, field:str)->list[str]:
    if not isinstance(v,list) or any(not isinstance(x,str) or not x.strip() for x in v):
        raise ValueError(f"{field}: требуется массив непустых строк")
    out=[x.strip() for x in v]
    if len(out)!=len(set(out)): raise ValueError(f"{field}: повторные значения")
    return out


def _timestamp(v:Any, field:str)->str:
    raw=_text(v,field)
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})",raw):
        raise ValueError(f"{field}: требуется timezone-aware ISO-8601")
    try: datetime.fromisoformat(raw.replace("Z","+00:00"))
    except ValueError as exc: raise ValueError(f"{field}: некорректная дата") from exc
    return raw


def _date_or_period(v:Any, field:str)->str|None:
    if v is None: return None
    raw=_text(v,field)
    if re.fullmatch(r"\d{4}(?:-\d{2}(?:-\d{2})?)?",raw):
        try: date.fromisoformat(raw if len(raw)==10 else raw+"-01" if len(raw)==7 else raw+"-01-01")
        except ValueError as exc: raise ValueError(f"{field}: некорректная дата") from exc
    elif not re.match(r"^(c\.?|ca\.?|ок\.?|около\s|до\s|после\s|между\s|примерно\s)",raw,re.I):
        raise ValueError(f"{field}: используйте ISO date или явно обозначенный приблизительный период")
    return raw


def _digest(obj:dict[str,Any])->str:
    raw=json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(",",":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def compile_context_study(brief:dict[str,Any])->dict[str,Any]:
    if not isinstance(brief,dict): raise ValueError("Context Study Brief должен быть JSON-объектом")
    allowed={"project_id","topic","context_brief_reviewed","team_member_ids","context_questions","context_nodes","context_edges","sources","synthesis","decision"}
    extra=set(brief)-allowed
    if extra: raise ValueError(f"неизвестные поля: {sorted(extra)}")
    project_id=_text(brief.get("project_id"),"project_id")
    topic=_text(brief.get("topic"),"topic")
    reviewed=brief.get("context_brief_reviewed")
    if not isinstance(reviewed,bool): raise ValueError("context_brief_reviewed должен быть boolean")
    team=set(_strings(brief.get("team_member_ids"),"team_member_ids"))
    raw_q,raw_n,raw_e,raw_s=(brief.get(k) for k in ("context_questions","context_nodes","context_edges","sources"))
    if not all(isinstance(x,list) for x in (raw_q,raw_n,raw_e,raw_s)):
        raise ValueError("context_questions, context_nodes, context_edges и sources должны быть массивами")
    missing=[]
    for key,items in (("context_questions",raw_q),("context_nodes",raw_n),("context_edges",raw_e),("sources",raw_s)):
        if not items: missing.append(key)

    sources={}
    source_fields={"source_id","title","source_type","access_status","url","accessed_at","notes"}
    for i,s in enumerate(raw_s):
        if not isinstance(s,dict) or set(s)-source_fields: raise ValueError(f"sources[{i}]: неверная структура")
        sid=_text(s.get("source_id"),f"sources[{i}].source_id")
        if sid in sources: raise ValueError(f"Повторный source_id: {sid}")
        stype=_text(s.get("source_type"),f"{sid}.source_type")
        access=_text(s.get("access_status"),f"{sid}.access_status")
        if stype not in SOURCE_TYPES or access not in ACCESS: raise ValueError(f"{sid}: неверный тип/статус доступа")
        url=s.get("url")
        if url is not None:
            url=_text(url,f"{sid}.url")
            if not re.match(r"^https?://",url,re.I): raise ValueError(f"{sid}.url должен быть HTTP(S)")
        accessed=s.get("accessed_at")
        if accessed is not None: accessed=_timestamp(accessed,f"{sid}.accessed_at")
        notes=s.get("notes","")
        if not isinstance(notes,str): raise ValueError(f"{sid}.notes должен быть строкой")
        sources[sid]={"source_id":sid,"title":_text(s.get("title"),f"{sid}.title"),"source_type":stype,
          "access_status":access,"url":url,"accessed_at":accessed,"notes":notes}

    questions={}
    qfields={"question_id","question","owner_id","status"}
    for i,q in enumerate(raw_q):
        if not isinstance(q,dict) or set(q)!=qfields: raise ValueError(f"context_questions[{i}]: неверная структура")
        qid=_text(q.get("question_id"),"question_id")
        if qid in questions: raise ValueError(f"Повторный question_id: {qid}")
        owner=_text(q.get("owner_id"),f"{qid}.owner_id")
        state=_text(q.get("status"),f"{qid}.status")
        if owner not in team: raise ValueError(f"{qid}: владелец отсутствует в team roster")
        if state not in QUESTION_STATES: raise ValueError(f"{qid}: неверный status")
        questions[qid]={"question_id":qid,"question":_text(q.get("question"),f"{qid}.question"),"owner_id":owner,"status":state}

    nodes={}
    nfields={"node_id","label","node_type","description","time_start","time_end","geography","source_ids","certainty","limitations"}
    for i,n in enumerate(raw_n):
        if not isinstance(n,dict) or set(n)!=nfields: raise ValueError(f"context_nodes[{i}]: неверная структура")
        nid=_text(n.get("node_id"),"node_id")
        if nid in nodes: raise ValueError(f"Повторный node_id: {nid}")
        kind=_text(n.get("node_type"),f"{nid}.node_type")
        certainty=_text(n.get("certainty"),f"{nid}.certainty")
        if kind not in NODE_TYPES or certainty not in CERTAINTY: raise ValueError(f"{nid}: неверный node_type/certainty")
        start=_date_or_period(n.get("time_start"),f"{nid}.time_start")
        end=_date_or_period(n.get("time_end"),f"{nid}.time_end")
        if start and end and re.fullmatch(r"\d{4}",start) and re.fullmatch(r"\d{4}",end) and int(start)>int(end):
            raise ValueError(f"{nid}: time_start позже time_end")
        ids=_strings(n.get("source_ids"),f"{nid}.source_ids")
        if not ids: raise ValueError(f"{nid}: требуется хотя бы один источник")
        for sid in ids:
            if sid not in sources:
                if not raw_s: missing.append(f"{nid}.source_id:{sid}:sources_empty")
                else: raise ValueError(f"{nid}: неизвестный source_id {sid}")
            elif sources[sid]["access_status"]=="unavailable": raise ValueError(f"{nid}: unavailable source {sid} не подтверждает узел")
        limitations=_strings(n.get("limitations"),f"{nid}.limitations")
        if not limitations: missing.append(f"{nid}.limitations")
        geography=n.get("geography")
        if geography is not None and not isinstance(geography,str): raise ValueError(f"{nid}.geography должен быть строкой или null")
        nodes[nid]={"node_id":nid,"label":_text(n.get("label"),f"{nid}.label"),"node_type":kind,
          "description":_text(n.get("description"),f"{nid}.description"),"time_start":start,"time_end":end,
          "geography":geography,"source_ids":sorted(ids),"certainty":certainty,"limitations":limitations}

    edges={}
    efields={"edge_id","from_node_id","relation","to_node_id","source_ids","temporal_qualification","certainty"}
    for i,e in enumerate(raw_e):
        if not isinstance(e,dict) or set(e)!=efields: raise ValueError(f"context_edges[{i}]: неверная структура")
        eid=_text(e.get("edge_id"),"edge_id")
        if eid in edges: raise ValueError(f"Повторный edge_id: {eid}")
        src=_text(e.get("from_node_id"),f"{eid}.from_node_id")
        dst=_text(e.get("to_node_id"),f"{eid}.to_node_id")
        if src not in nodes or dst not in nodes:
            if not raw_n: missing.append(f"{eid}:context_nodes_empty")
            else: raise ValueError(f"{eid}: ссылка на неизвестный узел")
        rel=_text(e.get("relation"),f"{eid}.relation")
        certainty=_text(e.get("certainty"),f"{eid}.certainty")
        if rel not in RELATIONS or certainty not in CERTAINTY: raise ValueError(f"{eid}: неверная relation/certainty")
        ids=_strings(e.get("source_ids"),f"{eid}.source_ids")
        if not ids: raise ValueError(f"{eid}: связь требует источники")
        for sid in ids:
            if sid not in sources:
                if not raw_s: missing.append(f"{eid}.source_id:{sid}:sources_empty")
                else: raise ValueError(f"{eid}: неизвестный source_id {sid}")
            elif sources[sid]["access_status"]=="unavailable": raise ValueError(f"{eid}: unavailable source не подтверждает связь")
        tq=e.get("temporal_qualification")
        if not isinstance(tq,str) or not tq.strip(): raise ValueError(f"{eid}: требуется temporal_qualification; используйте unknown если неизвестно")
        edges[eid]={"edge_id":eid,"from_node_id":src,"relation":rel,"to_node_id":dst,
          "source_ids":sorted(ids),"temporal_qualification":tq.strip(),"certainty":certainty}

    synthesis=brief.get("synthesis")
    sfields={"context_themes","unresolved_issues","relevance_to_work","further_questions"}
    if not isinstance(synthesis,dict) or set(synthesis)!=sfields: raise ValueError("synthesis: неверная структура")
    themes=synthesis["context_themes"]
    if not isinstance(themes,list): raise ValueError("context_themes должен быть массивом")
    norm_themes=[]
    for i,t in enumerate(themes):
        if not isinstance(t,dict) or set(t)!={"theme_id","label","node_ids","edge_ids"}: raise ValueError(f"context_themes[{i}]: неверная структура")
        nids=_strings(t["node_ids"],"theme.node_ids"); eids=_strings(t["edge_ids"],"theme.edge_ids")
        if not nids and not eids: raise ValueError("Контекстная тема должна ссылаться на узел или связь")
        if (raw_n and any(x not in nodes for x in nids)) or (raw_e and any(x not in edges for x in eids)): raise ValueError("Тема ссылается на неизвестный узел/связь")
        if (not raw_n and nids) or (not raw_e and eids): missing.append(f"context_themes[{i}]:empty_block_reference")
        norm_themes.append({"theme_id":_text(t["theme_id"],"theme_id"),"label":_text(t["label"],"theme.label"),"node_ids":sorted(nids),"edge_ids":sorted(eids)})
    if len({x["theme_id"] for x in norm_themes})!=len(norm_themes): raise ValueError("Повторный theme_id")
    unresolved=_strings(synthesis["unresolved_issues"],"unresolved_issues")
    relevance=_strings(synthesis["relevance_to_work"],"relevance_to_work")
    further=_strings(synthesis["further_questions"],"further_questions")
    if not relevance: missing.append("synthesis.relevance_to_work")
    if not unresolved: missing.append("synthesis.unresolved_issues")
    open_questions=sorted(qid for qid,q in questions.items() if q["status"]!="answered")
    if not reviewed: missing.append("context_brief_reviewed")
    structural_missing=bool(missing)
    missing.extend(f"{qid}.answer" for qid in open_questions)
    status="NEEDS_INPUT" if structural_missing else ("OPEN_CONTEXT" if open_questions else "READY_FOR_APPROVAL")
    dossier={"item_id":ITEM_ID,"algorithm_version":VERSION,"project_id":project_id,"topic":topic,
      "context_questions":[questions[k] for k in sorted(questions)],
      "context_nodes":[nodes[k] for k in sorted(nodes)],
      "context_edges":[edges[k] for k in sorted(edges)],
      "sources":[sources[k] for k in sorted(sources)],
      "synthesis":{"context_themes":sorted(norm_themes,key=lambda x:x["theme_id"]),
        "unresolved_issues":unresolved,"relevance_to_work":relevance,"further_questions":further},
      "question_count":len(questions),"node_count":len(nodes),"edge_count":len(edges),"source_count":len(sources),
      "open_question_ids":open_questions,"status":status,"missing_fields":sorted(set(missing)),
      "warnings":["Source metadata, access and contextual claims are not independently verified.",
        "Temporal proximity does not establish causation; relationship direction is supplied by the researcher.",
        "This compiler structures supplied material and does not perform external research."],
      "requires_human_approval":True}
    decision=brief.get("decision")
    if decision is not None:
        if not isinstance(decision,dict) or set(decision)-{"status","approved_by","approved_at"}: raise ValueError("decision: неверная структура")
        state=decision.get("status")
        if state=="APPROVED" and status=="READY_FOR_APPROVAL":
            dossier["status"]="LOCKED"
            dossier["approval"]={"status":"APPROVED","approved_by":_text(decision.get("approved_by"),"approved_by"),
              "approved_at":_timestamp(decision.get("approved_at"),"approved_at"),"identity_verified":False}
        elif state not in {"APPROVED","PENDING","REJECTED",None}: raise ValueError("decision.status недопустим")
    dossier["context_sha256"]=_digest(dossier)
    return dossier


def main(argv:list[str]|None=None)->int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path); parser.add_argument("--output",type=Path)
    args=parser.parse_args(argv)
    try: result=compile_context_study(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError,json.JSONDecodeError,ValueError) as exc: print(f"ERROR: {exc}",file=sys.stderr); return 2
    payload=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True); args.output.write_text(payload,encoding="utf-8")
    else: sys.stdout.write(payload)
    return 0


if __name__=="__main__": raise SystemExit(main())
