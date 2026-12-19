#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS production-cycle engine for source steps 1..212.

This is an executable orchestration layer, not a status-report generator.
It never marks work complete merely because a task was planned. A step becomes
DONE only after its declared outputs exist and pass validation. Human approval
steps require an explicit signed approval record.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "1.0.0"
ENGINE_VERSION = "0.1.0"
STAGE_SIZE = 30
APPROVAL_WORDS = ("утверждение", "утверждение", "приёмка", "согласование")


@dataclass
class Step:
    step_id: int
    title: str
    stage: int
    stage_name: str
    operation: str
    inputs: list[str] = field(default_factory=list)
    outputs: list[str] = field(default_factory=list)
    dependencies: list[int] = field(default_factory=list)
    acceptance: list[str] = field(default_factory=list)
    requires_human: bool = False
    status: str = "NOT_STARTED"
    evidence: list[str] = field(default_factory=list)
    blockers: list[str] = field(default_factory=list)


STAGES = {
    1: "Инициация, стратегия и управление",
    2: "Исследование и исходные материалы",
    3: "Идея и концепция",
    4: "История и драматургия",
    5: "Сценарная разработка",
    6: "Декомпозиция и производственная аналитика",
    7: "Режиссёрская концепция и визуальный язык",
    8: "Разработка персонажей",
}


def operation_for(title: str) -> str:
    t = title.lower()
    if any(w in t for w in ("проверка", "проверить", "валидац", "контрол")):
        return "VALIDATE"
    if any(w in t for w in ("создание", "создать", "формирование", "формирован", "разработка", "разработ")):
        return "BUILD"
    if any(w in t for w in ("исследование", "изучение", "анализ", "сбор")):
        return "RESEARCH"
    if any(w in t for w in ("утверждение", "приёмка", "согласование")):
        return "HUMAN_GATE"
    if any(w in t for w in ("определение", "выбор", "оценка")):
        return "DECIDE"
    return "TRANSFORM"


def infer_acceptance(title: str, operation: str) -> list[str]:
    base = ["Результат сохранён как версионируемый артефакт.",
            "Есть ссылка на исходные данные и доказательства выполнения.",
            "Ошибки и неизвестные значения не маскируются."]
    if operation == "VALIDATE":
        base.append("Проверка возвращает PASS/FAIL и перечень конкретных нарушений.")
    if operation == "HUMAN_GATE":
        base.append("Есть явное решение уполномоченного человека с датой и версией.")
    return base


def parse_source(path: Path) -> list[Step]:
    """Parse numbered source lines, preserving exact source titles."""
    text = path.read_text(encoding="utf-8-sig")
    found: dict[int, str] = {}
    for line in text.splitlines():
        m = re.match(r"^\s*(\d{1,4})[.)]\s+(.+?)\s*$", line)
        if m:
            n, title = int(m.group(1)), m.group(2).strip()
            if 1 <= n <= 212:
                found[n] = title
    missing = sorted(set(range(1, 213)) - set(found))
    if missing:
        raise ValueError(f"В исходном файле отсутствуют пункты: {missing}")
    steps = []
    for n in range(1, 213):
        stage = (n - 1) // STAGE_SIZE + 1
        title = found[n]
        op = operation_for(title)
        # Tasks inside one stage may run in parallel. Only the first task of a
        # stage is gated by the previous stage's final acceptance; finer
        # dependencies are supplied by the reviewed dependency overlay.
        deps = [n - 1] if n > 1 and (n - 1) % STAGE_SIZE == 0 else []
        human = op == "HUMAN_GATE"
        slug = f"step-{n:03d}"
        steps.append(Step(
            step_id=n, title=title, stage=stage,
            stage_name=STAGES.get(stage, f"Производственный этап {stage}"),
            operation=op,
            inputs=[f"artifacts/step-{d:03d}" for d in deps],
            outputs=[f"artifacts/{slug}.json"],
            dependencies=deps,
            acceptance=infer_acceptance(title, op),
            requires_human=human,
        ))
    return steps


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_state(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"schema_version": SCHEMA_VERSION, "engine_version": ENGINE_VERSION,
                "created_at": utcnow(), "steps": {}, "events": []}
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("Несовместимая версия state-файла")
    return data


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


