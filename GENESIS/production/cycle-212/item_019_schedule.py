#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEN-PROD-019: compile a dependency-aware production calendar baseline."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import defaultdict, deque
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

ITEM_ID = "GEN-PROD-019"
VERSION = "1.0.0"
TASK_FIELDS = {"task_id", "title", "duration_days", "depends_on", "fixed_start"}


def _text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}: требуется непустая строка")
    return value.strip()


def _date(value: Any, field: str) -> date:
    value = _text(value, field)
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"{field}: требуется дата YYYY-MM-DD") from exc


def _approval_timestamp(value: Any) -> str:
    value = _text(value, "decision.approved_at")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("decision.approved_at: некорректный ISO-8601 timestamp") from exc
    if parsed.utcoffset() is None:
        raise ValueError("decision.approved_at: часовой пояс обязателен")
    return value


def _digest(value: dict[str, Any]) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def compile_schedule(brief: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(brief, dict):
        raise ValueError("Project Brief должен быть JSON-объектом")
    project_id = _text(brief.get("project_id"), "project_id")
    missing: list[str] = []
    project_start_raw = brief.get("project_start")
    if project_start_raw is None:
        missing.append("project_start")
        project_start = None
    else:
        project_start = _date(project_start_raw, "project_start")

    raw_tasks = brief.get("tasks")
    if raw_tasks is None:
        raw_tasks = []
        missing.append("tasks")
    if not isinstance(raw_tasks, list):
        raise ValueError("tasks должен быть массивом")

    tasks: dict[str, dict[str, Any]] = {}
    for i, raw in enumerate(raw_tasks):
        prefix = f"tasks[{i}]"
        if not isinstance(raw, dict):
            raise ValueError(f"{prefix} должен быть объектом")
        unknown = sorted(set(raw) - TASK_FIELDS)
        if unknown:
            raise ValueError(f"{prefix}: неизвестные поля {unknown}")
        task_id = _text(raw.get("task_id"), f"{prefix}.task_id")
        if task_id in tasks:
            raise ValueError(f"Дублирующийся task_id: {task_id}")
        title = _text(raw.get("title"), f"{prefix}.title")
        duration = raw.get("duration_days")
        if duration is None:
            missing.append(f"{prefix}.duration_days")
        elif isinstance(duration, bool) or not isinstance(duration, int) or duration <= 0:
            raise ValueError(f"{prefix}.duration_days должен быть положительным целым числом")
        deps = raw.get("depends_on", [])
        if not isinstance(deps, list) or any(not isinstance(x, str) or not x.strip() for x in deps):
            raise ValueError(f"{prefix}.depends_on должен быть списком идентификаторов")
        deps = sorted(set(x.strip() for x in deps))
        fixed_raw = raw.get("fixed_start")
        fixed_start = _date(fixed_raw, f"{prefix}.fixed_start") if fixed_raw is not None else None
        tasks[task_id] = {
            "task_id": task_id, "title": title, "duration_days": duration,
            "depends_on": deps, "fixed_start": fixed_start,
        }

    if not tasks:
        missing.append("at least one production task")
    for task_id, task in tasks.items():
        for dep in task["depends_on"]:
            if dep not in tasks:
                raise ValueError(f"{task_id}: неизвестная зависимость {dep}")
            if dep == task_id:
                raise ValueError(f"{task_id}: задача не может зависеть от самой себя")

    indegree = {task_id: 0 for task_id in tasks}
    successors: dict[str, list[str]] = defaultdict(list)
    for task_id, task in tasks.items():
        for dep in task["depends_on"]:
            indegree[task_id] += 1
            successors[dep].append(task_id)
    queue = deque(sorted(task_id for task_id, degree in indegree.items() if degree == 0))
    order: list[str] = []
    while queue:
        current = queue.popleft()
        order.append(current)
        for child in sorted(successors[current]):
            indegree[child] -= 1
            if indegree[child] == 0:
                queue.append(child)
    if len(order) != len(tasks):
        raise ValueError("Граф зависимостей содержит цикл")

    scheduled: dict[str, dict[str, Any]] = {}
    longest_path: dict[str, int] = {}
    if not missing:
        assert project_start is not None
        for task_id in order:
            task = tasks[task_id]
            dependency_end = max(
                (scheduled[dep]["end_exclusive"] for dep in task["depends_on"]),
                default=project_start,
            )
            earliest = max(project_start, dependency_end)
            start = task["fixed_start"] or earliest
            if start < earliest:
                raise ValueError(f"{task_id}.fixed_start раньше завершения зависимостей ({earliest.isoformat()})")
            duration = task["duration_days"]
            end = start + timedelta(days=duration)
            longest_path[task_id] = duration + max(
                (longest_path[dep] for dep in task["depends_on"]), default=0
            )
            scheduled[task_id] = {
                "task_id": task_id, "title": task["title"],
                "duration_days": duration,
                "depends_on": task["depends_on"],
                "start": start.isoformat(),
                "end_exclusive": end.isoformat(),
                "critical_path_days": longest_path[task_id],
                "fixed_start": task["fixed_start"].isoformat() if task["fixed_start"] else None,
            }
    else:
        for task_id in order:
            task = tasks[task_id]
            scheduled[task_id] = {
                "task_id": task_id, "title": task["title"],
                "duration_days": task["duration_days"],
                "depends_on": task["depends_on"],
                "start": None, "end_exclusive": None,
                "critical_path_days": None,
                "fixed_start": task["fixed_start"].isoformat() if task["fixed_start"] else None,
            }

    status = "NEEDS_INPUT" if missing else "READY_FOR_APPROVAL"
    completion = max((x["end_exclusive"] for x in scheduled.values() if x["end_exclusive"]), default=None)
    critical = max(longest_path.values(), default=None) if not missing else None
    result: dict[str, Any] = {
        "item_id": ITEM_ID,
        "algorithm_version": VERSION,
        "project_id": project_id,
        "project_start": project_start.isoformat() if project_start else None,
        "tasks": [scheduled[x] for x in order],
        "task_count": len(tasks),
        "projected_completion_exclusive": completion,
        "critical_path_days": critical,
        "status": status,
        "missing_fields": sorted(set(missing)),
        "warnings": ["Даты рассчитаны в календарных днях; выходные, праздники и сменные календари не моделируются."],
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
            by = _text(decision.get("approved_by"), "decision.approved_by")
            at = _approval_timestamp(decision.get("approved_at"))
            if not missing:
                result["status"] = "LOCKED"
                result["approval"] = {"status": "APPROVED", "approved_by": by, "approved_at": at, "identity_verified": False}
            else:
                result["warnings"].append("Утверждение не применено: календарный план неполон.")
        elif state in {"PENDING", "REJECTED", None}:
            result["warnings"].append("Ожидается человеческое утверждение календарного плана.")
        else:
            raise ValueError("decision.status: допустимы APPROVED, PENDING, REJECTED")

    result["schedule_sha256"] = _digest(result)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        result = compile_schedule(json.loads(args.input.read_text(encoding="utf-8")))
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
