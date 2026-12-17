#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Deterministic, read-only task dispatcher for the «А ПОЧЕМУ?» production pipeline.

It converts the first unmet production gate per episode into an actionable task
packet. It never edits PRODUCTION_PIPELINE.json, sets PASS, or fabricates sign-off.
stdlib-only; Python 3.12+.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

GATES = [f"G{i}" for i in range(8)]
VALID = {"PASS", "FAIL", "BLOCKED", "NOT_STARTED"}
ROLE = {
    "G0": "science_editor",
    "G1": "child_safety_specialist",
    "G2": "screenwriter_editor",
    "G3": "director_visual_lead",
    "G4": "sound_designer",
    "G5": "animatic_editor",
    "G6": "animation_postproduction",
    "G7": "release_producer",
}
ACTION = {
    "FAIL": "REPAIR_AND_REVALIDATE",
    "BLOCKED": "RESOLVE_BLOCKER",
    "NOT_STARTED": "PREPARE_GATE_INPUTS",
}
GATE_NAMES = {
    "G0": "Научная идея", "G1": "Безопасность", "G2": "Сценарий",
    "G3": "Режиссура", "G4": "Звук", "G5": "Аниматик",
    "G6": "Финальный выпуск", "G7": "Релиз",
}


def safe_evidence(root: Path, rel: Any) -> tuple[bool, str]:
    if not isinstance(rel, str) or not rel.strip():
        return False, "evidence path must be a non-empty string"
    candidate = (root / rel).resolve()
    base = root.resolve()
    if candidate != base and base not in candidate.parents:
        return False, "path escapes production root"
    if not candidate.is_file():
        return False, "missing file"
    if candidate.stat().st_size <= 0:
        return False, "empty file"
    return True, "present"


def _stable_id(product_id: str, gate: str, status: str, note: str) -> str:
    raw = "|".join((product_id, gate, status, note))
    return "PT-" + hashlib.sha256(raw.encode("utf-8")).hexdigest()[:12].upper()


