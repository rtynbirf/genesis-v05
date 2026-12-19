#!/usr/bin/env python3
"""GEN-PROD-034: compile an audience perception research dossier."""
from __future__ import annotations
import argparse, hashlib, json, sys
from pathlib import Path
from typing import Any

ITEM_ID = "GEN-PROD-034"
SEGMENT_TYPES = {"primary", "secondary", "excluded"}
DIMENSIONS = {"attention", "comprehension", "emotional_response", "cultural_context", "prior_knowledge", "accessibility", "motivation", "trust"}
CONFIDENCE = {"high", "medium", "low", "unknown"}
EVIDENCE_TYPES = {"interview", "survey", "observation", "analytics", "literature", "expert_review", "hypothesis"}
def _text(v: Any, key: str) -> str:
    if not isinstance(v, str) or not v.strip(): raise ValueError(f"{key}: non-empty string required")
    return v.strip()
def _strings(v: Any, key: str) -> list[str]:
    if not isinstance(v, list) or any(not isinstance(x, str) or not x.strip() for x in v): raise ValueError(f"{key}: string array required")
    out = [x.strip() for x in v]
    if len(out) != len(set(out)): raise ValueError(f"{key}: duplicate values")
    return out
def _digest(obj: dict[str, Any]) -> str:
    raw = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()
