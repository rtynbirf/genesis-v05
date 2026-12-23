#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEN-PROD-020: compile an evidence-backed production team roster."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

ITEM_ID = "GEN-PROD-020"
VERSION = "1.0.0"
MEMBER_TYPES = {"human", "automated_agent"}
AVAILABILITY = {"confirmed", "planned", "unavailable"}
MEMBER_FIELDS = {"member_id", "display_name", "member_type", "role", "responsibilities", "skills", "availability", "evidence"}


def _text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}: требуется непустая строка")
    return value.strip()


def _strings(value: Any, field: str, *, required: bool = False) -> list[str]:
    if not isinstance(value, list) or any(not isinstance(x, str) or not x.strip() for x in value):
        raise ValueError(f"{field} должен быть списком непустых строк")
    # Preserve the source order: responsibilities may be intentionally prioritized.
    normalized = list(dict.fromkeys(x.strip() for x in value))
    if required and not normalized:
        raise ValueError(f"{field} не может быть пустым")
    return normalized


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


def compile_team_roster(brief: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(brief, dict):
        raise ValueError("Project Brief должен быть JSON-объектом")
    project_id = _text(brief.get("project_id"), "project_id")
    reviewed = brief.get("team_reviewed")
    if not isinstance(reviewed, bool):
        raise ValueError("team_reviewed должен быть boolean")
    raw_members = brief.get("members", [])
    if not isinstance(raw_members, list):
        raise ValueError("members должен быть массивом")
    members: list[dict[str, Any]] = []
    seen: set[str] = set()
    missing: list[str] = []
    for index, raw in enumerate(raw_members):
        prefix = f"members[{index}]"
        if not isinstance(raw, dict):
            raise ValueError(f"{prefix} должен быть объектом")
        unknown = sorted(set(raw) - MEMBER_FIELDS)
        if unknown:
            raise ValueError(f"{prefix}: неизвестные поля {unknown}")
        member_id = _text(raw.get("member_id"), f"{prefix}.member_id")
        if member_id in seen:
            raise ValueError(f"Повторный member_id: {member_id}")
        seen.add(member_id)
        display_name = _text(raw.get("display_name"), f"{prefix}.display_name")
        member_type = _text(raw.get("member_type"), f"{prefix}.member_type")
        if member_type not in MEMBER_TYPES:
            raise ValueError(f"{prefix}.member_type: допустимы {sorted(MEMBER_TYPES)}")
        role = raw.get("role")
        if not isinstance(role, str) or not role.strip():
            missing.append(f"{member_id}.role")
        responsibilities = _strings(raw.get("responsibilities", []), f"{prefix}.responsibilities")
        if not responsibilities:
            missing.append(f"{member_id}.responsibilities")
        skills = _strings(raw.get("skills", []), f"{prefix}.skills")
        availability = _text(raw.get("availability"), f"{prefix}.availability")
        if availability not in AVAILABILITY:
            raise ValueError(f"{prefix}.availability: допустимы {sorted(AVAILABILITY)}")
        evidence = _strings(raw.get("evidence", []), f"{prefix}.evidence")
        if not evidence:
            missing.append(f"{member_id}.evidence")
        members.append({
            "member_id": member_id, "display_name": display_name,
            "member_type": member_type, "role": role.strip() if isinstance(role, str) else "",
            "responsibilities": responsibilities, "skills": skills,
            "availability": availability, "evidence": evidence,
        })
    if not reviewed:
        missing.append("team_reviewed")
    if not members:
        missing.append("members")
    members.sort(key=lambda item: item["member_id"])
    counts = {status: sum(m["availability"] == status for m in members) for status in AVAILABILITY}
    result: dict[str, Any] = {
        "item_id": ITEM_ID, "algorithm_version": VERSION, "project_id": project_id,
        "members": members, "member_count": len(members),
        "confirmed_count": counts["confirmed"], "planned_count": counts["planned"],
        "unavailable_count": counts["unavailable"],
        "status": "NEEDS_INPUT" if missing else "READY_FOR_APPROVAL",
        "missing_fields": sorted(set(missing)),
        "warnings": ["Список не оценивает достаточность команды, загрузку или производительность.",
                     "Планируемые и недоступные участники не считаются подтверждённо доступными."],
        "requires_human_approval": True,
    }
    decision = brief.get("decision")
    if decision is not None:
        if not isinstance(decision, dict):
            raise ValueError("decision должен быть объектом")
        unknown = sorted(set(decision) - {"status", "approved_by", "approved_at"})
        if unknown:
            raise ValueError(f"decision: неизвестные поля {unknown}")
        state = decision.get("status")
        if state == "APPROVED":
            approved_by = _text(decision.get("approved_by"), "decision.approved_by")
            approved_at = _timestamp(decision.get("approved_at"))
            if not missing:
                result["status"] = "LOCKED"
                result["approval"] = {"status": "APPROVED", "approved_by": approved_by,
                                      "approved_at": approved_at, "identity_verified": False}
            else:
                result["warnings"].append("Утверждение не применено: состав команды неполон.")
        elif state in {"PENDING", "REJECTED", None}:
            result["warnings"].append("Ожидается человеческое утверждение состава команды.")
        else:
            raise ValueError("decision.status: допустимы APPROVED, PENDING, REJECTED")
    result["roster_sha256"] = _digest(result)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Project Brief JSON")
    parser.add_argument("--output", type=Path, help="Team Roster JSON (stdout by default)")
    args = parser.parse_args(argv)
    try:
        result = compile_team_roster(json.loads(args.input.read_text(encoding="utf-8")))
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
