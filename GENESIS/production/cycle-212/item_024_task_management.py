#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEN-PROD-024: validate and compile a production task management manifest."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

ITEM_ID = "GEN-PROD-024"
VERSION = "1.0.0"
STATUSES = {"BACKLOG", "READY", "IN_PROGRESS", "BLOCKED", "IN_REVIEW", "DONE", "CANCELLED"}
PRIORITIES = {"LOW", "NORMAL", "HIGH", "CRITICAL"}
FAILURE_ACTIONS = {"MANUAL_REVIEW", "RETRY", "BLOCK"}
TASK_FIELDS = {"task_id", "title", "status", "priority", "owner_id", "dependencies",
               "acceptance_criteria", "evidence", "failure_policy", "due_at", "notes"}
ACTIVE_REQUIRING_OWNER = {"READY", "IN_PROGRESS", "IN_REVIEW", "DONE"}
DEPENDENCY_REQUIRING_DONE = {"IN_PROGRESS", "IN_REVIEW", "DONE"}


def _required(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}: требуется непустая строка")
    return value.strip()


def _id(value: Any, field: str) -> str:
    raw = _required(value, field)
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}", raw):
        raise ValueError(f"{field}: недопустимый формат ID")
    return raw


def _list_of_strings(value: Any, field: str, *, required: bool = False) -> list[str]:
    if not isinstance(value, list) or any(not isinstance(x, str) or not x.strip() for x in value):
        raise ValueError(f"{field}: требуется список непустых строк")
    result = sorted(set(x.strip() for x in value))
    if required and not result:
        raise ValueError(f"{field}: список не может быть пустым")
    if len(result) != len(value):
        raise ValueError(f"{field}: дубликаты не допускаются")
    return result


def _timestamp(value: Any, field: str) -> str:
    raw = _required(value, field)
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})", raw):
        raise ValueError(f"{field}: требуется timezone-aware ISO-8601")
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field}: некорректная дата") from exc
    if parsed.utcoffset() is None:
        raise ValueError(f"{field}: часовой пояс обязателен")
    return raw


def _digest(payload: dict[str, Any]) -> str:
    encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def _topological_order(tasks: dict[str, dict[str, Any]]) -> list[str]:
    indegree = {task_id: 0 for task_id in tasks}
    children = {task_id: [] for task_id in tasks}
    for task_id, task in tasks.items():
        for dep in task["dependencies"]:
            if dep not in tasks:
                raise ValueError(f"{task_id}: зависимость {dep} отсутствует в реестре")
            if dep == task_id:
                raise ValueError(f"{task_id}: задача не может зависеть от самой себя")
            indegree[task_id] += 1
            children[dep].append(task_id)
    ready = sorted(task_id for task_id, degree in indegree.items() if degree == 0)
    order: list[str] = []
    while ready:
        current = ready.pop(0)
        order.append(current)
        for child in sorted(children[current]):
            indegree[child] -= 1
            if indegree[child] == 0:
                ready.append(child)
                ready.sort()
    if len(order) != len(tasks):
        cyclic = sorted(task_id for task_id, degree in indegree.items() if degree)
        raise ValueError(f"обнаружен цикл зависимостей: {cyclic}")
    return order


