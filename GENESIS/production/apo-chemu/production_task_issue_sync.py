#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Idempotently publish dispatcher task packets as GitHub Issues.

Only creates/updates issues carrying the stable production-task marker.
It never changes pipeline gate states, assigns humans, closes tasks, or approves work.
stdlib-only; Python 3.12+.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

API = "https://api.github.com"
MARKER = "<!-- production-task-id:{task_id} -->"


def marker_for(task_id: str) -> str:
    if not re.fullmatch(r"PT-[A-F0-9]{12}", task_id):
        raise ValueError(f"invalid task id: {task_id!r}")
    return MARKER.format(task_id=task_id)


def render_issue(task: dict[str, Any], source_sha: str) -> tuple[str, str]:
    task_id = task["task_id"]
    marker = marker_for(task_id)
    title = f"[Production] {task_id} — {task['product_title']} / {task['gate_id']} {task['gate_name']}"
    lines = [
        marker,
        "",
        f"**Product:** {task['product_id']} — {task['product_title']}",
        f"**Gate:** {task['gate_id']} — {task['gate_name']}",
        f"**Current gate state:** `{task['gate_status']}`",
        f"**Task type:** `{task['task_type']}`",
        f"**Action:** `{task['action']}`",
        f"**Suggested role:** `{task['owner_role']}`",
        f"**Depends on:** `{task.get('depends_on') or 'none'}`",
        "",
        "## Acceptance criteria",
    ]
    criteria = task.get("acceptance_criteria") or []
    lines.extend([f"- {x}" for x in criteria] or ["- Follow the gate checklist and attach verifiable evidence."])
    lines += ["", "## Expected outputs"]
    lines.extend([f"- `{x}`" for x in task.get("expected_outputs", [])] or ["- Evidence package and concise handoff report."])
    lines += ["", "## Existing evidence"]
    lines.extend([f"- `{x}`" for x in task.get("source_evidence", [])] or ["- None recorded."])
    lines += ["", "## Constraints"]
    lines.extend([f"- {x}" for x in task.get("constraints", [])])
    lines += [
        "",
        "## Provenance",
        f"- Source commit: `{source_sha}`",
        f"- Task packet ID: `{task_id}`",
        "",
        "> This issue is an execution handoff, not a gate approval. Do not mark a gate PASS or supply human sign-off. Update the production registry only through its authorized evidence-backed process.",
        "",
    ]
    return title, "\n".join(lines)


def plan_sync(tasks: list[dict[str, Any]], open_issues: list[dict[str, Any]], source_sha: str) -> list[dict[str, Any]]:
    existing: dict[str, dict[str, Any]] = {}
    for issue in open_issues:
        body = issue.get("body") or ""
        match = re.search(r"<!-- production-task-id:(PT-[A-F0-9]{12}) -->", body)
        if match:
            existing[match.group(1)] = issue
    actions = []
    for task in tasks:
        title, body = render_issue(task, source_sha)
        old = existing.get(task["task_id"])
        actions.append({
            "action": "update" if old else "create",
            "issue_number": old.get("number") if old else None,
            "task_id": task["task_id"],
            "title": title,
            "body": body,
        })
    return actions


def request_json(url: str, token: str, method: str = "GET", payload: dict[str, Any] | None = None) -> Any:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
        "Content-Type": "application/json",
        "User-Agent": "apo-chemu-production-task-sync",
    })
    with urllib.request.urlopen(req, timeout=20) as response:
        raw = response.read()
        return json.loads(raw.decode("utf-8")) if raw else {}


def sync(report_path: Path, repository: str, token: str, source_sha: str) -> dict[str, int]:
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
        raise ValueError("repository must be owner/name")
    report = json.loads(report_path.read_text(encoding="utf-8"))
    if report.get("mode") != "READ_ONLY_TASK_GENERATION":
        raise ValueError("unexpected dispatcher mode")
    if report.get("integrity_errors"):
        raise ValueError("refusing to publish tasks while integrity_errors are present")
    base = f"{API}/repos/{repository}"
    issues = request_json(base + "/issues?state=open&per_page=100", token)
    # Pull requests are also returned by the Issues endpoint; exclude them.
    open_issues = [x for x in issues if "pull_request" not in x]
    actions = plan_sync(report.get("tasks", []), open_issues, source_sha)
    counts = {"created": 0, "updated": 0}
    for action in actions:
        payload = {"title": action["title"], "body": action["body"]}
        if action["action"] == "update":
            request_json(f"{base}/issues/{action['issue_number']}", token, "PATCH", payload)
            counts["updated"] += 1
        else:
            request_json(base + "/issues", token, "POST", payload)
            counts["created"] += 1
    return counts


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, default=Path("production_tasks.json"))
    parser.add_argument("--repository", default=os.environ.get("GITHUB_REPOSITORY", ""))
    parser.add_argument("--source-sha", default=os.environ.get("GITHUB_SHA", "UNKNOWN"))
    args = parser.parse_args()
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        print("FATAL: GH_TOKEN or GITHUB_TOKEN is required", file=sys.stderr)
        return 2
    try:
        counts = sync(args.report, args.repository, token, args.source_sha)
    except (OSError, ValueError, KeyError, urllib.error.URLError, json.JSONDecodeError) as exc:
        print(f"FATAL: {exc}", file=sys.stderr)
        return 2
    print(f"Production task issues: created={counts['created']} updated={counts['updated']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
