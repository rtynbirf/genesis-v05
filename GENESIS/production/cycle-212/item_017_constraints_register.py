#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEN-PROD-017: compile an evidence-backed production constraints register."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

ITEM_ID = "GEN-PROD-017"
VERSION = "1.0.0"
CATEGORIES = {"budget", "schedule", "people", "technical", "legal", "creative", "assets", "facilities", "delivery", "other"}
KINDS = {"hard", "soft"}
SEVERITIES = {"critical", "high", "medium", "low"}


def _text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}: требуется непустая строка")
    return value.strip()


def _timestamp(value: Any) -> str:
    value = _text(value, "decision.approved_at")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})", value):
        raise ValueError("decision.approved_at: требуется timezone-aware ISO-8601")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("decision.approved_at: некорректная дата") from exc
    if parsed.utcoffset() is None:
        raise ValueError("decision.approved_at: часовой пояс обязателен")
    return value


def _digest(value: dict[str, Any]) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def compile_constraints_register(brief: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(brief, dict):
        raise ValueError("Project Brief должен быть JSON-объектом")
    project_id = _text(brief.get("project_id"), "project_id")
    reviewed = brief.get("constraints_reviewed")
    if not isinstance(reviewed, bool):
        raise ValueError("constraints_reviewed должен быть boolean")
    raw_constraints = brief.get("constraints")
    if not isinstance(raw_constraints, list):
        raise ValueError("constraints должен быть массивом")

    normalized = []
    ids = set()
    missing = []
    warnings = []
    for index, item in enumerate(raw_constraints):
        if not isinstance(item, dict):
            raise ValueError(f"constraints[{index}] должен быть объектом")
        constraint_id = _text(item.get("constraint_id"), f"constraints[{index}].constraint_id")
        if constraint_id in ids:
            raise ValueError(f"Дублирующийся constraint_id: {constraint_id}")
        ids.add(constraint_id)
        category = _text(item.get("category"), f"constraints[{index}].category")
        kind = _text(item.get("kind"), f"constraints[{index}].kind")
        severity = _text(item.get("severity"), f"constraints[{index}].severity")
        if category not in CATEGORIES:
            raise ValueError(f"constraints[{index}].category: допустимо {sorted(CATEGORIES)}")
        if kind not in KINDS:
            raise ValueError(f"constraints[{index}].kind: допустимо {sorted(KINDS)}")
        if severity not in SEVERITIES:
            raise ValueError(f"constraints[{index}].severity: допустимо {sorted(SEVERITIES)}")
        description = _text(item.get("description"), f"constraints[{index}].description")
        evidence = item.get("evidence", [])
        if not isinstance(evidence, list) or any(not isinstance(x, str) or not x.strip() for x in evidence):
            raise ValueError(f"constraints[{index}].evidence должен быть списком непустых ссылок/ID")
        response = item.get("response")
        owner = item.get("owner")
        if not evidence:
            missing.append(f"constraints[{constraint_id}].evidence")
        if not isinstance(response, str) or not response.strip():
            missing.append(f"constraints[{constraint_id}].response")
        if not isinstance(owner, str) or not owner.strip():
            missing.append(f"constraints[{constraint_id}].owner")
        normalized.append({
            "constraint_id": constraint_id,
            "category": category,
            "kind": kind,
            "severity": severity,
            "description": description,
            "evidence": sorted(set(x.strip() for x in evidence)),
            "response": response.strip() if isinstance(response, str) else None,
            "owner": owner.strip() if isinstance(owner, str) else None,
        })

    if not reviewed:
        missing.append("constraints_reviewed=true")
    if not raw_constraints and reviewed:
        warnings.append("Рассмотрение завершено: производственные ограничения не выявлены.")
    if any(item["kind"] == "hard" and item["severity"] == "critical" for item in normalized):
        warnings.append("Есть критические жёсткие ограничения: подтвердите реализуемость до фиксации плана.")

    status = "NEEDS_INPUT" if missing else ("NEEDS_REVIEW" if warnings else "READY_FOR_APPROVAL")
    result: dict[str, Any] = {
        "item_id": ITEM_ID,
        "algorithm_version": VERSION,
        "project_id": project_id,
        "status": status,
        "constraints_reviewed": reviewed,
        "constraints": sorted(normalized, key=lambda x: x["constraint_id"]),
        "summary": {
            "total": len(normalized),
            "hard": sum(x["kind"] == "hard" for x in normalized),
            "soft": sum(x["kind"] == "soft" for x in normalized),
            "critical": sum(x["severity"] == "critical" for x in normalized),
        },
        "missing_fields": missing,
        "warnings": warnings,
        "requires_human_approval": True,
    }

    decision = brief.get("decision")
    if decision is not None:
        if not isinstance(decision, dict):
            raise ValueError("decision должен быть объектом")
        decision_status = decision.get("status")
        if decision_status == "APPROVED":
            approved_by = _text(decision.get("approved_by"), "decision.approved_by")
            approved_at = _timestamp(decision.get("approved_at"))
            if not missing and not warnings:
                result["status"] = "LOCKED"
                result["approval"] = {
                    "status": "APPROVED",
                    "approved_by": approved_by,
                    "approved_at": approved_at,
                    "identity_verified": False,
                }
            else:
                result["warnings"].append("Утверждение не применено: реестр содержит незакрытые вопросы.")
        elif decision_status not in {"PENDING", "REJECTED", None}:
            raise ValueError("decision.status: допустимы APPROVED, PENDING, REJECTED")
    result["register_sha256"] = _digest(result)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        result = compile_constraints_register(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output, encoding="utf-8")
    else:
        sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
