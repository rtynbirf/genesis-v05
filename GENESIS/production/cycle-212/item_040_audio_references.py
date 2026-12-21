#!/usr/bin/env python3
"""GEN-PROD-040: compile a rights-aware sound and music reference dossier."""
from __future__ import annotations
import argparse, hashlib, json, sys
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

ITEM_ID = "GEN-PROD-040"
KINDS = {"music", "sound_effect", "ambience", "voice", "foley", "field_recording", "other"}
RIGHTS = {"cleared", "licensed", "public_domain", "permission_pending", "restricted", "unknown", "not_applicable"}
CLEARED = {"cleared", "licensed", "public_domain"}
USES = {"internal_research", "temp_track", "edit_reference", "sound_design", "final_score", "distribution"}
STATUSES = {"research_only", "production_candidate", "approved_use", "rejected"}

def required(v: Any, key: str) -> str:
    if not isinstance(v, str) or not v.strip():
        raise ValueError(f"{key}: non-empty string required")
    return v.strip()

def strings(v: Any, key: str, allow_empty: bool = False) -> list[str]:
    if not isinstance(v, list) or any(not isinstance(x, str) or not x.strip() for x in v):
        raise ValueError(f"{key}: string array required")
    out = [x.strip() for x in v]
    if len(out) != len(set(out)):
        raise ValueError(f"{key}: duplicate values")
    if not out and not allow_empty:
        raise ValueError(f"{key}: at least one value required")
    return out

