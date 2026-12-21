#!/usr/bin/env python3
"""GEN-PROD-035: compile a traceable comparative-works dossier."""
from __future__ import annotations
import argparse, hashlib, json, math, re, sys
from pathlib import Path
from typing import Any

ITEM_ID = "GEN-PROD-035"
SOURCE_TYPES = {"official","primary","interview","review","analysis","database","credits","financial_report","audience_research","other"}
ACCESS = {"available","restricted","unavailable","not_checked"}
ASSESSMENT_TYPES = {"fact","interpretation","hypothesis","opinion","unknown"}
CONFIDENCE = {"high","medium","low","unknown"}
INSIGHT_STATUS = {"proposed","testing","validated","rejected","deferred"}
MEDIA = {"film","series","short","animation","game","interactive","book","comic","theatre","audio","other"}

def _text(v: Any, key: str) -> str:
    if not isinstance(v,str) or not v.strip(): raise ValueError(f"{key}: non-empty string required")
    return v.strip()

def _strings(v: Any, key: str, allow_empty: bool=False) -> list[str]:
    if not isinstance(v,list) or any(not isinstance(x,str) or not x.strip() for x in v): raise ValueError(f"{key}: string array required")
    out=[x.strip() for x in v]
    if len(out)!=len(set(out)): raise ValueError(f"{key}: duplicate values")
    if not out and not allow_empty: raise ValueError(f"{key}: at least one value required")
    return out

