#!/usr/bin/env python3
"""GEN-PROD-039: compile a rights-aware, source-linked visual reference dossier."""
from __future__ import annotations
import argparse, hashlib, json, sys
from pathlib import Path
from typing import Any

ITEM_ID = "GEN-PROD-039"
ACCESS = {"available", "restricted", "unavailable", "not_checked"}
RIGHTS = {"documented_public_domain", "documented_license", "documented_permission", "user_supplied", "permission_required", "unknown", "prohibited"}
CLEARED = {"documented_public_domain", "documented_license", "documented_permission", "user_supplied"}
MEDIA = {"image", "video", "film_frame", "artwork", "photograph", "design", "other"}
PURPOSE = {"composition", "palette", "lighting", "texture", "shape_language", "camera", "motion", "typography", "character_design", "environment", "mood", "general"}
USE = {"research_only", "production_candidate", "approved_use", "rejected"}
VISUAL_FIELDS = {"composition", "palette", "lighting", "texture", "shape_language", "camera", "motion", "typography", "character_design", "environment", "mood"}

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

def compile_visual_references(b: dict) -> dict:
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
    context_fields = {"format", "visual_direction", "intended_uses", "delivery_formats"}
    if not isinstance(ctx, dict) or set(ctx) != context_fields:
        raise ValueError("context fields invalid")
    context = {"format": required(ctx["format"], "format"), "visual_direction": required(ctx["visual_direction"], "visual_direction"),
               "intended_uses": strings(ctx["intended_uses"], "intended_uses"),
               "delivery_formats": strings(ctx["delivery_formats"], "delivery_formats")}
    source_fields = {"source_id", "title", "creator", "work_title", "year", "reference", "access_status", "rights_status", "rights_basis", "license", "attribution", "limitations", "reviewed_by"}
    sources = {}
    for s in b.get("sources", []):
        if not isinstance(s, dict) or set(s) != source_fields:
            raise ValueError("source fields invalid")
        sid = required(s["source_id"], "source_id")
        if sid in sources:
            raise ValueError("duplicate source " + sid)
        for key in ("title", "creator", "work_title", "year"):
            required(s[key], "source " + key)
        if s["access_status"] not in ACCESS:
            raise ValueError("invalid source access_status")
        if s["rights_status"] not in RIGHTS:
            raise ValueError("invalid rights_status")
        reviewer = required(s["reviewed_by"], "reviewed_by")
        if reviewer not in team:
            raise ValueError("source reviewer not in team roster")
        if s["reference"] is not None and (not isinstance(s["reference"], str) or not s["reference"].strip()):
            raise ValueError("invalid source reference")
        basis = required(s["rights_basis"], "rights_basis")
        if s["rights_status"] in CLEARED and len(basis) < 12:
            raise ValueError("documented rights require a meaningful rights_basis")
        if s["rights_status"] == "prohibited" and s["access_status"] == "available":
            raise ValueError("prohibited source cannot be marked available")
        limitations = strings(s["limitations"], "source limitations")
        sources[sid] = {**s, "source_id": sid, "rights_basis": basis, "limitations": limitations}
    reference_fields = {"reference_id", "source_id", "media_type", "purpose", "visual_attributes", "tags", "use_status", "learn_from", "avoid_copying", "adaptation_notes", "owner_id"}
    references = {}
    for r in b.get("references", []):
        if not isinstance(r, dict) or set(r) != reference_fields:
            raise ValueError("visual reference fields invalid")
        rid = required(r["reference_id"], "reference_id")
        if rid in references:
            raise ValueError("duplicate reference " + rid)
        sid = required(r["source_id"], "source_id")
        if sid not in sources or sources[sid]["access_status"] != "available":
            raise ValueError("visual reference requires an available source")
        if r["media_type"] not in MEDIA or r["purpose"] not in PURPOSE or r["use_status"] not in USE:
            raise ValueError("invalid reference media_type, purpose or use_status")
        attrs = r["visual_attributes"]
        if not isinstance(attrs, dict) or set(attrs) != VISUAL_FIELDS:
            raise ValueError("visual_attributes fields invalid")
        attrs_out = {k: strings(attrs[k], "visual_attributes." + k, True) for k in sorted(VISUAL_FIELDS)}
        if not any(attrs_out.values()):
            raise ValueError("at least one visual attribute is required")
        tags = strings(r["tags"], "tags")
        learn = strings(r["learn_from"], "learn_from")
        avoid = strings(r["avoid_copying"], "avoid_copying")
        if set(learn) & set(avoid):
            raise ValueError("learn_from and avoid_copying must be distinct")
        owner = required(r["owner_id"], "owner_id")
        if owner not in team:
            raise ValueError("reference owner not in team roster")
        rights = sources[sid]["rights_status"]
        if r["use_status"] in {"production_candidate", "approved_use"} and rights not in CLEARED:
            raise ValueError("production use requires documented rights status")
        if r["use_status"] == "approved_use" and sources[sid]["access_status"] != "available":
            raise ValueError("approved use requires available source")
        if r["use_status"] != "rejected" and rights == "prohibited":
            raise ValueError("prohibited source must be rejected")
        references[rid] = {**r, "reference_id": rid, "source_id": sid, "visual_attributes": attrs_out,
                           "tags": tags, "learn_from": learn, "avoid_copying": avoid,
                           "adaptation_notes": required(r["adaptation_notes"], "adaptation_notes")}
    questions = strings(b.get("open_questions", []), "open_questions", True)
    gaps = []
    if not b["review_completed"]:
        gaps.append("review_completed")
    if not sources:
        gaps.append("sources")
    if not references:
        gaps.append("references")
    if any(s["access_status"] != "available" for s in sources.values()):
        gaps.append("source_access")
    unresolved_rights = any(s["rights_status"] in {"unknown", "permission_required"} for s in sources.values())
    if questions or unresolved_rights or any(r["use_status"] == "production_candidate" for r in references.values()):
        open_work = True
    else:
        open_work = False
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
            raise ValueError("cannot approve incomplete or open visual reference dossier")
        status, approval = "LOCKED", decision
    out = {"item_id": ITEM_ID, "project_id": project, "context": context,
           "sources": [sources[k] for k in sorted(sources)],
           "references": [references[k] for k in sorted(references)],
           "counts": {"sources": len(sources), "references": len(references),
                      "by_use_status": {k: sum(r["use_status"] == k for r in references.values()) for k in sorted(USE)}},
           "gaps": sorted(set(gaps)), "open_questions": questions,
           "warnings": [
               "A visual reference is an analytical input, not permission to reproduce its protected expression.",
               "Rights labels and supplied documents are not independently authenticated or legally adjudicated by this compiler.",
               "Production use requires project-specific rights review, attribution and license-scope verification outside this compiler.",
               "Adaptation notes must identify transferable principles and explicitly avoid copying distinctive protected expression.",
               "Source access does not imply reproduction rights."
           ], "status": status, "approval": approval}
    out["visual_reference_sha256"] = hashlib.sha256(json.dumps(out, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return out

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("-o", "--output", type=Path)
    a = p.parse_args(argv)
    try:
        result = compile_visual_references(json.loads(a.input.read_text(encoding="utf-8")))
        raw = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
        if a.output:
            a.output.write_text(raw, encoding="utf-8")
        else:
            sys.stdout.write(raw)
        return 0
    except (OSError, json.JSONDecodeError, ValueError) as e:
        print("GEN-PROD-039 ERROR:", e, file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