def compile_audience_research(brief: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(brief, dict): raise ValueError("brief must be an object")
    allowed = {"project_id","research_brief_reviewed","team_member_ids","research_methodology","segments","perception_profiles","evidence","hypotheses","synthesis","decision"}
    extra = set(brief) - allowed
    if extra: raise ValueError(f"unknown fields: {sorted(extra)}")
    project = _text(brief.get("project_id"), "project_id")
    reviewed = brief.get("research_brief_reviewed")
    if not isinstance(reviewed, bool): raise ValueError("research_brief_reviewed must be boolean")
    team = set(_strings(brief.get("team_member_ids"), "team_member_ids"))
    methodology = brief.get("research_methodology")
    if not isinstance(methodology, dict) or set(methodology) != {"methods","sample_description","sampling_limitations","collection_period"}: raise ValueError("research_methodology has invalid structure")
    methods = _strings(methodology["methods"], "methods")
    if not methods: raise ValueError("at least one research method required")
    sample = _text(methodology["sample_description"], "sample_description")
    limitations = _strings(methodology["sampling_limitations"], "sampling_limitations")
    period = _text(methodology["collection_period"], "collection_period")
    missing = []
    if not limitations: missing.append("research_methodology.sampling_limitations")
    raw_segments = brief.get("segments"); raw_profiles = brief.get("perception_profiles")
    raw_evidence = brief.get("evidence"); raw_hypotheses = brief.get("hypotheses")
    if not all(isinstance(x, list) for x in (raw_segments, raw_profiles, raw_evidence, raw_hypotheses)): raise ValueError("segments, perception_profiles, evidence and hypotheses must be arrays")
    segments = {}
    for i, s in enumerate(raw_segments):
        fields = {"segment_id","label","role","description","needs","viewing_context","inclusion_rationale"}
        if not isinstance(s, dict) or set(s) != fields: raise ValueError(f"segments[{i}]: invalid fields")
        sid = _text(s["segment_id"], "segment_id")
        if sid in segments: raise ValueError(f"duplicate segment_id: {sid}")
        role = _text(s["role"], "role")
        if role not in SEGMENT_TYPES: raise ValueError(f"{sid}: invalid role")
        segments[sid] = {"segment_id":sid,"label":_text(s["label"],"label"),"role":role,"description":_text(s["description"],"description"),"needs":_strings(s["needs"],"needs"),"viewing_context":_text(s["viewing_context"],"viewing_context"),"inclusion_rationale":_text(s["inclusion_rationale"],"inclusion_rationale")}
        if not segments[sid]["needs"]: missing.append(f"{sid}.needs")
    profiles = {}
    for i, p in enumerate(raw_profiles):
        fields = {"profile_id","segment_id","dimension","finding","confidence","evidence_ids","implication","limitations"}
        if not isinstance(p, dict) or set(p) != fields: raise ValueError(f"perception_profiles[{i}]: invalid fields")
        pid = _text(p["profile_id"],"profile_id")
        if pid in profiles: raise ValueError(f"duplicate profile_id: {pid}")
        sid = _text(p["segment_id"],"segment_id")
        dim = _text(p["dimension"],"dimension")
        conf = _text(p["confidence"],"confidence")
        if sid not in segments: raise ValueError(f"{pid}: unknown segment {sid}")
        if dim not in DIMENSIONS or conf not in CONFIDENCE: raise ValueError(f"{pid}: invalid dimension/confidence")
        ids = _strings(p["evidence_ids"],"evidence_ids")
        if not ids: missing.append(f"{pid}.evidence_ids")
        profile_limits = _strings(p["limitations"],"limitations")
        if not profile_limits: missing.append(f"{pid}.limitations")
        profiles[pid] = {"profile_id":pid,"segment_id":sid,"dimension":dim,"finding":_text(p["finding"],"finding"),"confidence":conf,"evidence_ids":ids,"implication":_text(p["implication"],"implication"),"limitations":profile_limits}
    evidence = {}
    for i, e in enumerate(raw_evidence):
        fields = {"evidence_id","evidence_type","description","source_reference","collected_by","collected_at","segment_ids","limitations"}
        if not isinstance(e, dict) or set(e) != fields: raise ValueError(f"evidence[{i}]: invalid fields")
        eid = _text(e["evidence_id"],"evidence_id")
        if eid in evidence: raise ValueError(f"duplicate evidence_id: {eid}")
        typ = _text(e["evidence_type"],"evidence_type")
        if typ not in EVIDENCE_TYPES: raise ValueError(f"{eid}: invalid evidence_type")
        collector = _text(e["collected_by"],"collected_by")
        if collector not in team: raise ValueError(f"{eid}: collector not in team roster")
        segids = _strings(e["segment_ids"],"segment_ids")
        if any(s not in segments for s in segids): raise ValueError(f"{eid}: unknown segment reference")
        collected = e["collected_at"]
        if collected is not None:
            if not isinstance(collected,str) or not collected.strip(): raise ValueError(f"{eid}: collected_at must be ISO date/datetime or null")
            try:
                from datetime import date, datetime
                if len(collected) == 10: date.fromisoformat(collected)
                else:
                    parsed = datetime.fromisoformat(collected.replace("Z","+00:00"))
                    if parsed.utcoffset() is None: raise ValueError("timezone missing")
            except ValueError as exc: raise ValueError(f"{eid}: collected_at must be valid ISO date or timezone-aware datetime") from exc
        source_ref = e["source_reference"]
        if typ == "hypothesis":
            if source_ref is not None: raise ValueError(f"{eid}: hypothesis evidence cannot claim a source reference")
        else:
            source_ref = _text(source_ref, f"{eid}.source_reference")
        evidence_limits = _strings(e["limitations"],"limitations")
        if not evidence_limits: missing.append(f"{eid}.limitations")
        evidence[eid] = {"evidence_id":eid,"evidence_type":typ,"description":_text(e["description"],"description"),"source_reference":source_ref,"collected_by":collector,"collected_at":collected,"segment_ids":segids,"limitations":evidence_limits}
    for pid, p in profiles.items():
        for eid in p["evidence_ids"]:
            if eid not in evidence: raise ValueError(f"{pid}: unknown evidence {eid}")
            if p["segment_id"] not in evidence[eid]["segment_ids"]: raise ValueError(f"{pid}: evidence {eid} does not cover its segment")
        if not any(evidence[eid]["evidence_type"] != "hypothesis" for eid in p["evidence_ids"]):
            raise ValueError(f"{pid}: perception profile requires at least one non-hypothesis evidence record")
    hypotheses = {}
    for i, h in enumerate(raw_hypotheses):
        fields = {"hypothesis_id","statement","segment_ids","test_method","success_signal","status","owner_id"}
        if not isinstance(h, dict) or set(h) != fields: raise ValueError(f"hypotheses[{i}]: invalid fields")
        hid = _text(h["hypothesis_id"],"hypothesis_id")
        if hid in hypotheses: raise ValueError(f"duplicate hypothesis_id: {hid}")
        segids = _strings(h["segment_ids"],"segment_ids")
        if not segids or any(s not in segments for s in segids): raise ValueError(f"{hid}: invalid segment references")
        owner = _text(h["owner_id"],"owner_id")
        if owner not in team: raise ValueError(f"{hid}: owner not in team roster")
        status = _text(h["status"],"status")
        if status not in {"untested","testing","supported","rejected","inconclusive"}: raise ValueError(f"{hid}: invalid status")
        hypotheses[hid] = {"hypothesis_id":hid,"statement":_text(h["statement"],"statement"),"segment_ids":segids,"test_method":_text(h["test_method"],"test_method"),"success_signal":_text(h["success_signal"],"success_signal"),"status":status,"owner_id":owner}
    for p in profiles.values():
        if p["confidence"] in {"high","medium"} and not p["evidence_ids"]: missing.append(p["profile_id"] + ".evidence")
    synthesis = brief.get("synthesis")
    fields = {"key_insights","design_implications","unanswered_questions","risks"}
    if not isinstance(synthesis,dict) or set(synthesis)!=fields: raise ValueError("synthesis has invalid structure")
    summary = {k:_strings(synthesis[k],k) for k in fields}
    if not summary["unanswered_questions"]: missing.append("synthesis.unanswered_questions")
    warnings = []
    if any(p["confidence"] == "unknown" for p in profiles.values()): warnings.append("Some perception findings have unknown confidence.")
    if any(e["evidence_type"] == "hypothesis" for e in evidence.values()): warnings.append("Hypotheses are not empirical findings.")
    if any(s["role"] == "primary" for s in segments.values()) is False: missing.append("primary audience segment")
    if not evidence: missing.append("evidence")
    status = "NEEDS_INPUT" if not reviewed or missing else "OPEN_RESEARCH" if any(h["status"] in {"untested","testing","inconclusive"} for h in hypotheses.values()) else "READY_FOR_APPROVAL"
    decision = brief.get("decision")
    if decision is not None:
        if not isinstance(decision,dict) or set(decision)!={"status","approved_by","approved_at"}: raise ValueError("decision has invalid structure")
        if decision["status"] != "APPROVED" or decision["approved_by"] not in team or not isinstance(decision["approved_at"],str) or not decision["approved_at"].strip(): raise ValueError("decision requires APPROVED, roster member and timestamp")
        try:
            from datetime import date
            date.fromisoformat(decision["approved_at"][:10])
        except ValueError as exc: raise ValueError("decision.approved_at must start with a valid ISO date") from exc
        if status != "READY_FOR_APPROVAL": raise ValueError("cannot approve incomplete or open research")
        status = "LOCKED"
    payload = {"item_id":ITEM_ID,"project_id":project,"research_methodology":{"methods":methods,"sample_description":sample,"sampling_limitations":limitations,"collection_period":period},"segments":[segments[k] for k in sorted(segments)],"perception_profiles":[profiles[k] for k in sorted(profiles)],"evidence":[evidence[k] for k in sorted(evidence)],"hypotheses":[hypotheses[k] for k in sorted(hypotheses)],"synthesis":summary,"missing_inputs":sorted(set(missing)),"warnings":warnings,"status":status,"decision":decision}
    payload["audience_research_sha256"] = _digest(payload)
    return payload
def main() -> int:
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument("input",type=Path); parser.add_argument("-o","--output",type=Path)
    args=parser.parse_args()
    try:
        result=compile_audience_research(json.loads(args.input.read_text(encoding="utf-8")))
        rendered=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
        if args.output: args.output.write_text(rendered,encoding="utf-8")
        else: sys.stdout.write(rendered)
        return 0
    except (OSError,json.JSONDecodeError,ValueError) as exc:
        print(f"GEN-PROD-034 ERROR: {exc}",file=sys.stderr); return 2
if __name__=="__main__": raise SystemExit(main())
