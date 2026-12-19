#!/usr/bin/env python3
# Read-only production watcher. It never mutates registry or evidence.
import argparse
import datetime as dt
import json
import os
import sys
from pathlib import Path

GATES = [f"G{i}" for i in range(8)]
VALID = {"PASS", "FAIL", "BLOCKED", "NOT_STARTED"}


def inspect_evidence(root, rel, boundary=None):
    if not isinstance(rel, str) or not rel.strip():
        return {"path": rel, "ok": False, "reason": "path must be a non-empty string"}
    candidate = (root / rel).resolve()
    trust_root = Path(boundary or root).resolve()
    if candidate != trust_root and trust_root not in candidate.parents:
        return {"path": rel, "ok": False, "reason": "path escapes repository root"}
    if not candidate.is_file():
        return {"path": rel, "ok": False, "reason": "missing"}
    if candidate.stat().st_size == 0:
        return {"path": rel, "ok": False, "reason": "empty"}
    return {"path": rel, "ok": True, "reason": "present"}


def build(root):
    root = Path(root).resolve()
    cfg_path = root / "PRODUCTION_PIPELINE.json"
    if not cfg_path.is_file():
        raise ValueError("PRODUCTION_PIPELINE.json missing")
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    if not isinstance(cfg, dict):
        raise ValueError("pipeline root must be an object")
    products = cfg.get("products")
    if not isinstance(products, dict) or not products:
        raise ValueError("pipeline.products must be a non-empty object")

    # Evidence may legitimately reference repository-level build scripts.
    # The security boundary is the repository root, not this production subfolder.
    repo_root = root.parents[2] if (
        root.name == "apo-chemu" and root.parent.name == "production"
        and root.parent.parent.name == "GENESIS"
    ) else root

    report = {
        "schema": "genesis-production-watch-report",
        "version": "1.1",
        "generated_at": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "pipeline_version": str(cfg.get("version", "unknown")),
        "mode": "READ_ONLY",
        "products": [],
        "integrity_errors": [],
    }

    for pid, product in sorted(products.items()):
        if not isinstance(product, dict):
            report["integrity_errors"].append(f"{pid}: product record must be an object")
            product = {}
        gates = product.get("gates")
        if not isinstance(gates, dict):
            report["integrity_errors"].append(f"{pid}: gates must be an object")
            gates = {}
        item = {
            "product_id": pid, "title": product.get("title", ""),
            "gates": [], "approval_gaps": [], "next_gate": None,
            "next_action": None, "completion": "IN_PROGRESS",
        }
        previous_all_pass = True
        for gid in GATES:
            gate = gates.get(gid)
            if not isinstance(gate, dict):
                gate = {}
            status = gate.get("status", "MISSING")
            if status not in VALID:
                report["integrity_errors"].append(f"{pid}/{gid}: invalid/missing status {status!r}")
            raw_evidence = gate.get("evidence", [])
            if raw_evidence is None:
                raw_evidence = []
            if not isinstance(raw_evidence, list):
                report["integrity_errors"].append(f"{pid}/{gid}: evidence must be a list")
                raw_evidence = []
            evidence_results = [inspect_evidence(root, rel, repo_root) for rel in raw_evidence]
            for ev in evidence_results:
                if not ev["ok"]:
                    report["integrity_errors"].append(
                        f"{pid}/{gid}: evidence {ev['path']!r}: {ev['reason']}"
                    )
            if status in {"PASS", "FAIL", "BLOCKED"} and not evidence_results:
                report["integrity_errors"].append(f"{pid}/{gid}: {status} requires evidence")
            if status == "PASS":
                if evidence_results and not all(ev["ok"] for ev in evidence_results):
                    report["integrity_errors"].append(f"{pid}/{gid}: PASS has invalid evidence")
                if not previous_all_pass:
                    report["integrity_errors"].append(f"{pid}/{gid}: PASS after a skipped/non-PASS gate")
                if not gate.get("date") or not gate.get("who"):
                    report["integrity_errors"].append(f"{pid}/{gid}: PASS requires date and who")
            signoff = gate.get("signoff")
            if status == "PASS" and not signoff:
                item["approval_gaps"].append(gid)
            item["gates"].append({
                "gate_id": gid, "status": status, "evidence": evidence_results,
                "human_signoff": signoff,
                "human_signoff_pending": status == "PASS" and not signoff,
                "note": gate.get("note", ""),
            })
            if item["next_gate"] is None and status != "PASS":
                item["next_gate"] = gid
                item["next_action"] = {
                    "FAIL": "REPAIR_AND_REVALIDATE",
                    "BLOCKED": "RESOLVE_BLOCKER",
                    "NOT_STARTED": "PREPARE_GATE_INPUTS",
                }.get(status, "REPAIR_PIPELINE_RECORD")
            previous_all_pass = previous_all_pass and status == "PASS"

        if item["next_gate"] is None:
            item["completion"] = "ALL_GATES_PASS_PENDING_FINAL_AUDIT"
            item["next_action"] = "RUN_FINAL_RELEASE_AUDIT"
        report["products"].append(item)

    report["summary"] = {
        "products": len(report["products"]),
        "gates_total": sum(len(p["gates"]) for p in report["products"]),
        "gates_pass": sum(g["status"] == "PASS" for p in report["products"] for g in p["gates"]),
        "human_signoffs_pending": sum(len(p["approval_gaps"]) for p in report["products"]),
        "integrity_errors": len(report["integrity_errors"]),
        "next_actions": [
            {"product_id": p["product_id"], "gate": p["next_gate"], "action": p["next_action"]}
            for p in report["products"] if p["next_action"]
        ],
    }
    return report


def render_summary(report):
    s = report["summary"]
    lines = [
        "## GENESIS production watch — read-only audit", "",
        f"- Generated: `{report['generated_at']}`",
        f"- Pipeline version: `{report['pipeline_version']}`",
        f"- Products: **{s['products']}** · PASS: **{s['gates_pass']}/{s['gates_total']}**",
        f"- Integrity errors: **{s['integrity_errors']}**",
        f"- Human sign-offs pending: **{s['human_signoffs_pending']}**", "",
        "| Product | Next gate | Action | Completion |", "|---|---:|---|---|",
    ]
    for p in report["products"]:
        lines.append(f"| {p['product_id']} — {p['title']} | {p['next_gate'] or '—'} | {p['next_action'] or '—'} | {p['completion']} |")
    if report["integrity_errors"]:
        lines += ["", "### Integrity errors"] + [f"- {e}" for e in report["integrity_errors"]]
    pending = [f"{p['product_id']}: {', '.join(p['approval_gaps'])}" for p in report["products"] if p["approval_gaps"]]
    if pending:
        lines += ["", "### Human sign-offs pending"] + [f"- {x}" for x in pending]
    lines += ["", "> READ_ONLY: no production status, evidence, or human approval is modified."]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--output", type=Path, default=Path("production_watch_report.json"))
    args = parser.parse_args()
    try:
        report = build(args.root)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"FATAL: {exc}", file=sys.stderr)
        return 2
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    rendered = render_summary(report)
    target = os.environ.get("GITHUB_STEP_SUMMARY")
    if target:
        with open(target, "a", encoding="utf-8") as stream:
            stream.write(rendered)
    print(rendered, end="")
    print(f"JSON report: {output}")
    return 3 if report["integrity_errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