def build_tasks(root: Path, pipeline_path: Path, source_sha: str = "LOCAL") -> dict[str, Any]:
    cfg = json.loads(pipeline_path.read_text(encoding="utf-8"))
    products = cfg.get("products")
    if not isinstance(products, dict) or not products:
        raise ValueError("pipeline.products must be a non-empty object")

    tasks: list[dict[str, Any]] = []
    integrity_errors: list[str] = []
    for product_id, product in sorted(products.items()):
        gates = product.get("gates")
        if not isinstance(gates, dict):
            integrity_errors.append(f"{product_id}: gates must be an object")
            continue

        first_unmet = None
        for index, gate_id in enumerate(GATES):
            gate = gates.get(gate_id)
            if not isinstance(gate, dict):
                integrity_errors.append(f"{product_id}/{gate_id}: missing gate object")
                first_unmet = (gate_id, index, {"status": "MISSING"})
                break
            status = gate.get("status")
            if status not in VALID:
                integrity_errors.append(f"{product_id}/{gate_id}: invalid status {status!r}")
                first_unmet = (gate_id, index, gate)
                break

            evidence = gate.get("evidence") or []
            checked = [safe_evidence(root, item) for item in evidence]
            if status == "PASS" and (not checked or not all(ok for ok, _ in checked)):
                reasons = [reason for ok, reason in checked if not ok]
                integrity_errors.append(
                    f"{product_id}/{gate_id}: PASS without valid evidence ({', '.join(reasons) or 'empty evidence'})"
                )
            if status != "PASS":
                first_unmet = (gate_id, index, gate)
                break

        if first_unmet is None:
            continue

        gate_id, index, gate = first_unmet
        status = gate.get("status", "MISSING")
        previous = GATES[:index]
        missing_signoffs = []
        for prior_id in previous:
            prior = gates.get(prior_id, {})
            note = str(prior.get("note", "")).lower()
            signoff_expected = any(token in note for token in (
                "sign-off", "signoff", "приёмк", "приемк", "обязателен", "обязательна"
            ))
            if signoff_expected and not prior.get("signoff"):
                missing_signoffs.append({
                    "gate": prior_id,
                    "role": ROLE[prior_id],
                    "reason": prior.get("note", "Human approval is required by the gate note"),
                })

        note = str(gate.get("note", ""))
        task = {
            "task_id": _stable_id(product_id, gate_id, status, note),
            "product_id": product_id,
            "product_title": product.get("title", ""),
            "gate_id": gate_id,
            "gate_name": GATE_NAMES[gate_id],
            "gate_status": status,
            "task_type": "HUMAN_APPROVAL" if missing_signoffs else "PRODUCTION_GATE",
            "action": "OBTAIN_REQUIRED_HUMAN_APPROVALS" if missing_signoffs else ACTION.get(status, "REPAIR_PIPELINE_RECORD"),
            "owner_role": "human_approver" if missing_signoffs else ROLE[gate_id],
            "depends_on": previous[-1] if previous else None,
            "blocked_by_signoffs": missing_signoffs,
            "source_evidence": gate.get("evidence", []),
            "expected_outputs": gate.get("expected_outputs", []),
            "acceptance_criteria": gate.get("acceptance_criteria", []),
            "gate_note": note,
            "constraints": [
                "Do not change gate status or create sign-off.",
                "Do not claim an artifact exists until the file is present and non-empty.",
                "Respect the gate checklist in PRODUCTION_GATES_G0_G7.md.",
                "Record changes through DECISIONS_LOG.md / ISSUES_LOG.md where required.",
                "Human approval remains human-owned; agents may prepare evidence only.",
            ],
            "source": {
                "pipeline": pipeline_path.name,
                "pipeline_version": str(cfg.get("version", "unknown")),
                "repository_commit": source_sha,
            },
        }
        tasks.append(task)

    return {
        "schema": "genesis-production-task-dispatch",
        "version": "1.0",
        "generated_at": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "mode": "READ_ONLY_TASK_GENERATION",
        "tasks": tasks,
        "integrity_errors": integrity_errors,
        "summary": {
            "products": len(products),
            "tasks": len(tasks),
            "human_approval_tasks": sum(t["task_type"] == "HUMAN_APPROVAL" for t in tasks),
            "production_tasks": sum(t["task_type"] == "PRODUCTION_GATE" for t in tasks),
            "integrity_errors": len(integrity_errors),
        },
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Production task dispatch",
        "",
        f"- Generated: `{report['generated_at']}`",
        f"- Mode: `{report['mode']}`",
        f"- Tasks: **{report['summary']['tasks']}**",
        f"- Human approval tasks: **{report['summary']['human_approval_tasks']}**",
        f"- Integrity errors: **{report['summary']['integrity_errors']}**",
        "",
    ]
    for task in report["tasks"]:
        lines += [
            f"## {task['task_id']} — {task['product_title']} / {task['gate_id']} {task['gate_name']}",
            "",
            f"- Type: `{task['task_type']}`",
            f"- Action: `{task['action']}`",
            f"- Owner role: `{task['owner_role']}`",
            f"- Current status: `{task['gate_status']}`",
            f"- Depends on: `{task['depends_on'] or 'none'}`",
        ]
        if task["blocked_by_signoffs"]:
            lines += ["", "### Required human approvals"]
            lines += [f"- {x['gate']}: {x['reason']}" for x in task["blocked_by_signoffs"]]
        if task["source_evidence"]:
            lines += ["", "### Current evidence"]
            lines += [f"- `{x}`" for x in task["source_evidence"]]
        lines += ["", "### Constraints"] + [f"- {x}" for x in task["constraints"]] + [""]
    if report["integrity_errors"]:
        lines += ["## Integrity errors", ""] + [f"- {x}" for x in report["integrity_errors"]]
    lines += ["> Generated tasks are recommendations for execution, not approvals or gate transitions.", ""]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    ap.add_argument("--pipeline", type=Path, default=None)
    ap.add_argument("--json-out", type=Path, default=Path("production_tasks.json"))
    ap.add_argument("--md-out", type=Path, default=Path("production_tasks.md"))
    args = ap.parse_args()
    pipeline = args.pipeline or args.root / "PRODUCTION_PIPELINE.json"
    try:
        report = build_tasks(args.root, pipeline, os.environ.get("GITHUB_SHA", "LOCAL"))
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"FATAL: {exc}", file=sys.stderr)
        return 2
    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    args.md_out.parent.mkdir(parents=True, exist_ok=True)
    args.json_out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.md_out.write_text(render_markdown(report), encoding="utf-8")
    print(render_markdown(report), end="")
    print(f"JSON: {args.json_out}\nMarkdown: {args.md_out}")
    return 1 if report["integrity_errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