def _digest(obj: dict[str,Any]) -> str:
    raw=json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(",",":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()

def compile_comparative_study(brief: dict[str,Any]) -> dict[str,Any]:
    if not isinstance(brief,dict): raise ValueError("brief must be an object")
    allowed={"project_id","comparison_reviewed","team_member_ids","comparison_scope","works","criteria","sources","assessments","insights","open_questions","synthesis","decision"}
    if set(brief)-allowed: raise ValueError(f"unknown fields: {sorted(set(brief)-allowed)}")
    project=_text(brief.get("project_id"),"project_id")
    reviewed=brief.get("comparison_reviewed")
    if not isinstance(reviewed,bool): raise ValueError("comparison_reviewed must be boolean")
    team=set(_strings(brief.get("team_member_ids"),"team_member_ids"))
    scope=brief.get("comparison_scope")
    sf={"target_work_description","selection_rationale","selection_limitations"}
    if not isinstance(scope,dict) or set(scope)!=sf: raise ValueError("comparison_scope has invalid fields")
    scope_out={"target_work_description":_text(scope["target_work_description"],"target_work_description"),
      "selection_rationale":_text(scope["selection_rationale"],"selection_rationale"),
      "selection_limitations":_strings(scope["selection_limitations"],"selection_limitations",True)}
    missing=[]
    if not scope_out["selection_limitations"]: missing.append("comparison_scope.selection_limitations")

    sources={}
    source_fields={"source_id","title","source_type","creator","reference","access_status","method","scope","limitations"}
    for i,s in enumerate(brief.get("sources",[])):
        if not isinstance(s,dict) or set(s)!=source_fields: raise ValueError(f"sources[{i}]: invalid fields")
        sid=_text(s["source_id"],"source_id")
        if sid in sources: raise ValueError(f"duplicate source_id: {sid}")
        typ=_text(s["source_type"],"source_type"); access=_text(s["access_status"],"access_status")
        if typ not in SOURCE_TYPES or access not in ACCESS: raise ValueError(f"{sid}: invalid source_type/access_status")
        ref=s["reference"]
        if ref is not None and (not isinstance(ref,str) or not ref.strip()): raise ValueError(f"{sid}: reference must be non-empty string or null")
        limits=_strings(s["limitations"],"source.limitations",True)
        if not limits: missing.append(f"{sid}.limitations")
        sources[sid]={"source_id":sid,"title":_text(s["title"],"source.title"),"source_type":typ,
          "creator":_text(s["creator"],"source.creator"),"reference":ref,"access_status":access,
          "method":_text(s["method"],"source.method"),"scope":_text(s["scope"],"source.scope"),"limitations":limits}

    works={}
    wf={"work_id","title","creator","year_or_period","medium","format","genre_tags","theme_tags","narrative_structure","visual_language","sound_language","audience","production_approach","outcome_claims","source_ids","selection_reason"}
    for i,w in enumerate(brief.get("works",[])):
        if not isinstance(w,dict) or set(w)!=wf: raise ValueError(f"works[{i}]: invalid fields")
        wid=_text(w["work_id"],"work_id")
        if wid in works: raise ValueError(f"duplicate work_id: {wid}")
        medium=_text(w["medium"],"medium")
        if medium not in MEDIA: raise ValueError(f"{wid}: invalid medium")
        sids=_strings(w["source_ids"],"work.source_ids")
        if any(s not in sources or sources[s]["access_status"]=="unavailable" for s in sids): raise ValueError(f"{wid}: unknown or unavailable source")
        if any(sources[s]["access_status"] not in {"available","restricted"} for s in sids): raise ValueError(f"{wid}: source is not usable")
        works[wid]={"work_id":wid,"title":_text(w["title"],"title"),"creator":_text(w["creator"],"creator"),
          "year_or_period":_text(w["year_or_period"],"year_or_period"),"medium":medium,"format":_text(w["format"],"format"),
          "genre_tags":_strings(w["genre_tags"],"genre_tags",True),"theme_tags":_strings(w["theme_tags"],"theme_tags",True),
          "narrative_structure":_text(w["narrative_structure"],"narrative_structure"),"visual_language":_text(w["visual_language"],"visual_language"),
          "sound_language":_text(w["sound_language"],"sound_language"),"audience":_text(w["audience"],"audience"),
          "production_approach":_text(w["production_approach"],"production_approach"),
          "outcome_claims":_strings(w["outcome_claims"],"outcome_claims",True),"source_ids":sorted(sids),
          "selection_reason":_text(w["selection_reason"],"selection_reason")}

    criteria={}
    cf={"criterion_id","label","description","weight","evaluation_question"}
    for i,c in enumerate(brief.get("criteria",[])):
        if not isinstance(c,dict) or set(c)!=cf: raise ValueError(f"criteria[{i}]: invalid fields")
        cid=_text(c["criterion_id"],"criterion_id")
        if cid in criteria: raise ValueError(f"duplicate criterion_id: {cid}")
        weight=c["weight"]
        if isinstance(weight,bool) or not isinstance(weight,(int,float)) or not math.isfinite(weight) or weight<0: raise ValueError(f"{cid}: weight must be finite and non-negative")
        criteria[cid]={"criterion_id":cid,"label":_text(c["label"],"label"),"description":_text(c["description"],"description"),
          "weight":weight,"evaluation_question":_text(c["evaluation_question"],"evaluation_question")}

    assessments={}
    af={"assessment_id","work_id","criterion_id","observation","assessment_type","confidence","evidence_ids","limitations"}
    for i,a in enumerate(brief.get("assessments",[])):
        if not isinstance(a,dict) or set(a)!=af: raise ValueError(f"assessments[{i}]: invalid fields")
        aid=_text(a["assessment_id"],"assessment_id")
        if aid in assessments: raise ValueError(f"duplicate assessment_id: {aid}")
        wid=_text(a["work_id"],"work_id"); cid=_text(a["criterion_id"],"criterion_id")
        typ=_text(a["assessment_type"],"assessment_type"); conf=_text(a["confidence"],"confidence")
        if wid not in works or cid not in criteria or typ not in ASSESSMENT_TYPES or conf not in CONFIDENCE:
            if not works: missing.append(f"{aid}:works_empty")
            else: raise ValueError(f"{aid}: invalid work/criterion/type/confidence")
        eids=_strings(a["evidence_ids"],"assessment.evidence_ids",True)
        if any(e not in sources or sources[e]["access_status"]!="available" for e in eids): raise ValueError(f"{aid}: evidence_ids must reference available declared source IDs")
        if wid in works and any(e not in works[wid]["source_ids"] for e in eids): raise ValueError(f"{aid}: assessment evidence must be declared for its work")
        limits=_strings(a["limitations"],"assessment.limitations",True)
        if not limits: missing.append(f"{aid}.limitations")
        if typ=="unknown" and eids: raise ValueError(f"{aid}: unknown assessment cannot cite evidence as if it supported a finding")
        if typ in {"fact","interpretation"} and not eids: missing.append(f"{aid}.evidence_ids")
        assessments[aid]={"assessment_id":aid,"work_id":wid,"criterion_id":cid,"observation":_text(a["observation"],"observation"),
          "assessment_type":typ,"confidence":conf,"evidence_ids":sorted(eids),"limitations":limits}

    for wid,w in works.items():
        linked=[a for a in assessments.values() if a["work_id"]==wid]
        if not linked: missing.append(f"{wid}.assessments")
    insights={}
    inf={"insight_id","statement","work_ids","criterion_ids","evidence_ids","applicability","proposed_use","validation_method","status"}
    for i,x in enumerate(brief.get("insights",[])):
        if not isinstance(x,dict) or set(x)!=inf: raise ValueError(f"insights[{i}]: invalid fields")
        iid=_text(x["insight_id"],"insight_id")
        if iid in insights: raise ValueError(f"duplicate insight_id: {iid}")
        wids=_strings(x["work_ids"],"insight.work_ids"); cids=_strings(x["criterion_ids"],"insight.criterion_ids")
        eids=_strings(x["evidence_ids"],"insight.evidence_ids")
        if any(w not in works for w in wids) or any(c not in criteria for c in cids):
            if not works: missing.append(f"{iid}:works_empty")
            else: raise ValueError(f"{iid}: unknown work or criterion")
        assessment_evidence={e for a in assessments.values() if a["work_id"] in wids and a["criterion_id"] in cids for e in a["evidence_ids"]}
        if any(e not in assessment_evidence for e in eids): raise ValueError(f"{iid}: evidence must be linked through assessments for selected works and criteria")
        status=_text(x["status"],"insight.status")
        if status not in INSIGHT_STATUS: raise ValueError(f"{iid}: invalid status")
        if status=="validated" and not eids: raise ValueError(f"{iid}: validated insight requires evidence")
        insights[iid]={"insight_id":iid,"statement":_text(x["statement"],"statement"),"work_ids":sorted(wids),"criterion_ids":sorted(cids),
          "evidence_ids":sorted(eids),"applicability":_text(x["applicability"],"applicability"),"proposed_use":_text(x["proposed_use"],"proposed_use"),
          "validation_method":_text(x["validation_method"],"validation_method"),"status":status}

    questions=_strings(brief.get("open_questions",[]),"open_questions",True)
    synthesis=brief.get("synthesis")
    syn_fields={"key_findings","limitations","recommended_validation"}
    if not isinstance(synthesis,dict) or set(synthesis)!=syn_fields: raise ValueError("synthesis has invalid fields")
    syn={k:_strings(synthesis[k],f"synthesis.{k}",True) for k in syn_fields}
    if not syn["limitations"]: missing.append("synthesis.limitations")
    if not syn["recommended_validation"]: missing.append("synthesis.recommended_validation")
    if not works: missing.append("works")
    if not criteria: missing.append("criteria")
    if not sources: missing.append("sources")
    if not assessments: missing.append("assessments")
    if not insights: missing.append("insights")
    open_work=bool(questions) or any(x["status"] in {"proposed","testing","deferred"} for x in insights.values()) or any(a["assessment_type"] in {"hypothesis","opinion","unknown"} for a in assessments.values())
    if not reviewed: missing.append("comparison_reviewed")
    status="NEEDS_INPUT" if missing else ("OPEN_COMPARISON" if open_work else "READY_FOR_APPROVAL")
    decision=brief.get("decision")
    approval=None
    if decision is not None:
        if not isinstance(decision,dict) or set(decision)!={"status","approved_by","approved_at"}: raise ValueError("decision has invalid fields")
        if decision["status"]!="APPROVED" or decision["approved_by"] not in team or not isinstance(decision["approved_at"],str) or not decision["approved_at"].strip(): raise ValueError("decision requires APPROVED, roster member and timestamp")
        from datetime import date
        try: date.fromisoformat(decision["approved_at"][:10])
        except ValueError as exc: raise ValueError("approved_at must begin with a valid ISO date") from exc
        if status!="READY_FOR_APPROVAL": raise ValueError("cannot approve incomplete or open comparison")
        status="LOCKED"; approval={"status":"APPROVED","approved_by":decision["approved_by"],"approved_at":decision["approved_at"]}
    payload={"item_id":ITEM_ID,"project_id":project,"comparison_scope":scope_out,
      "works":[works[k] for k in sorted(works)],"criteria":[criteria[k] for k in sorted(criteria)],
      "assessments":[assessments[k] for k in sorted(assessments)],"sources":[sources[k] for k in sorted(sources)],
      "insights":[insights[k] for k in sorted(insights)],"open_questions":questions,"synthesis":syn,
      "counts":{"works":len(works),"criteria":len(criteria),"assessments":len(assessments),"sources":len(sources),"insights":len(insights)},
      "missing_inputs":sorted(set(missing)),"warnings":["Comparison selection is scoped and not exhaustive.",
      "Criterion weights do not produce an objective similarity or success score.",
      "Commercial or audience outcomes are not causal evidence of any single creative choice.",
      "Source availability does not independently verify source authenticity or claim truth.",
      "Insights remain proposals until their stated validation method is completed."],
      "status":status,"approval":approval}
    payload["comparison_sha256"]=_digest(payload)
    return payload

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument("input",type=Path); parser.add_argument("-o","--output",type=Path)
    args=parser.parse_args(argv)
    try:
        result=compile_comparative_study(json.loads(args.input.read_text(encoding="utf-8")))
        rendered=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
        if args.output: args.output.write_text(rendered,encoding="utf-8")
        else: sys.stdout.write(rendered)
        return 0
    except (OSError,json.JSONDecodeError,ValueError) as exc:
        print(f"GEN-PROD-035 ERROR: {exc}",file=sys.stderr); return 2
if __name__=="__main__": raise SystemExit(main())