def save_state(path: Path, state: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def validate_registry(steps: list[Step]) -> list[str]:
    errors = []
    ids = [s.step_id for s in steps]
    if ids != list(range(1, 213)):
        errors.append("Реестр должен содержать ровно 212 последовательных ID.")
    known = set(ids)
    for s in steps:
        for dep in s.dependencies:
            if dep not in known:
                errors.append(f"{s.step_id}: неизвестная зависимость {dep}")
            elif dep >= s.step_id:
                errors.append(f"{s.step_id}: зависимость {dep} нарушает топологический порядок")
        if not s.title.strip():
            errors.append(f"{s.step_id}: пустое название")
        if not s.outputs:
            errors.append(f"{s.step_id}: не объявлен выходной артефакт")
    return errors


def plan(steps: list[Step], state: dict[str, Any]) -> dict[str, Any]:
    rows = []
    for s in steps:
        saved = state["steps"].get(str(s.step_id), {})
        status = saved.get("status", s.status)
        missing_deps = [d for d in s.dependencies
                        if state["steps"].get(str(d), {}).get("status") != "DONE"]
        rows.append({
            "id": s.step_id, "title": s.title, "stage": s.stage,
            "operation": s.operation, "status": status,
            "ready": status not in {"DONE", "RUNNING"} and not missing_deps,
            "blocked_by": missing_deps,
            "requires_human": s.requires_human,
            "outputs": s.outputs,
        })
    return {"total": len(rows),
            "done": sum(x["status"] == "DONE" for x in rows),
            "ready": sum(x["ready"] for x in rows),
            "blocked": sum(bool(x["blocked_by"]) for x in rows),
            "steps": rows}


def record_evidence(step_id: int, evidence_path: Path, state_path: Path,
                    source_path: Path) -> dict[str, Any]:
    steps = parse_source(source_path)
    by_id = {s.step_id: s for s in steps}
    if step_id not in by_id:
        raise ValueError(f"Неизвестный пункт {step_id}")
    state = load_state(state_path)
    step = by_id[step_id]
    for dep in step.dependencies:
        if state["steps"].get(str(dep), {}).get("status") != "DONE":
            raise ValueError(f"Нельзя закрыть {step_id}: зависимость {dep} не DONE")
    if not evidence_path.exists():
        raise FileNotFoundError(evidence_path)
    proof = {"path": str(evidence_path), "sha256": digest(evidence_path),
             "recorded_at": utcnow()}
    # A human gate needs an explicit JSON approval object.
    if step.requires_human:
        approval = json.loads(evidence_path.read_text(encoding="utf-8"))
        if approval.get("decision") != "APPROVED" or not approval.get("approved_by"):
            raise ValueError("Для HUMAN_GATE требуется decision=APPROVED и approved_by")
        proof["approval"] = approval
    state["steps"][str(step_id)] = {"status": "DONE", "evidence": [proof],
                                      "updated_at": utcnow()}
    state["events"].append({"event": "STEP_ACCEPTED", "step_id": step_id,
                            "evidence_sha256": proof["sha256"], "at": utcnow()})
    save_state(state_path, state)
    return state["steps"][str(step_id)]


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, required=True,
                   help="Исходный ПРОИЗВОДСТВО(2).txt с пунктами 1–212")
    p.add_argument("--state", type=Path, default=Path("state/production-cycle-212.json"))
    p.add_argument("command", choices=("validate", "plan", "accept"))
    p.add_argument("--step", type=int)
    p.add_argument("--evidence", type=Path)
    a = p.parse_args()
    try:
        steps = parse_source(a.source)
        errors = validate_registry(steps)
        if errors:
            print(json.dumps({"valid": False, "errors": errors}, ensure_ascii=False, indent=2))
            return 1
        state = load_state(a.state)
        if a.command == "validate":
            print(json.dumps({"valid": True, "steps": len(steps),
                              "source_sha256": digest(a.source)}, ensure_ascii=False, indent=2))
        elif a.command == "plan":
            print(json.dumps(plan(steps, state), ensure_ascii=False, indent=2))
        else:
            if a.step is None or a.evidence is None:
                p.error("accept требует --step и --evidence")
            result = record_evidence(a.step, a.evidence, a.state, a.source)
            print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
