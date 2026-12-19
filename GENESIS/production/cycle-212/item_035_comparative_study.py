#!/usr/bin/env python3
"""GEN-PROD-035: compile a source-backed comparative study of analogous works."""
from __future__ import annotations
import argparse, hashlib, json, re, sys
from pathlib import Path
from typing import Any

ITEM_ID = "GEN-PROD-035"
DIMENSIONS = {"genre","format","audience","premise","narrative_structure","characters","visual_language","sound_language","pacing","production_technique","distribution","reception"}
STATUSES = {"observed","inferred","unknown","not_applicable"}
def _text(v: Any, key: str) -> str:
    if not isinstance(v,str) or not v.strip(): raise ValueError(f"{key}: non-empty string required")
    return v.strip()
def _list(v: Any, key: str) -> list[str]:
    if not isinstance(v,list) or any(not isinstance(x,str) or not x.strip() for x in v): raise ValueError(f"{key}: string array required")
    result=[x.strip() for x in v]
    if len(result)!=len(set(result)): raise ValueError(f"{key}: duplicate values")
    return result
def _date(v: Any, key: str) -> str:
    s=_text(v,key)
    if not re.fullmatch(r"\\d{4}-\\d{2}-\\d{2}",s): raise ValueError(f"{key}: YYYY-MM-DD required")
    from datetime import date
    try: date.fromisoformat(s)
    except ValueError as exc: raise ValueError(f"{key}: invalid date") from exc
    return s