def compile_audio_references(b: dict) -> dict:
    if not isinstance(b, dict):
        raise ValueError("brief must be an object")
    allowed = {"project_id", "review_completed", "team_member_ids", "context", "sources", "references", "open_questions", "decision"}
    if set(b) - allowed:
        raise ValueError("unknown fields: " + str(sorted(set(b) - allowed)))
    project = required(b.get("project_id"), "project_id")
    if not isinstance(b.get("review_completed"), bool):
        raise ValueError("review_completed must be boolean")
    team_list = strings(b.get("team_member_ids"), "team_member_ids")
    team = set(team_list)
    ctx = b.get("context")
    context_fields = {"format", "sound_direction", "intended_uses", "delivery_formats"}
    if not isinstance(ctx, dict) or set(ctx) != context_fields:
        raise ValueError("context fields invalid")
    context = {"format": required(ctx["format"], "format"), "sound_direction": required(ctx["sound_direction"], "sound_direction"),
               "intended_uses": strings(ctx["intended_uses"], "intended_uses"),
               "delivery_formats": strings(ctx["delivery_formats"], "delivery_formats")}
    source_fields = {"source_id", "title", "creator", "work_title", "source_url", "source_type", "kind", "date_created", "accessed_at", "access_status",
                     "composition_rights", "recording_rights", "composition_license", "recording_license", "composition_attribution", "recording_attribution", "permitted_uses", "territory", "expiry_date",
                     "restrictions", "technical_profile", "relevance_note", "reviewer_id", "owner_id"}
    sources = {}
    for s in b.get("sources", []):
        if not isinstance(s, dict) or set(s) != source_fields:
            raise ValueError("source fields invalid")
        sid = required(s["source_id"], "source_id")
        if sid in sources:
            raise ValueError("duplicate source_id")
        for key in ("title", "creator", "work_title", "source_type", "date_created", "accessed_at", "territory", "expiry_date"):
            required(s[key], key)
        url = s["source_url"]
        if not isinstance(url, str) or urlsplit(url).scheme not in {"https", "http"} or not urlsplit(url).hostname:
            raise ValueError("source_url must be an absolute http(s) URL")
        if s["kind"] not in KINDS:
            raise ValueError("invalid audio reference kind")
        if s["access_status"] not in {"available", "restricted", "unavailable", "not_checked"}:
            raise ValueError("invalid source access_status")
        if s["reviewer_id"] not in team or s["owner_id"] not in team:
            raise ValueError("reviewer and owner must belong to team")
        comp, rec = s["composition_rights"], s["recording_rights"]
        if comp not in RIGHTS or rec not in RIGHTS:
            raise ValueError("invalid composition or recording rights status")
        if s["kind"] == "music" and comp == "not_applicable":
            raise ValueError("music requires composition rights assessment")
        if s["kind"] != "music" and comp not in {"not_applicable", "unknown", "permission_pending"}:
            raise ValueError("composition rights must be not_applicable for non-music references")
        if s["kind"] == "music" and rec == "not_applicable":
            raise ValueError("music requires recording rights assessment")
        if s["kind"] != "music" and rec == "not_applicable":
            raise ValueError("sound recordings require recording rights assessment")
        for label, status, field in (("composition", comp, "composition_license"), ("recording", rec, "recording_license")):
            if status in CLEARED and len(required(s[field], field)) < 8:
                raise ValueError(f"{label} rights require a separate documented license or basis")
        required(s["composition_attribution"], "composition_attribution")
        required(s["recording_attribution"], "recording_attribution")
        uses = strings(s["permitted_uses"], "permitted_uses", True)
        if set(uses) - USES:
            raise ValueError("invalid permitted use")
        rights_clear = (comp in CLEARED or comp == "not_applicable") and rec in CLEARED
        if not rights_clear and any(x != "internal_research" for x in uses):
            raise ValueError("unresolved rights permit internal_research only")
        if s["access_status"] != "available" and any(x != "internal_research" for x in uses):
            raise ValueError("unavailable source permits internal_research only")
        if rights_clear and not uses:
            raise ValueError("documented rights require at least one permitted use")
        if comp in {"restricted", "permission_pending", "unknown"} or rec in {"restricted", "permission_pending", "unknown"}:
            if comp == "restricted" or rec == "restricted":
                if uses:
                    raise ValueError("restricted reference cannot have permitted uses")
        restrictions = strings(s["restrictions"], "restrictions", True)
        tech = s["technical_profile"]
        tech_fields = {"duration", "sample_rate", "channels", "tempo_bpm", "mood", "instrumentation", "sonic_tags"}
        if not isinstance(tech, dict) or set(tech) != tech_fields:
            raise ValueError("technical_profile fields invalid")
        for key in ("duration", "sample_rate", "channels"):
            required(tech[key], "technical_profile." + key)
        for key in ("mood", "instrumentation", "sonic_tags"):
            tech[key] = strings(tech[key], "technical_profile." + key, True)
        tempo = tech["tempo_bpm"]
        if tempo is not None and (isinstance(tempo, bool) or not isinstance(tempo, (int, float)) or tempo <= 0):
            raise ValueError("tempo_bpm must be positive numeric or null")
        sources[sid] = {**s, "permitted_uses": uses, "restrictions": restrictions, "technical_profile": tech}
    refs = {}
    source_gaps = []
    rights_gaps = []
    ref_fields = {"reference_id", "source_id", "purpose", "intended_use", "emotional_function", "learn_from", "avoid_copying", "adaptation_notes", "use_status"}
    for r in b.get("references", []):
        if not isinstance(r, dict) or set(r) != ref_fields:
            raise ValueError("audio reference fields invalid")
        rid = required(r["reference_id"], "reference_id")
        if rid in refs:
            raise ValueError("duplicate reference_id")
        sid = required(r["source_id"], "source_id")
        if sid not in sources:
            if b["sources"]:
                raise ValueError("reference points to unknown source")
            source_gaps.append(f"{rid}:sources_empty")
            continue
        if r["use_status"] not in STATUSES:
            raise ValueError("invalid use_status")
        purpose = required(r["purpose"], "purpose")
        intended_use = required(r["intended_use"], "intended_use")
        if intended_use not in USES:
            raise ValueError("invalid intended_use")
        learn = strings(r["learn_from"], "learn_from")
        avoid = strings(r["avoid_copying"], "avoid_copying")
        if set(learn) & set(avoid):
            raise ValueError("learn_from and avoid_copying must be distinct")
        rights = sources[sid]
        unresolved_rights = (rights["composition_rights"] in {"unknown", "permission_pending", "restricted"} or rights["recording_rights"] in {"unknown", "permission_pending", "restricted"} or rights["access_status"] != "available")
        if intended_use not in rights["permitted_uses"]:
            if unresolved_rights:
                rights_gaps.append(f"{rid}:intended_use_not_permitted")
            else:
                raise ValueError("reference intended_use is not permitted by its source rights record")
        clear = (rights["composition_rights"] in CLEARED or rights["composition_rights"] == "not_applicable") and rights["recording_rights"] in CLEARED
        if r["use_status"] in {"production_candidate", "approved_use"} and not clear:
            if unresolved_rights:
                rights_gaps.append(f"{rid}:production_use_rights_not_cleared")
            else:
                raise ValueError("production use requires cleared composition and recording rights")
        if r["use_status"] in {"production_candidate", "approved_use"} and rights["access_status"] != "available":
            raise ValueError("production use requires an available source")
        if r["use_status"] != "rejected" and (rights["composition_rights"] == "restricted" or rights["recording_rights"] == "restricted"):
            rights_gaps.append(f"{rid}:restricted_source_not_rejected")
        refs[rid] = {**r, "reference_id": rid, "source_id": sid, "purpose": purpose, "intended_use": intended_use, "learn_from": learn, "avoid_copying": avoid,
                     "emotional_function": required(r["emotional_function"], "emotional_function"),
                     "adaptation_notes": required(r["adaptation_notes"], "adaptation_notes")}
    questions = strings(b.get("open_questions", []), "open_questions", True)
    gaps = []
    if not b["review_completed"]:
        gaps.append("review_completed")
    if not sources:
        gaps.append("sources")
    if not refs:
        gaps.append("references")
    unresolved = any(s["composition_rights"] in {"unknown", "permission_pending", "restricted"} or s["recording_rights"] in {"unknown", "permission_pending", "restricted"} for s in sources.values())
    if unresolved:
        gaps.append("rights_clearance")
    if any(s["access_status"] != "available" for s in sources.values()):
        gaps.append("source_access")
    gaps.extend(source_gaps)
    gaps.extend(rights_gaps)
    open_work = bool(questions) or any(r["use_status"] == "production_candidate" for r in refs.values())
    status = "NEEDS_INPUT" if gaps else ("OPEN_ANALYSIS" if open_work else "READY_FOR_APPROVAL")
    decision = b.get("decision")
    approval = None
    if decision is not None:
        if not isinstance(decision, dict) or set(decision) != {"status", "approved_by", "approved_at"} or decision["status"] != "APPROVED" or decision["approved_by"] not in team:
            raise ValueError("invalid human approval")
        from datetime import date
        try:
            date.fromisoformat(decision["approved_at"][:10])
        except (ValueError, TypeError):
            raise ValueError("approved_at must contain ISO date")
        if status != "READY_FOR_APPROVAL":
            raise ValueError("cannot approve incomplete or rights-blocked audio reference dossier")
        status, approval = "LOCKED", decision
    out = {"item_id": ITEM_ID, "project_id": project, "context": context,
           "sources": [sources[k] for k in sorted(sources)], "references": [refs[k] for k in sorted(refs)],
           "counts": {"sources": len(sources), "references": len(refs),
                      "by_kind": {k: sum(s["kind"] == k for s in sources.values()) for k in sorted(KINDS)},
                      "by_use_status": {k: sum(r["use_status"] == k for r in refs.values()) for k in sorted(STATUSES)}},
           "gaps": sorted(set(gaps)), "open_questions": questions,
           "warnings": [
               "Composition rights and sound-recording/master rights are separate and must both be assessed for music.",
               "A source URL or declared rights status is not proof of permission; retain the underlying license or permission record.",
               "A reference is not automatically authorized for temp-track, adaptation, synchronization, distribution or public performance.",
               "Do not copy or commit third-party audio files into the repository without authorization.",
               "This compiler catalogs metadata and does not play, download, fingerprint or independently authenticate audio."
           ], "status": status, "approval": approval}
    out["audio_reference_sha256"] = hashlib.sha256(json.dumps(out, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return out

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("-o", "--output", type=Path)
    a = p.parse_args(argv)
    try:
        result = compile_audio_references(json.loads(a.input.read_text(encoding="utf-8")))
        raw = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
        if a.output:
            a.output.write_text(raw, encoding="utf-8")
        else:
            sys.stdout.write(raw)
        return 0
    except (OSError, json.JSONDecodeError, ValueError) as e:
        print("GEN-PROD-040 ERROR:", e, file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
