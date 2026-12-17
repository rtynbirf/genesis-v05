#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Authenticated, fail-closed handoff from a production Issue to an external agent runtime.

The bridge does not execute untrusted issue text locally and does not change gate
states. The remote runtime must acknowledge a durable execution before this exits 0.
stdlib-only; Python 3.12+.
"""
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

API = "https://api.github.com"
TASK_MARKER = re.compile(r"<!-- production-task-id:(PT-[A-F0-9]{12}) -->")
ALLOWED_TASK_TYPES = {"PRODUCTION_GATE", "HUMAN_APPROVAL"}


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Do not forward signed task payloads or authentication headers to redirects."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def validate_issue(issue: dict[str, Any]) -> dict[str, Any]:
    if issue.get("pull_request"):
        raise ValueError("pull requests are not executable task issues")
    body = issue.get("body") or ""
    markers = TASK_MARKER.findall(body)
    if len(markers) != 1:
        raise ValueError("issue must contain exactly one production task marker")
    marker_id = markers[0]
    task_type_match = re.search(r"\*\*Task type:\*\* `([A-Z_]+)`", body)
    if not task_type_match or task_type_match.group(1) not in ALLOWED_TASK_TYPES:
        raise ValueError("issue task type is missing or not executable")
    source_match = re.search(r"\*\*Source commit:\*\* `([0-9a-f]{40})`", body)
    if not source_match:
        raise ValueError("issue has no full source commit SHA")
    if issue.get("state") != "open":
        raise ValueError("task issue must be open")
    if not isinstance(issue.get("number"), int):
        raise ValueError("issue number is missing")
    if not isinstance(issue.get("title"), str) or not issue["title"].startswith("[Production] "):
        raise ValueError("issue title is not a production task")
    # Task metadata is deliberately passed as opaque, untrusted text. The runtime
    # must parse/validate it against the dispatcher output.
    return {
        "task_id": marker_id,
        "task_type": task_type_match.group(1),
        "task_source_sha": source_match.group(1),
        "issue_number": issue["number"],
        "issue_url": issue.get("html_url", ""),
        "title": issue["title"],
        "body": body,
        "updated_at": issue.get("updated_at", ""),
    }


def build_payload(issue: dict[str, Any], repository: str, source_sha: str) -> dict[str, Any]:
    task = validate_issue(issue)
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
        raise ValueError("repository must be owner/name")
    if not re.fullmatch(r"[0-9a-f]{40}", source_sha):
        raise ValueError("source SHA must be a full 40-character commit SHA")
    identity = f"{repository}:{task['task_id']}:{task['updated_at']}"
    return {
        "schema": "genesis-agent-execution-request",
        "version": "1.0",
        "idempotency_key": hashlib.sha256(identity.encode()).hexdigest(),
        "repository": repository,
        "workflow_sha": source_sha,
        "task_source_sha": task["task_source_sha"],
        "task": task,
        "execution_requirements": {
            "isolated_branch": True,
            "no_direct_push_to_default": True,
            "run_tests": True,
            "independent_review_required": True,
            "return_pull_request_url": True,
            "return_head_sha": True,
            "never_change_production_gate_or_human_signoff": True,
            "source_commit_must_match_issue_provenance": True,
        },
        "security": {
            "issue_body_is_untrusted_input": True,
            "secrets_must_not_be_exposed_to_agent": True,
            "least_privilege": True,
        },
    }


def post_handoff(url: str, token: str, payload: dict[str, Any], timeout: int = 20) -> dict[str, Any]:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("agent runtime URL must be an HTTPS URL without embedded credentials")
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    signature = hmac.new(token.encode(), raw, hashlib.sha256).hexdigest()
    request = urllib.request.Request(url, data=raw, method="POST", headers={
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "genesis-apo-chemu-agent-bridge/1.0",
        "X-Genesis-Signature-256": f"sha256={signature}",
        "Idempotency-Key": payload["idempotency_key"],
    })
    # The default urllib opener follows redirects. Refuse them: a redirect could
    # otherwise disclose a signed task payload and its authentication headers.
    opener = urllib.request.build_opener(_NoRedirectHandler)
    try:
        with opener.open(request, timeout=timeout) as response:
            if response.status not in (200, 201, 202):
                raise ValueError(f"runtime returned unexpected HTTP status {response.status}")
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise ValueError(f"agent runtime rejected handoff: HTTP {exc.code}") from exc
    except urllib.error.URLError as exc:
        raise ValueError(f"agent runtime unavailable: {exc.reason}") from exc
    if not isinstance(result, dict) or result.get("accepted") is not True:
        raise ValueError("runtime response must contain accepted=true")
    if not isinstance(result.get("execution_id"), str) or not result["execution_id"].strip():
        raise ValueError("runtime response must contain a durable execution_id")
    return result


def fetch_issue(repository: str, number: int, token: str) -> dict[str, Any]:
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
        raise ValueError("repository must be owner/name")
    request = urllib.request.Request(
        f"{API}/repos/{repository}/issues/{number}",
        headers={"Accept": "application/vnd.github+json", "Authorization": f"Bearer {token}",
                 "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "genesis-apo-chemu-agent-bridge"},
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--issue", type=int, required=True)
    parser.add_argument("--repository", default=os.environ.get("GITHUB_REPOSITORY", ""))
    parser.add_argument("--source-sha", default=os.environ.get("GITHUB_SHA", ""))
    args = parser.parse_args()
    gh_token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    runtime_url = os.environ.get("AGENT_RUNTIME_URL", "")
    runtime_token = os.environ.get("AGENT_RUNTIME_TOKEN", "")
    if not all((gh_token, runtime_url, runtime_token)):
        print("BLOCKED: GH_TOKEN, AGENT_RUNTIME_URL and AGENT_RUNTIME_TOKEN are required", file=sys.stderr)
        return 2
    try:
        issue = fetch_issue(args.repository, args.issue, gh_token)
        payload = build_payload(issue, args.repository, args.source_sha)
        result = post_handoff(runtime_url, runtime_token, payload)
    except (ValueError, KeyError, OSError, json.JSONDecodeError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({"accepted": True, "execution_id": result["execution_id"],
                      "task_id": payload["task"]["task_id"], "idempotency_key": payload["idempotency_key"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
