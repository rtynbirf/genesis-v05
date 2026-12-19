#!/usr/bin/env python3
"""GEN-PROD-038: compile a production-technology assessment dossier."""
from __future__ import annotations
import argparse, hashlib, json, sys
from pathlib import Path
from typing import Any
ITEM_ID = "GEN-PROD-038"
TECH_CATEGORIES = {"capture", "animation", "rendering", "compositing", "sound", "virtual_production", "pipeline", "ai_assisted", "other"}
MATURITY = {"proven", "production_ready", "emerging", "experimental", "unknown"}
IMPACT = {"critical", "high", "medium", "low", "unknown"}
def required(v: Any, key: str) -> str:
    if not isinstance(v, str) or not v.strip(): raise ValueError(f"{key}: non-empty string required")
    return v.strip()
def array(v: Any, key: str, allow_empty: bool = False) -> list[str]:
    if not isinstance(v, list) or any(not isinstance(x, str) or not x.strip() for x in v): raise ValueError(f"{key}: string array required")
    out = [x.strip() for x in v]
    if len(out) != len(set(out)): raise ValueError(f"{key}: duplicate values")
    if not out and not allow_empty: raise ValueError(f"{key}: at least one value required")
    return out
def compile_technology_assessment(b: dict) -> dict:
    if not isinstance(b, dict): raise ValueError("brief must be an object")
    allowed = {"project_id","review_completed","team_member_ids","production_context","technologies","sources","decision"}
    if set(b) - allowed: raise ValueError("unknown fields: " + str(sorted(set(b)-allowed)))
    project = required(b.get("project_id"), "project_id")
    if not isinstance(b.get("review_completed"), bool): raise ValueError("review_completed must be boolean")
    team = set(array(b.get("team_member_ids"), "team_member_ids"))
    ctx = b.get("production_context")
    ctx_fields = {"format","target_resolution","frame_rate","delivery_platforms","pipeline_constraints","budget_band","schedule_constraints"}
    if not isinstance(ctx, dict) or set(ctx) != ctx_fields: raise ValueError("production_context fields invalid")
    context = {k: required(ctx[k], k) for k in ("format","target_resolution","frame_rate","budget_band")}
    context["delivery_platforms"] = array(ctx["delivery_platforms"], "delivery_platforms")
    context["pipeline_constraints"] = array(ctx["pipeline_constraints"], "pipeline_constraints", True)
    context["schedule_constraints"] = array(ctx["schedule_constraints"], "schedule_constraints", True)
    source_fields = {"source_id","title","source_type","reference","published_at","access_status","limitations","reviewed_by"}
    sources = {}
    for s in b.get("sources", []):
        if not isinstance(s, dict) or set(s) != source_fields: raise ValueError("source fields invalid")
        sid = required(s["source_id"], "source_id")
        if sid in sources: raise ValueError("duplicate source " + sid)
        if s["access_status"] not in {"available","restricted","unavailable","not_checked"}: raise ValueError("invalid source access_status")
        for field in ("title","source_type","published_at"):
            required(s[field], "source "+field)
        if s["reviewed_by"] not in team: raise ValueError("source reviewer not in team roster")
        if s["reference"] is not None and (not isinstance(s["reference"], str) or not s["reference"].strip()): raise ValueError("invalid source reference")
        limitations = array(s["limitations"], "source limitations")
        sources[sid] = {**s, "limitations": limitations}
    tech_fields = {"technology_id","name","category","maturity","use_case","capabilities","requirements","integration_effort","cost_band","performance_impact","quality_impact","risks","limitations","evidence_ids","owner_id","recommendation"}
    technologies = {}
    for t in b.get("technologies", []):
        if not isinstance(t, dict) or set(t) != tech_fields: raise ValueError("technology fields invalid")
        tid = required(t["technology_id"], "technology_id")
        if tid in technologies: raise ValueError("duplicate technology " + tid)
        if t["category"] not in TECH_CATEGORIES: raise ValueError("invalid technology category")
        if t["maturity"] not in MATURITY: raise ValueError("invalid maturity")
        if t["performance_impact"] not in IMPACT or t["quality_impact"] not in IMPACT: raise ValueError("invalid impact rating")
        if t["integration_effort"] not in {"low","medium","high","unknown"}: raise ValueError("invalid integration_effort")
        if t["cost_band"] not in {"low","medium","high","variable","unknown"}: raise ValueError("invalid cost_band")
        owner = required(t["owner_id"], "owner_id")
        if owner not in team: raise ValueError("technology owner not in team roster")
        evidence = array(t["evidence_ids"], "evidence_ids", True)
        if any(x not in sources or sources[x]["access_status"] != "available" for x in evidence): raise ValueError("technology evidence must reference available sources")
        if t["maturity"] in {"proven","production_ready"} and not evidence: raise ValueError("mature technology requires available evidence")
        if t["maturity"] == "proven" and len(evidence) < 2: raise ValueError("proven technology requires at least two available evidence sources")
        for key in ("capabilities","requirements","risks","limitations"):
            t[key] = array(t[key], key)
        for key in ("name","use_case","recommendation"): t[key] = required(t[key], key)
        technologies[tid] = {**t, "technology_id": tid, "evidence_ids": sorted(evidence)}
    gaps = []
    if not b["review_completed"]: gaps.append("review_completed")
    if not sources: gaps.append("sources")
    if not technologies: gaps.append("technologies")
    if any(s["access_status"] != "available" for s in sources.values()): gaps.append("source_access")
    experimental = any(t["maturity"] in {"experimental","unknown","emerging"} for t in technologies.values())
    unknowns = any(t["cost_band"] == "unknown" or t["performance_impact"] == "unknown" or t["quality_impact"] == "unknown" for t in technologies.values())
    status = "NEEDS_INPUT" if gaps else ("OPEN_ANALYSIS" if experimental or unknowns else "READY_FOR_APPROVAL")
    decision = b.get("decision")
    approval = None
    if decision is not None:
        if not isinstance(decision, dict) or set(decision) != {"status","approved_by","approved_at"} or decision["status"] != "APPROVED" or decision["approved_by"] not in team:
            raise ValueError("invalid human approval")
        from datetime import date
        try: date.fromisoformat(decision["approved_at"][:10])
        except (ValueError, TypeError): raise ValueError("approved_at must contain ISO date")
        if status != "READY_FOR_APPROVAL": raise ValueError("cannot approve incomplete technology assessment")
        status, approval = "LOCKED", decision
    out = {"item_id": ITEM_ID, "project_id": project, "production_context": context,
           "sources": [sources[k] for k in sorted(sources)], "technologies": [technologies[k] for k in sorted(technologies)],
           "counts": {"sources":len(sources),"technologies":len(technologies),"by_category":{c:sum(t["category"]==c for t in technologies.values()) for c in sorted(TECH_CATEGORIES)}},
           "gaps": sorted(set(gaps)), "warnings": [
             "Vendor claims and demonstrations are not independent production validation.",
             "Performance depends on project scale, hardware, operators, licensing and pipeline integration.",
             "AI-assisted workflows require human review, rights clearance, provenance and data-security checks.",
             "No technology is recommended solely because it is novel; validate against measurable project requirements."
           ], "status":status, "approval":approval}
    out["technology_assessment_sha256"] = hashlib.sha256(json.dumps(out,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    return out
def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("input",type=Path); p.add_argument("-o","--output",type=Path); a=p.parse_args(argv)
    try:
        result=compile_technology_assessment(json.loads(a.input.read_text(encoding="utf-8"))); raw=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
        if a.output: a.output.write_text(raw,encoding="utf-8")
        else: sys.stdout.write(raw)
        return 0
    except (OSError,json.JSONDecodeError,ValueError) as e:
        print("GEN-PROD-038 ERROR:",e,file=sys.stderr); return 2
if __name__ == "__main__": raise SystemExit(main())
