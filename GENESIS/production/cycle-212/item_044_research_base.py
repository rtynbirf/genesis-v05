#!/usr/bin/env python3
"""GEN-PROD-044: assemble a provenance-aware research base from completed dossiers."""
from __future__ import annotations
import argparse, hashlib, json, re, sys
from pathlib import Path
from datetime import date

ITEM_ID = "GEN-PROD-044"
HEX64 = re.compile(r"^[0-9a-f]{64}$")
ALLOWED_ITEMS = {f"GEN-PROD-{n:03d}" for n in range(31, 44)}
STATUSES = {"READY_FOR_APPROVAL", "LOCKED"}
RIGHTS = {"cleared", "licensed", "public_domain", "permission_pending", "restricted", "unknown"}
USES = {"research_only", "internal_reference", "production"}

def req(v, key):
    if not isinstance(v, str) or not v.strip():
        raise ValueError(f"{key}: non-empty string required")
    return v.strip()

def arr(v, key, empty=False):
    if not isinstance(v, list) or any(not isinstance(x, str) or not x.strip() for x in v):
        raise ValueError(f"{key}: string array required")
    out = [x.strip() for x in v]
    if len(out) != len(set(out)):
        raise ValueError(f"{key}: duplicate values")
    if not out and not empty:
        raise ValueError(f"{key}: at least one value required")
    return out

def compile_research_base(data: dict) -> dict:
    if not isinstance(data, dict):
        raise ValueError("brief must be an object")
    allowed = {"project_id", "review_completed", "team_member_ids", "research_packages", "open_questions", "decision"}
    if set(data) - allowed:
        raise ValueError("unknown brief fields")
    project_id = req(data.get("project_id"), "project_id")
    if not isinstance(data.get("review_completed"), bool):
        raise ValueError("review_completed must be boolean")
    team = set(arr(data.get("team_member_ids"), "team_member_ids"))
    packages = {}
    fields = {"package_id", "item_id", "title", "artifact_path", "artifact_sha256", "dossier_sha256",
              "status", "created_at", "reviewed_by", "source_ids", "evidence_types", "rights_status",
              "permitted_use", "limitations"}
    for p in data.get("research_packages", []):
        if not isinstance(p, dict) or set(p) != fields:
            raise ValueError("research package fields invalid")
        pid = req(p["package_id"], "package_id")
        if pid in packages:
            raise ValueError("duplicate package_id")
        item = req(p["item_id"], "item_id")
        if item not in ALLOWED_ITEMS:
            raise ValueError("package item_id must reference a research item from 031 to 043")
        for key in ("artifact_sha256", "dossier_sha256"):
            if not isinstance(p[key], str) or not HEX64.fullmatch(p[key]):
                raise ValueError(f"{key} must be a lowercase SHA-256 digest")
        artifact = Path(req(p["artifact_path"], "artifact_path"))
        if artifact.is_absolute() or ".." in artifact.parts:
            raise ValueError("artifact_path must be repository-relative and traversal-free")
        if p["status"] not in STATUSES:
            raise ValueError("only ready or locked dossiers can enter the research base")
        try:
            date.fromisoformat(req(p["created_at"], "created_at"))
        except ValueError:
            raise ValueError("created_at must be an ISO date")
        reviewer = req(p["reviewed_by"], "reviewed_by")
        if reviewer not in team:
            raise ValueError("reviewed_by must belong to team")
        source_ids = arr(p["source_ids"], "source_ids")
        evidence_types = arr(p["evidence_types"], "evidence_types")
        rights = p["rights_status"]
        use = p["permitted_use"]
        if rights not in RIGHTS or use not in USES:
            raise ValueError("invalid rights_status or permitted_use")
        if rights not in {"cleared", "licensed", "public_domain"} and use == "production":
            raise ValueError("unresolved rights block production use")
        if use == "research_only" and p["status"] == "LOCKED":
            raise ValueError("research-only package cannot be locked for production")
        packages[pid] = {**p, "title": req(p["title"], "title"),
                         "artifact_path": artifact.as_posix(), "source_ids": source_ids,
                         "evidence_types": evidence_types,
                         "limitations": arr(p["limitations"], "limitations", True)}
    questions = arr(data.get("open_questions", []), "open_questions", True)
    gaps = []
    if not data["review_completed"]: gaps.append("review_not_completed")
    if not packages: gaps.append("research_packages_missing")
    if any(p["status"] != "LOCKED" for p in packages.values()): gaps.append("packages_not_locked")
    if any(p["rights_status"] in {"unknown", "permission_pending", "restricted"} for p in packages.values()):
        gaps.append("rights_review_required")
    if any(p["permitted_use"] == "research_only" for p in packages.values()):
        gaps.append("research_only_packages")
    if questions: gaps.append("open_questions")
    status = "NEEDS_INPUT" if gaps else "READY_FOR_APPROVAL"
    decision = data.get("decision")
    approval = None
    if decision is not None:
        if not isinstance(decision, dict) or set(decision) != {"status", "approved_by", "approved_at"}:
            raise ValueError("decision fields invalid")
        if decision["status"] != "APPROVED" or decision["approved_by"] not in team:
            raise ValueError("human approval must be explicit and by a team member")
        try: date.fromisoformat(req(decision["approved_at"], "approved_at"))
        except ValueError: raise ValueError("approved_at must be an ISO date")
        if status != "READY_FOR_APPROVAL":
            raise ValueError("cannot approve incomplete research base")
        approval, status = decision, "LOCKED"
    ordered = [packages[k] for k in sorted(packages)]
    source_ids = sorted({sid for p in ordered for sid in p["source_ids"]})
    evidence = sorted({ev for p in ordered for ev in p["evidence_types"]})
    out = {"item_id": ITEM_ID, "project_id": project_id, "packages": ordered,
           "catalogue": {"package_count": len(ordered), "source_count": len(source_ids),
                         "source_ids": source_ids, "evidence_types": evidence,
                         "by_item": {item: sum(p["item_id"] == item for p in ordered)
                                     for item in sorted(ALLOWED_ITEMS)}},
           "gaps": sorted(gaps), "open_questions": questions,
           "warnings": ["Package metadata and declared digests are indexed; artifact bytes are not fetched or re-hashed by this compiler.",
                        "A package status is accepted as an upstream declaration, not independently re-certified.",
                        "Research-only permissions do not authorize production reuse.",
                        "Scientific, factual and licensing claims require their own source-level review."],
           "status": status, "approval": approval}
    canonical = json.dumps(out, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    out["research_base_sha256"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return out

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args(argv)
    try:
        result = compile_research_base(json.loads(args.input.read_text(encoding="utf-8")))
        rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
        if args.output: args.output.write_text(rendered, encoding="utf-8")
        else: print(rendered, end="")
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