def compile_comparative_study(brief: dict[str,Any]) -> dict[str,Any]:
    if not isinstance(brief,dict): raise ValueError("brief must be an object")
    allowed={"project_id","research_reviewed","team_member_ids","selection_criteria","works","comparisons","synthesis","decision"}
    if set(brief)-allowed: raise ValueError(f"unknown fields: {sorted(set(brief)-allowed)}")
    project=_text(brief.get("project_id"),"project_id")
    reviewed=brief.get("research_reviewed")
    if not isinstance(reviewed,bool): raise ValueError("research_reviewed must be boolean")
    team=set(_list(brief.get("team_member_ids"),"team_member_ids"))
    criteria=brief.get("selection_criteria")
    if not isinstance(criteria,dict) or set(criteria)!={"scope","inclusion_rules","exclusion_rules","reviewed_by"}: raise ValueError("selection_criteria has invalid structure")
    reviewer=_text(criteria["reviewed_by"],"selection_criteria.reviewed_by")
    if reviewer not in team: raise ValueError("selection criteria reviewer not in team roster")
    selection={"scope":_text(criteria["scope"],"scope"),"inclusion_rules":_list(criteria["inclusion_rules"],"inclusion_rules"),"exclusion_rules":_list(criteria["exclusion_rules"],"exclusion_rules"),"reviewed_by":reviewer}
    missing=[]
    if not selection["inclusion_rules"]: missing.append("selection_criteria.inclusion_rules")
    works_raw=brief.get("works"); comps_raw=brief.get("comparisons")
    if not isinstance(works_raw,list) or not isinstance(comps_raw,list): raise ValueError("works and comparisons must be arrays")
    works={}
    for i,w in enumerate(works_raw):
        fields={"work_id","title","creator","release_year","work_type","genre","format","audience","premise","source_urls","researched_by","researched_at","selection_rationale","limitations"}
        if not isinstance(w,dict) or set(w)!=fields: raise ValueError(f"works[{i}]: invalid fields")
        wid=_text(w["work_id"],"work_id")
        if wid in works: raise ValueError(f"duplicate work_id: {wid}")
        year=w["release_year"]
        if not isinstance(year,int) or isinstance(year,bool) or not 1800<=year<=2100: raise ValueError(f"{wid}: invalid release_year")
        urls=_list(w["source_urls"],"source_urls")
        if not urls: missing.append(f"{wid}.source_urls")
        for url in urls:
            if not re.match(r"^https?://",url,re.I): raise ValueError(f"{wid}: source URL must use HTTP(S)")
        researcher=_text(w["researched_by"],"researched_by")
        if researcher not in team: raise ValueError(f"{wid}: researcher not in team roster")
        works[wid]={"work_id":wid,"title":_text(w["title"],"title"),"creator":_text(w["creator"],"creator"),"release_year":year,"work_type":_text(w["work_type"],"work_type"),"genre":_text(w["genre"],"genre"),"format":_text(w["format"],"format"),"audience":_text(w["audience"],"audience"),"premise":_text(w["premise"],"premise"),"source_urls":urls,"researched_by":researcher,"researched_at":_date(w["researched_at"],"researched_at"),"selection_rationale":_text(w["selection_rationale"],"selection_rationale"),"limitations":_list(w["limitations"],"limitations")}
        if not works[wid]["limitations"]: missing.append(f"{wid}.limitations")
    comparisons={}
    for i,c in enumerate(comps_raw):
        fields={"comparison_id","work_id","dimension","finding","evidence_note","status","confidence","strengths","limitations","production_implication","reviewed_by"}
        if not isinstance(c,dict) or set(c)!=fields: raise ValueError(f"comparisons[{i}]: invalid fields")
        cid=_text(c["comparison_id"],"comparison_id")
        if cid in comparisons: raise ValueError(f"duplicate comparison_id: {cid}")
        wid=_text(c["work_id"],"work_id")
        if wid not in works: raise ValueError(f"{cid}: unknown work {wid}")
        dim=_text(c["dimension"],"dimension"); status=_text(c["status"],"status"); confidence=_text(c["confidence"],"confidence")
        if dim not in DIMENSIONS or status not in STATUSES or confidence not in {"high","medium","low","unknown"}: raise ValueError(f"{cid}: invalid dimension, status or confidence")
        by=_text(c["reviewed_by"],"reviewed_by")
        if by not in team: raise ValueError(f"{cid}: reviewer not in team roster")
        if status=="observed" and not c["evidence_note"]: raise ValueError(f"{cid}: observed finding requires evidence_note")
        comparisons[cid]={"comparison_id":cid,"work_id":wid,"dimension":dim,"finding":_text(c["finding"],"finding"),"evidence_note":_text(c["evidence_note"],"evidence_note") if c["evidence_note"] else None,"status":status,"confidence":confidence,"strengths":_list(c["strengths"],"strengths"),"limitations":_list(c["limitations"],"limitations"),"production_implication":_text(c["production_implication"],"production_implication"),"reviewed_by":by}
        if not comparisons[cid]["limitations"]: missing.append(f"{cid}.limitations")
        if status in {"inferred","unknown"} and confidence=="high": raise ValueError(f"{cid}: inferred/unknown findings cannot have high confidence")
    for wid in works:
        if not any(c["work_id"]==wid for c in comparisons.values()): missing.append(f"{wid}.comparisons")
    synthesis=brief.get("synthesis")
    fields={"recurring_patterns","differentiation_opportunities","risks_and_caveats","applicable_lessons","non_transferable_features"}
    if not isinstance(synthesis,dict) or set(synthesis)!=fields: raise ValueError("synthesis has invalid structure")
    summary={k:_list(synthesis[k],k) for k in fields}
    for key in fields:
        if not summary[key]: missing.append("synthesis."+key)
    if len(works)<2: missing.append("at least two analogous works")
    status="NEEDS_INPUT" if not reviewed or missing else "READY_FOR_APPROVAL"
    decision=brief.get("decision")
    if decision is not None:
        if not isinstance(decision,dict) or set(decision)!={"status","approved_by","approved_at"}: raise ValueError("decision has invalid structure")
        if decision["status"]!="APPROVED" or decision["approved_by"] not in team: raise ValueError("decision requires APPROVED and roster member")
        _date(decision["approved_at"],"decision.approved_at")
        if status!="READY_FOR_APPROVAL": raise ValueError("cannot approve incomplete comparative research")
        status="LOCKED"
    payload={"item_id":ITEM_ID,"project_id":project,"selection_criteria":selection,"works":[works[k] for k in sorted(works)],"comparisons":[comparisons[k] for k in sorted(comparisons)],"synthesis":summary,"missing_inputs":sorted(set(missing)),"status":status,"decision":decision,"warnings":["Comparative interpretations are human judgements; source URLs and factual claims are not independently authenticated. Similarity does not establish influence or causation."]}
    raw=json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(",",":"))
    payload["comparative_study_sha256"]=hashlib.sha256(raw.encode("utf-8")).hexdigest()
    return payload
def main()->int:
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("input",type=Path);p.add_argument("-o","--output",type=Path);a=p.parse_args()
    try:
        result=compile_comparative_study(json.loads(a.input.read_text(encoding="utf-8")))
        out=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
        if a.output:a.output.write_text(out,encoding="utf-8")
        else:sys.stdout.write(out)
        return 0
    except (OSError,json.JSONDecodeError,ValueError) as e:
        print(f"GEN-PROD-035 ERROR: {e}",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
