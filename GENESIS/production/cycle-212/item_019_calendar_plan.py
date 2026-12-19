#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEN-PROD-019: validate and compile an evidence-backed production calendar."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

ITEM_ID = "GEN-PROD-019"
VERSION = "1.0.0"
TASK_STATUSES = {"planned", "in_progress", "blocked", "done"}
TASK_FIELDS = {"task_id", "title", "start_date", "end_date", "owner", "status", "dependencies", "evidence", "milestone"}


def _text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}: требуется непустая строка")
    return value.strip()


def _date(value: Any, field: str) -> date:
    raw = _text(value, field)
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", raw):
        raise ValueError(f"{field}: требуется дата YYYY-MM-DD")
    try:
        return date.fromisoformat(raw)
    except ValueError as exc:
        raise ValueError(f"{field}: невозможная календарная дата") from exc


def _approval_timestamp(value: Any) -> str:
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
    encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def _check_acyclic(tasks: list[dict[str, Any]]) -> None:
    graph = {task["task_id"]: task["dependencies"] for task in tasks}
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(task_id: str) -> None:
        if task_id in visiting:
            raise ValueError(f"Циклическая зависимость обнаружена около {task_id}")
        if task_id in visited:
            return
        visiting.add(task_id)
        for dependency in graph[task_id]:
            visit(dependency)
        visiting.remove(task_id)
        visited.add(task_id)

    for task_id in graph:
        visit(task_id)


