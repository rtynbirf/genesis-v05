#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEN-PROD-002: identify and validate the primary purpose of a production."""
from __future__ import annotations
import argparse, json, sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

ITEM_ID = "GEN-PROD-002"
VERSION = "1.0.0"
PURPOSES = {
    "EDUCATION", "ENTERTAINMENT", "INFORMATION", "ADVERTISING",
    "PERSUASION", "INSTRUCTION", "AWARENESS", "ARTISTIC_EXPRESSION",
    "DOCUMENTATION", "COMMUNICATION", "OTHER",
}

@dataclass
class PurposeDecision:
    item_id: str
    algorithm_version: str
    status: str
    primary_purpose: str | None
    secondary_purposes: list[str]
    purpose_statement: str | None
    intended_audience_change: str | None
    success_criteria: list[str]
    confidence: float
    reasons: list[str]
    warnings: list[str]
    required_followups: list[str]
    requires_human_approval: bool = True
    decision: dict[str, Any] | None = None

def _strings(value: Any, field: str) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list) or any(not isinstance(x, str) or not x.strip() for x in value):
        raise ValueError(f"{field} должен быть массивом непустых строк")
    cleaned = [x.strip() for x in value]
    if len(set(x.casefold() for x in cleaned)) != len(cleaned):
        raise ValueError(f"{field} содержит дубликаты")
    return cleaned

def classify(brief: dict[str, Any]) -> PurposeDecision:
    if not isinstance(brief, dict):
        raise ValueError("brief должен быть JSON-объектом")
    raw = brief.get("primary_purpose")
    primary = raw.strip().upper() if isinstance(raw, str) and raw.strip() else None
    if raw is not None and primary is None:
        raise ValueError("primary_purpose должен быть непустой строкой")
    if primary is not None and primary not in PURPOSES:
        raise ValueError(f"Неизвестная primary_purpose: {primary}")
    secondary_raw = _strings(brief.get("secondary_purposes"), "secondary_purposes")
    secondary = [x.upper() for x in secondary_raw]
    unknown = sorted(set(secondary) - PURPOSES)
    if unknown:
        raise ValueError(f"Неизвестные secondary_purposes: {unknown}")
    if primary in secondary:
        raise ValueError("primary_purpose не должен повторяться в secondary_purposes")
    statement = brief.get("purpose_statement")
    change = brief.get("intended_audience_change")
    if statement is not None and (not isinstance(statement, str) or not statement.strip()):
        raise ValueError("purpose_statement должен быть непустой строкой")
    if change is not None and (not isinstance(change, str) or not change.strip()):
        raise ValueError("intended_audience_change должен быть непустой строкой")
    criteria = _strings(brief.get("success_criteria"), "success_criteria")
    reasons, warnings, followups = [], [], []
    confidence = 1.0 if primary else 0.0
    if primary:
        reasons.append("Основная цель явно указана в Project Brief; классификатор не подменяет авторское намерение.")
    else:
        followups.append("Выбрать одну основную цель произведения.")
    if not statement:
        followups.append("Сформулировать цель одним проверяемым предложением: зачем создаётся произведение.")
    if not change:
        followups.append("Определить ожидаемый эффект для зрителя: что он должен узнать, почувствовать или сделать.")
    if not criteria:
        followups.append("Задать наблюдаемые критерии достижения основной цели.")
    if len(secondary) > 3:
        warnings.append("Более трёх вторичных целей могут размыть приоритет основной цели.")
    if primary and primary in {"EDUCATION", "INSTRUCTION"} and not change:
        warnings.append("Для образовательной/инструктивной цели не определён ожидаемый результат для зрителя.")
    status = "NEEDS_INPUT" if followups else ("NEEDS_REVIEW" if warnings else "READY_FOR_APPROVAL")
    approval = brief.get("decision")
    approved = (isinstance(approval, dict) and approval.get("status") == "APPROVED"
                and isinstance(approval.get("approved_by"), str) and approval["approved_by"].strip()
                and isinstance(approval.get("approved_at"), str) and approval["approved_at"].strip())
    if approved and status == "READY_FOR_APPROVAL":
        status = "LOCKED"
    elif approved:
        warnings.append("Утверждение не принято: остаются вопросы или предупреждения.")
    return PurposeDecision(ITEM_ID, VERSION, status, primary, secondary,
        statement.strip() if statement else None, change.strip() if change else None,
        criteria, confidence, reasons, warnings, followups, True,
        approval if status == "LOCKED" else None)

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brief", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        result = json.dumps(asdict(classify(json.loads(args.brief.read_text(encoding="utf-8")))),
                            ensure_ascii=False, indent=2) + "\\n"
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(result, encoding="utf-8")
        else:
            print(result, end="")
        return 0 if json.loads(result)["status"] in {"READY_FOR_APPROVAL", "LOCKED"} else 2
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
