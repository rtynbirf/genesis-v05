#!/usr/bin/env python3
# Read-only production watcher: never edits gate status or fabricates sign-off.
import argparse, datetime as dt, json, os, sys
from pathlib import Path

GATES = [f"G{i}" for i in range(8)]
VALID = {"PASS", "FAIL", "BLOCKED", "NOT_STARTED"}

def evidence(base, rel):
    p = (base / rel).resolve()
    root = base.resolve()
    if p != root and root not in p.parents:
        return False, "path escapes production root"
    if not p.is_file():
        return False, "missing"
    if p.stat().st_size == 0:
        return False, "empty"
    return True, "present"

def build(root):
    cfg_path = root / "PRODUCTION_PIPELINE.json"
    if not cfg_path.is_file():
        raise ValueError("PRODUCTION_PIPELINE.json missing")
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    products = cfg.get("products")
    if not isinstance(products, dict) or not products:
        raise ValueError("pipeline.products must be a non-empty object")
    out = {
        "schema": "genesis-production-watch-report",
        "version": "1.0",
        "generated_at": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "pipeline_version": str(cfg.get("version", "unknown")),
        "mode": "READ_ONLY",
        "products": [],
        "integrity_errors": []
    }
    for pid, product in sorted(products.items()):
        gates = product.get("gates", {})
        item = {"product_id": pid, "title": product.get("title", ""),
                "gates": [], "approval_gaps": [], "next_gate": None,
                "next_action": None, "completion": "IN_PROGRESS"}
        for gid in GATES:
            gate = gates.get(gid, {})
            status = gate.get("status", "MISSING")
            if status not in VALID:
                out["integrity_errors"].append(f"{pid}/{gid}: invalid/missing status {status!r}")
            ev = []
            for rel in gate.get("evidence") or []:
                ok, reason = evidence(root, rel) if isinstance(rel, str) else (False, "not a string")
                ev.append({"path": rel, "ok": ok, "reason": reason})
            if status == "PASS" and (not ev or any(not x["ok"] for x in ev)):
                out["integrity_errors"].append(f"{pid}/{gid}: PASS without valid evidence")
            signoff = gate.get("signoff")
            if status == "PASS" and not signoff:
                item["approval_gaps"].append(gid)
            item["gates"].append({
                "gate_id": gid, "status": status, "evidence": ev,
                "human_signoff": signoff,
                "human_signoff_pending": status == "PASS" and not signoff,
                "note": gate.get("note", "")
            })
            if item["next_gate"] is None and status != "PASS":
                item["next_gate"] = gid
                item["next_action"] = {
                    "FAIL": "REPAIR_AND_REVALIDATE",
                    "BLOCKED": "RESOLVE_BLOCKER",
                    "NOT_STARTED": "PREPARE_GATE_INPUTS"
                }.get(status, "REPAIR_PIPELINE_RECORD")
        if item["next_gate"] is None:
            item["completion"] = "ALL_GATES_PASS_PENDING_FINAL_AUDIT"
            item["next_action"] = "RUN_FINAL_RELEASE_AUDIT"
        out["products"].append(item)
    out["summary"] = {
        "products": len(out["products"]),
        "gates_total": sum(len(p["gates"]) for p in out["products"]),
        "gates_pass": sum(g["status"] == "PASS" for p in out["products"] for g in p["gates"]),
        "human_signoffs_pending": sum(len(p["approval_gaps"]) for p in out["products"]),
        "integrity_errors": len(out["integrity_errors"]),
        "next_actions": [{"product_id": p["product_id"], "gate": p["next_gate"], "action": p["next_action"]}
                         for p in out["products"] if p["next_action"]]
    }
    return out

def summary(report):
    s = report["summary"]
    lines = [
        "## GENESIS production watch — read-only audit", "",
        f"- Generated: `{report['generated_at']}`",
        f"- Pipeline version: `{report['pipeline_version']}`",
        f"- Products: **{s['products']}** · PASS: **{s['gates_pass']}/{s['gates_total']}**",
        f"- Integrity errors: **{s['integrity_errors']}**",
        f"- Human sign-offs pending: **{s['human_signoffs_pending']}**", "",
        "| Product | Next gate | Action | Completion |", "|---|---:|---|---|"
    ]
    for p in report["products"]:
        lines.append(f"| {p['product_id']} — {p['title']} | {p['next_gate'] or '—'} | {p['next_action'] or '—'} | {p['completion']} |")
    if report["integrity_errors"]:
        lines += ["", "### Integrity errors"] + [f"- {e}" for e in report["integrity_errors"]]
    pending = [f"{p['product_id']}: {', '.join(p['approval_gaps'])}" for p in report["products"] if p["approval_gaps"]]
    if pending:
        lines += ["", "### Human sign-offs pending"] + [f"- {x}" for x in pending]
    lines += ["", "> Read-only: this job does not create media, change gate statuses, or provide human approval."]
    return "\n".join(lines) + "\n"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    ap.add_argument("--output", type=Path, default=Path("production_watch_report.json"))
    args = ap.parse_args()
    try:
        report = build(args.root)
    except Exception as exc:
        print(f"FATAL: {exc}", file=sys.stderr)
        return 2
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    rendered = summary(report)
    target = os.environ.get("GITHUB_STEP_SUMMARY")
    if target:
        with open(target, "a", encoding="utf-8") as f:
            f.write(rendered)
    print(rendered, end="")
    print(f"JSON report: {output}")
    return 1 if report["integrity_errors"] else 0

if __name__ == "__main__":
    raise SystemExit(main())