def compile_calendar_plan(brief: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(brief, dict):
        raise ValueError("Project Brief должен быть JSON-объектом")
    project_id = _text(brief.get("project_id"), "project_id")
    calendar = brief.get("calendar")
    if not isinstance(calendar, dict):
        raise ValueError("calendar должен быть объектом")
    unknown_calendar = sorted(set(calendar) - {"start_date", "end_date", "timezone", "working_calendar"})
    if unknown_calendar:
        raise ValueError(f"calendar: неизвестные поля {unknown_calendar}")
    start = _date(calendar.get("start_date"), "calendar.start_date")
    end = _date(calendar.get("end_date"), "calendar.end_date")
    if start > end:
        raise ValueError("calendar.start_date не может быть позже calendar.end_date")
    timezone = _text(calendar.get("timezone"), "calendar.timezone")
    try:
        ZoneInfo(timezone)
    except ZoneInfoNotFoundError as exc:
        raise ValueError(f"calendar.timezone: неизвестная IANA timezone {timezone}") from exc
    working_calendar = _text(calendar.get("working_calendar"), "calendar.working_calendar")

    raw_tasks = brief.get("tasks", [])
    if not isinstance(raw_tasks, list):
        raise ValueError("tasks должен быть массивом")
    tasks: list[dict[str, Any]] = []
    by_id: dict[str, dict[str, Any]] = {}
    missing: list[str] = []
    for index, raw in enumerate(raw_tasks):
        prefix = f"tasks[{index}]"
        if not isinstance(raw, dict):
            raise ValueError(f"{prefix} должен быть объектом")
        unknown = sorted(set(raw) - TASK_FIELDS)
        if unknown:
            raise ValueError(f"{prefix}: неизвестные поля {unknown}")
        task_id = _text(raw.get("task_id"), f"{prefix}.task_id")
        if task_id in by_id:
            raise ValueError(f"Повторный task_id: {task_id}")
        title = _text(raw.get("title"), f"{prefix}.title")
        task_start = _date(raw.get("start_date"), f"{prefix}.start_date")
        task_end = _date(raw.get("end_date"), f"{prefix}.end_date")
        if task_start > task_end:
            raise ValueError(f"{task_id}: start_date позже end_date")
        if task_start < start or task_end > end:
            raise ValueError(f"{task_id}: задача выходит за границы календаря проекта")
        owner = raw.get("owner")
        if not isinstance(owner, str) or not owner.strip():
            missing.append(f"{task_id}.owner")
        status = _text(raw.get("status"), f"{prefix}.status")
        if status not in TASK_STATUSES:
            raise ValueError(f"{prefix}.status: допустимы {sorted(TASK_STATUSES)}")
        dependencies = raw.get("dependencies", [])
        if not isinstance(dependencies, list) or any(not isinstance(x, str) or not x.strip() for x in dependencies):
            raise ValueError(f"{prefix}.dependencies должен быть списком ID")
        dependencies = [x.strip() for x in dependencies]
        if len(dependencies) != len(set(dependencies)):
            raise ValueError(f"{task_id}: повторная зависимость")
        evidence = raw.get("evidence", [])
        if not isinstance(evidence, list) or any(not isinstance(x, str) or not x.strip() for x in evidence):
            raise ValueError(f"{prefix}.evidence должен быть списком непустых строк")
        evidence = sorted(set(x.strip() for x in evidence))
        if not evidence:
            missing.append(f"{task_id}.evidence")
        milestone = raw.get("milestone", False)
        if not isinstance(milestone, bool):
            raise ValueError(f"{prefix}.milestone должен быть boolean")
        if milestone and task_start != task_end:
            raise ValueError(f"{task_id}: milestone должен иметь одинаковые start_date и end_date")
        task = {
            "task_id": task_id, "title": title,
            "start_date": task_start.isoformat(), "end_date": task_end.isoformat(),
            "owner": owner.strip() if isinstance(owner, str) else "",
            "status": status, "dependencies": dependencies,
            "evidence": evidence, "milestone": milestone,
        }
        tasks.append(task)
        by_id[task_id] = task

    if not tasks:
        missing.append("tasks")
    for task in tasks:
        for dependency in task["dependencies"]:
            if dependency not in by_id:
                raise ValueError(f"{task['task_id']}: неизвестная зависимость {dependency}")
            if dependency == task["task_id"]:
                raise ValueError(f"{task['task_id']}: задача не может зависеть от самой себя")
            predecessor = by_id[dependency]
            if date.fromisoformat(task["start_date"]) <= date.fromisoformat(predecessor["end_date"]):
                raise ValueError(f"{task['task_id']}: начало должно быть позже окончания зависимости {dependency}")
    _check_acyclic(tasks)

    tasks.sort(key=lambda item: (item["start_date"], item["task_id"]))
    result: dict[str, Any] = {
        "item_id": ITEM_ID, "algorithm_version": VERSION, "project_id": project_id,
        "calendar": {"start_date": start.isoformat(), "end_date": end.isoformat(),
                     "timezone": timezone, "working_calendar": working_calendar},
        "tasks": tasks, "task_count": len(tasks),
        "milestone_count": sum(task["milestone"] for task in tasks),
        "dependency_count": sum(len(task["dependencies"]) for task in tasks),
        "status": "NEEDS_INPUT" if missing else "READY_FOR_APPROVAL",
        "missing_fields": sorted(set(missing)), "warnings": [
            "Пересечения задач не интерпретируются как конфликт ресурсов.",
            "Рабочие дни, критический путь и прогноз завершения не вычисляются.",
        ],
        "requires_human_approval": True,
    }
    decision = brief.get("decision")
    if decision is not None:
        if not isinstance(decision, dict):
            raise ValueError("decision должен быть объектом")
        unknown = sorted(set(decision) - {"status", "approved_by", "approved_at"})
        if unknown:
            raise ValueError(f"decision: неизвестные поля {unknown}")
        decision_status = decision.get("status")
        if decision_status == "APPROVED":
            approved_by = _text(decision.get("approved_by"), "decision.approved_by")
            approved_at = _approval_timestamp(decision.get("approved_at"))
            if not missing:
                result["status"] = "LOCKED"
                result["approval"] = {"status": "APPROVED", "approved_by": approved_by,
                                      "approved_at": approved_at, "identity_verified": False}
            else:
                result["warnings"].append("Утверждение не применено: календарный план неполон.")
        elif decision_status in {"PENDING", "REJECTED", None}:
            result["warnings"].append("Ожидается человеческое утверждение календарного плана.")
        else:
            raise ValueError("decision.status: допустимы APPROVED, PENDING, REJECTED")
    result["plan_sha256"] = _digest(result)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Project Brief JSON")
    parser.add_argument("--output", type=Path, help="Calendar Plan JSON (stdout by default)")
    args = parser.parse_args(argv)
    try:
        result = compile_calendar_plan(json.loads(args.input.read_text(encoding="utf-8")))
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