def compile_task_system(brief: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(brief, dict):
        raise ValueError("Task System Brief должен быть JSON-объектом")
    allowed = {"project_id", "team_member_ids", "tasks", "decision"}
    unknown = sorted(set(brief) - allowed)
    if unknown:
        raise ValueError(f"неизвестные поля верхнего уровня: {unknown}")
    project_id = _required(brief.get("project_id"), "project_id")
    team_ids = set(_list_of_strings(brief.get("team_member_ids"), "team_member_ids"))
    raw_tasks = brief.get("tasks")
    if not isinstance(raw_tasks, list):
        raise ValueError("tasks должен быть массивом")

    tasks: dict[str, dict[str, Any]] = {}
    for index, raw in enumerate(raw_tasks):
        label = f"tasks[{index}]"
        if not isinstance(raw, dict):
            raise ValueError(f"{label} должен быть объектом")
        extra = sorted(set(raw) - TASK_FIELDS)
        if extra:
            raise ValueError(f"{label}: неизвестные поля {extra}")
        task_id = _id(raw.get("task_id"), f"{label}.task_id")
        if task_id in tasks:
            raise ValueError(f"повторный task_id: {task_id}")
        title = _required(raw.get("title"), f"{label}.title")
        status = _required(raw.get("status"), f"{label}.status")
        priority = _required(raw.get("priority"), f"{label}.priority")
        if status not in STATUSES:
            raise ValueError(f"{task_id}: недопустимый status {status}")
        if priority not in PRIORITIES:
            raise ValueError(f"{task_id}: недопустимый priority {priority}")
        owner = raw.get("owner_id")
        if owner is not None:
            owner = _id(owner, f"{task_id}.owner_id")
            if owner not in team_ids:
                raise ValueError(f"{task_id}: owner_id {owner} отсутствует в подтверждённом team roster")
        if status in ACTIVE_REQUIRING_OWNER and owner is None:
            raise ValueError(f"{task_id}: для статуса {status} требуется owner_id")
        dependencies = _list_of_strings(raw.get("dependencies", []), f"{task_id}.dependencies")
        criteria = _list_of_strings(raw.get("acceptance_criteria", []), f"{task_id}.acceptance_criteria")
        evidence = _list_of_strings(raw.get("evidence", []), f"{task_id}.evidence")
        if status == "DONE" and (not criteria or not evidence):
            raise ValueError(f"{task_id}: DONE требует acceptance_criteria и evidence")
        policy = raw.get("failure_policy")
        if not isinstance(policy, dict) or set(policy) != {"action", "max_retries", "retry_condition"}:
            raise ValueError(f"{task_id}: failure_policy требует action, max_retries, retry_condition")
        action = _required(policy.get("action"), f"{task_id}.failure_policy.action")
        if action not in FAILURE_ACTIONS:
            raise ValueError(f"{task_id}: неизвестное действие failure_policy")
        retries = policy.get("max_retries")
        if isinstance(retries, bool) or not isinstance(retries, int):
            raise ValueError(f"{task_id}: max_retries должен быть целым числом")
        condition = policy.get("retry_condition")
        if action == "RETRY":
            if not 1 <= retries <= 10:
                raise ValueError(f"{task_id}: RETRY допускает max_retries от 1 до 10")
            condition = _required(condition, f"{task_id}.failure_policy.retry_condition")
        elif retries != 0:
            raise ValueError(f"{task_id}: max_retries должен быть 0 без RETRY")
        elif condition not in (None, ""):
            condition = _required(condition, f"{task_id}.failure_policy.retry_condition")
        due_at = raw.get("due_at")
        if due_at is not None:
            due_at = _timestamp(due_at, f"{task_id}.due_at")
        notes = raw.get("notes", "")
        if not isinstance(notes, str):
            raise ValueError(f"{task_id}: notes должен быть строкой")
        tasks[task_id] = {
            "task_id": task_id, "title": title, "status": status, "priority": priority,
            "owner_id": owner, "dependencies": dependencies,
            "acceptance_criteria": criteria, "evidence": evidence,
            "failure_policy": {"action": action, "max_retries": retries,
                               "retry_condition": condition or ""},
            "due_at": due_at, "notes": notes.strip(),
        }

    order = _topological_order(tasks)
    for task_id, task in tasks.items():
        if task["status"] in DEPENDENCY_REQUIRING_DONE:
            incomplete = [dep for dep in task["dependencies"] if tasks[dep]["status"] != "DONE"]
            if incomplete:
                raise ValueError(f"{task_id}: зависимости ещё не завершены: {sorted(incomplete)}")
    ordered_tasks = [tasks[task_id] for task_id in sorted(tasks)]
    blockers = sorted(task["task_id"] for task in ordered_tasks if task["status"] in {"BLOCKED", "CANCELLED"})
    summary = {status: sum(task["status"] == status for task in ordered_tasks) for status in sorted(STATUSES)}
    result: dict[str, Any] = {
        "item_id": ITEM_ID, "algorithm_version": VERSION, "project_id": project_id,
        "tasks": ordered_tasks, "dependency_order": order, "summary": summary,
        "task_count": len(ordered_tasks), "blockers": blockers,
        "status": "READY_FOR_APPROVAL" if ordered_tasks and not blockers else "NEEDS_INPUT",
        "requires_human_approval": True,
        "warnings": ["Реестр не запускает задачи, не назначает владельцев и не рассчитывает сроки/capacity."],
    }
    decision = brief.get("decision")
    if decision is not None:
        if not isinstance(decision, dict) or set(decision) - {"status", "approved_by", "approved_at"}:
            raise ValueError("decision: ожидаются status, approved_by, approved_at")
        state = decision.get("status")
        if state == "APPROVED" and result["status"] == "READY_FOR_APPROVAL":
            result["status"] = "LOCKED"
            result["approval"] = {
                "status": "APPROVED",
                "approved_by": _required(decision.get("approved_by"), "decision.approved_by"),
                "approved_at": _timestamp(decision.get("approved_at"), "decision.approved_at"),
            }
        elif state not in {"APPROVED", "PENDING", "REJECTED", None}:
            raise ValueError("decision.status: допустимы APPROVED, PENDING, REJECTED")
    result["manifest_sha256"] = _digest(result)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Task System Brief JSON")
    parser.add_argument("--output", type=Path, help="Task Management Manifest JSON")
    args = parser.parse_args(argv)
    try:
        result = compile_task_system(json.loads(args.input.read_text(encoding="utf-8")))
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
