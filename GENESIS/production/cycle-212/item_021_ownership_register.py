#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEN-PROD-021: compile a RACI-style decision ownership register."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

ITEM_ID = "GEN-PROD-021"
VERSION = "1.0.0"
DOMAINS = {"creative", "technical", "production", "budget", "schedule", "legal", "delivery", "other"}
DECISION_FIELDS = {"decision_id", "domain", "description", "accountable", "responsible", "consulted", "informed", "evidence"}


def _text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}: требуется непустая строка")
    return value.strip()


def _ids(value: Any, field: str, *, required: bool = False) -> list[str]:
    if not isinstance(value, list) or any(not isinstance(x, str) or not x.strip() for x in value):
        raise ValueError(f"{field} должен быть списком ID")
    values = [x.strip() for x in value]
    if len(values) != len(set(values)):
        raise ValueError(f"{field}: повторные ID")
    if required and not values:
        raise ValueError(f"{field} не может быть пустым")
    return sorted(values)


def _timestamp(value: Any) -> str:
    raw = _text(value, "decision.approved_at")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})", raw):
        raise ValueError("decision.approved_at: требуется timezone-aware ISO-8601")
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("decision.approved_at: некорректная дата") from exc
    if parsed.utcoffset() is None:
        raise ValueError("decision.approved_at: часовой пояс обязателен")
    return raw


def _digest(payload: dict[str, Any]) -> str:
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def compile_ownership_register(brief: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(brief, dict):
        raise ValueError("Project Brief должен быть JSON-объектом")
    project_id = _text(brief.get("project_id"), "project_id")
    team_ids = set(_ids(brief.get("team_member_ids"), "team_member_ids", required=True))
    reviewed = brief.get("decisions_reviewed")
    if not isinstance(reviewed, bool):
        raise ValueError("decisions_reviewed должен быть boolean")
    raw_decisions = brief.get("decisions", [])
    if not isinstance(raw_decisions, list):
        raise ValueError("decisions должен быть массивом")
    decisions: list[dict[str, Any]] = []
    seen: set[str] = set()
    missing: list[str] = []
    for index, raw in enumerate(raw_decisions):
        prefix = f"decisions[{index}]"
        if not isinstance(raw, dict):
            raise ValueError(f"{prefix} должен быть объектом")
        unknown = sorted(set(raw) - DECISION_FIELDS)
        if unknown:
            raise ValueError(f"{prefix}: неизвестные поля {unknown}")
        decision_id = _text(raw.get("decision_id"), f"{prefix}.decision_id")
        if decision_id in seen:
            raise ValueError(f"Повторный decision_id: {decision_id}")
        seen.add(decision_id)
        domain = _text(raw.get("domain"), f"{prefix}.domain")
        if domain not in DOMAINS:
            raise ValueError(f"{prefix}.domain: допустимы {sorted(DOMAINS)}")
        description = _text(raw.get("description"), f"{prefix}.description")
        accountable = _text(raw.get("accountable"), f"{prefix}.accountable")
        responsible = _ids(raw.get("responsible"), f"{prefix}.responsible", required=True)
        consulted = _ids(raw.get("consulted", []), f"{prefix}.consulted")
        informed = _ids(raw.get("informed", []), f"{prefix}.informed")
        assignments = {"A": [accountable], "R": responsible, "C": consulted, "I": informed}
        assigned: dict[str, str] = {}
        for role, people in assignments.items():
            for member_id in people:
                if member_id not in team_ids:
                    raise ValueError(f"{decision_id}: неизвестный участник {member_id}")
                if member_id in assigned:
                    raise ValueError(f"{decision_id}: {member_id} назначен одновременно в роли {assigned[member_id]} и {role}")
                assigned[member_id] = role
        evidence = _ids(raw.get("evidence", []), f"{prefix}.evidence")
        if not evidence:
            missing.append(f"{decision_id}.evidence")
        decisions.append({
            "decision_id": decision_id, "domain": domain, "description": description,
            "accountable": accountable, "responsible": responsible,
            "consulted": consulted, "informed": informed, "evidence": evidence,
        })
    if not decisions:
        missing.append("decisions")
    if not reviewed:
        missing.append("decisions_reviewed")
    decisions.sort(key=lambda item: item["decision_id"])
    result: dict[str, Any] = {
        "item_id": ITEM_ID, "algorithm_version": VERSION, "project_id": project_id,
        "decisions": decisions, "decision_count": len(decisions),
        "accountable_assignment_count": len(decisions),
        "responsible_assignment_count": sum(len(item["responsible"]) for item in decisions),
        "status": "NEEDS_INPUT" if missing else "READY_FOR_APPROVAL",
        "missing_fields": sorted(set(missing)),
        "warnings": ["RACI назначает полномочия только по явному вводу; должности и названия ролей не интерпретируются."],
        "requires_human_approval": True,
    }
    approval = brief.get("decision")
    if approval is not None:
        if not isinstance(approval, dict):
            raise ValueError("decision должен быть объектом")
        unknown = sorted(set(approval) - {"status", "approved_by", "approved_at"})
        if unknown:
            raise ValueError(f"decision: неизвестные поля {unknown}")
        state = approval.get("status")
        if state == "APPROVED":
            approved_by = _text(approval.get("approved_by"), "decision.approved_by")
            approved_at = _timestamp(approval.get("approved_at"))
            if not missing:
                result["status"] = "LOCKED"
                result["approval"] = {"status": "APPROVED", "approved_by": approved_by,
                                      "approved_at": approved_at, "identity_verified": False}
            else:
                result["warnings"].append("Утверждение не применено: реестр полномочий неполон.")
        elif state in {"PENDING", "REJECTED", None}:
            result["warnings"].append("Ожидается человеческое утверждение реестра полномочий.")
        else:
            raise ValueError("decision.status: допустимы APPROVED, PENDING, REJECTED")
    result["ownership_sha256"] = _digest(result)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Project Brief JSON")
    parser.add_argument("--output", type=Path, help="Ownership Register JSON (stdout by default)")
    args = parser.parse_args(argv)
    try:
        result = compile_ownership_register(json.loads(args.input.read_text(encoding="utf-8")))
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
