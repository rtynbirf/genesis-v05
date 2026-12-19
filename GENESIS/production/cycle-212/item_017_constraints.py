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
CONSTRAINT_FIELDS = {"constraint_id", "category", "kind", "severity", "description", "evidence", "response", "owner"}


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
        raise ValueError("decision.approved_at: некорректная дата/время") from exc
    if parsed.utcoffset() is None:
        raise ValueError("decision.approved_at: часовой пояс обязателен")
    return value


def _digest(value: dict[str, Any]) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _compile_constraint(raw: Any, index: int, seen: set[str], missing: list[str]) -> dict[str, Any]:
    prefix = f"constraints[{index}]"
    if not isinstance(raw, dict):
        raise ValueError(f"{prefix}: ожидается объект")
    unknown = sorted(set(raw) - CONSTRAINT_FIELDS)
    if unknown:
        raise ValueError(f"{prefix}: неизвестные поля {unknown}")

    result: dict[str, Any] = {}
    for key in ("constraint_id", "category", "kind", "severity", "description", "evidence", "response", "owner"):
        value = raw.get(key)
        path = f"{prefix}.{key}"
        if value is None or value == "" or value == []:
            missing.append(path)
            result[key] = [] if key == "evidence" else None
            continue
        if key == "constraint_id":
            normalized = _text(value, path)
            if normalized in seen:
                raise ValueError(f"{path}: повторяющийся constraint_id {normalized!r}")
            seen.add(normalized)
            result[key] = normalized
        elif key == "category":
            if not isinstance(value, str) or value not in CATEGORIES:
                raise ValueError(f"{path}: допустимы {sorted(CATEGORIES)}")
            result[key] = value
        elif key == "kind":
            if not isinstance(value, str) or value not in KINDS:
                raise ValueError(f"{path}: допустимы {sorted(KINDS)}")
            result[key] = value
        elif key == "severity":
            if not isinstance(value, str) or value not in SEVERITIES:
                raise ValueError(f"{path}: допустимы {sorted(SEVERITIES)}")
            result[key] = value
        elif key in {"description", "response", "owner"}:
            result[key] = _text(value, path)
        elif key == "evidence":
            if not isinstance(value, list):
                raise ValueError(f"{path}: ожидается список ссылок/идентификаторов")
            evidence = [_text(item, f"{path}[{i}]") for i, item in enumerate(value)]
            if not evidence:
                missing.append(path)
            result[key] = evidence
    return result


def compile_constraints_register(brief: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(brief, dict):
        raise ValueError("Project Brief должен быть JSON-объектом")
    project_id = _text(brief.get("project_id"), "project_id")
    reviewed = brief.get("constraints_reviewed")
    if reviewed is not None and not isinstance(reviewed, bool):
        raise ValueError("constraints_reviewed: ожидается boolean")
    constraints = brief.get("constraints")
    if constraints is None:
        constraints = []
    if not isinstance(constraints, list):
        raise ValueError("constraints: ожидается список")
    seen: set[str] = set()
    missing: list[str] = []
    compiled = [_compile_constraint(item, i, seen, missing) for i, item in enumerate(constraints)]

    if reviewed is not True:
        missing.append("constraints_reviewed")
    if not constraints and reviewed is not True:
        status = "NEEDS_REVIEW"
    elif missing:
        status = "NEEDS_INPUT"
    else:
        status = "READY_FOR_APPROVAL"

    summary = {
        "total": len(compiled),
        "hard": sum(item["kind"] == "hard" for item in compiled),
        "soft": sum(item["kind"] == "soft" for item in compiled),
        "by_severity": {level: sum(item["severity"] == level for item in compiled) for level in sorted(SEVERITIES)},
        "unresolved": sum(not item["evidence"] or not item["response"] or not item["owner"] for item in compiled),
    }
    result: dict[str, Any] = {
        "item_id": ITEM_ID,
        "version": VERSION,
        "project_id": project_id,
        "status": status,
        "constraints_reviewed": reviewed,
        "constraints": compiled,
        "summary": summary,
        "missing_fields": sorted(set(missing)),
        "warnings": [],
        "requires_human_approval": True,
    }
    decision = brief.get("decision")
    if decision is not None:
        if not isinstance(decision, dict):
            raise ValueError("decision должен быть объектом")
        unknown = sorted(set(decision) - {"status", "approved_by", "approved_at"})
        if unknown:
            raise ValueError(f"Неизвестные поля decision: {unknown}")
        decision_status = decision.get("status")
        if decision_status == "APPROVED":
            approved_by = _text(decision.get("approved_by"), "decision.approved_by")
            approved_at = _timestamp(decision.get("approved_at"))
            if not missing:
                result["status"] = "LOCKED"
                result["approval"] = {
                    "status": "APPROVED",
                    "approved_by": approved_by,
                    "approved_at": approved_at,
                    "identity_verified": False,
                }
            else:
                result["warnings"].append("Утверждение не применено: реестр требует рассмотрения или дополнения.")
        elif decision_status in {"PENDING", "REJECTED", None}:
            result["warnings"].append("Ожидается человеческое утверждение реестра ограничений.")
        else:
            raise ValueError("decision.status: допустимы APPROVED, PENDING, REJECTED")
    result["register_sha256"] = _digest(result)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Project Brief JSON")
    parser.add_argument("--output", type=Path, help="Output register JSON (stdout by default)")
    args = parser.parse_args(argv)
    try:
        result = compile_constraints_register(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
