#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEN-PROD-004: define and validate the intended viewer age group."""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

ITEM_ID = "GEN-PROD-004"
VERSION = "1.1.0"
DIMENSIONS = (
    "violence", "fear", "language", "sexual_content", "substances",
    "dangerous_imitation", "complexity", "accessibility",
)
RATINGS = {"NOT_ASSESSED", "NONE", "LOW", "MODERATE", "HIGH", "NOT_APPLICABLE"}
RESIDUAL_RATINGS = {"LOW", "MODERATE", "HIGH", "NOT_APPLICABLE"}


def _valid_timestamp(value: Any) -> bool:
    """Require an ISO-8601 timestamp with an explicit UTC offset."""
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return False
    return parsed.tzinfo is not None and parsed.utcoffset() is not None


@dataclass
class AgeDecision:
    item_id: str
    algorithm_version: str
    status: str
    minimum_age: int | None
    maximum_age: int | None
    age_label: str | None
    age_rationale: str | None
    content_suitability_review: dict[str, str]
    risk_controls: dict[str, dict[str, Any]]
    confidence: float
    reasons: list[str]
    warnings: list[str]
    required_followups: list[str]
    requires_human_approval: bool = True
    decision: dict[str, Any] | None = None


def classify(brief: dict[str, Any]) -> AgeDecision:
    if not isinstance(brief, dict):
        raise ValueError("brief должен быть JSON-объектом")
    raw = brief.get("age_group")
    if raw is not None and not isinstance(raw, dict):
        raise ValueError("age_group должен быть объектом")
    raw = raw or {}
    lo, hi = raw.get("minimum_age"), raw.get("maximum_age")
    for name, value in (("minimum_age", lo), ("maximum_age", hi)):
        if value is not None and (
            isinstance(value, bool) or not isinstance(value, int) or value < 0 or value > 120
        ):
            raise ValueError(f"{name} должен быть целым числом от 0 до 120")
    if lo is not None and hi is not None and lo > hi:
        raise ValueError("minimum_age не может превышать maximum_age")

    label, rationale = raw.get("label"), raw.get("rationale")
    for name, value in (("label", label), ("rationale", rationale)):
        if value is not None and (not isinstance(value, str) or not value.strip()):
            raise ValueError(f"{name} должен быть непустой строкой")

    review = brief.get("content_suitability_review", {})
    if not isinstance(review, dict):
        raise ValueError("content_suitability_review должен быть объектом")
    clean: dict[str, str] = {}
    for key in DIMENSIONS:
        value = review.get(key, "NOT_ASSESSED")
        if not isinstance(value, str) or value not in RATINGS:
            raise ValueError(f"Недопустимое значение {key}: {value}")
        clean[key] = value

    supplied_controls = brief.get("risk_controls", {})
    if not isinstance(supplied_controls, dict):
        raise ValueError("risk_controls должен быть объектом")
    elevated = {key for key, value in clean.items() if value in {"MODERATE", "HIGH"}}
    controls: dict[str, dict[str, Any]] = {}
    follow: list[str] = []
    warnings: list[str] = []
    reasons: list[str] = []

    for key in sorted(elevated):
        record = supplied_controls.get(key)
        if not isinstance(record, dict):
            follow.append(f"{key}: добавить экспертную оценку, evidence и меры снижения риска.")
            continue
        evidence = record.get("evidence_refs")
        mitigation = record.get("mitigation")
        residual = record.get("residual_rating")
        reviewer = record.get("reviewed_by")
        reviewed_at = record.get("reviewed_at")
        valid_evidence = (
            isinstance(evidence, list)
            and bool(evidence)
            and all(isinstance(item, str) and item.strip() for item in evidence)
        )
        valid_mitigation = isinstance(mitigation, str) and bool(mitigation.strip())
        valid_residual = isinstance(residual, str) and residual in RESIDUAL_RATINGS
        valid_reviewer = isinstance(reviewer, str) and bool(reviewer.strip())
        if not valid_evidence or not valid_mitigation or not valid_residual or not valid_reviewer or not _valid_timestamp(reviewed_at):
            follow.append(
                f"{key}: требуются evidence_refs, mitigation, residual_rating, reviewed_by "
                "и reviewed_at с часовым поясом."
            )
            continue
        controls[key] = {
            "evidence_refs": [item.strip() for item in evidence],
            "mitigation": mitigation.strip(),
            "residual_rating": residual,
            "reviewed_by": reviewer.strip(),
            "reviewed_at": reviewed_at.strip(),
        }

    if lo is None or hi is None:
        follow.append("Указать нижнюю и верхнюю границы возрастной группы.")
    if not label:
        follow.append("Задать понятную возрастную маркировку/название группы.")
    if not rationale:
        follow.append("Обосновать возрастную группу с учётом аудитории и содержания.")
    unassessed = [key for key, value in clean.items() if value == "NOT_ASSESSED"]
    if unassessed:
        follow.append("Завершить проверку уместности содержания: " + ", ".join(unassessed) + ".")
    if lo is not None and hi is not None:
        reasons.append(
            "Возрастной диапазон задан явно; автоматическая система не назначает возраст "
            "по жанру или платформе."
        )
    if elevated:
        warnings.append(
            "Есть MODERATE/HIGH факторы: решение требует документированной экспертной "
            "оценки; наличие мер снижения риска не означает отсутствие остаточного риска."
        )
    if elevated and len(controls) == len(elevated):
        reasons.append("Для каждого MODERATE/HIGH фактора зафиксированы evidence, mitigation и экспертная оценка остаточного риска.")

    risk_review_complete = elevated.issubset(controls)
    status = "NEEDS_INPUT" if follow else ("NEEDS_REVIEW" if elevated and not risk_review_complete else "READY_FOR_APPROVAL")
    approval = brief.get("decision")
    approved = (
        isinstance(approval, dict)
        and approval.get("status") == "APPROVED"
        and isinstance(approval.get("approved_by"), str)
        and bool(approval["approved_by"].strip())
        and _valid_timestamp(approval.get("approved_at"))
    )
    if approved and status == "READY_FOR_APPROVAL":
        status = "LOCKED"
    elif approval is not None and not approved:
        warnings.append("Аттестация некорректна или неполна; утверждение не принято.")
    elif approved:
        warnings.append("Утверждение не принято: остаются вопросы или экспертные риски.")

    return AgeDecision(
        ITEM_ID, VERSION, status, lo, hi, label.strip() if label else None,
        rationale.strip() if rationale else None, clean, controls,
        1.0 if lo is not None and hi is not None and rationale else 0.0,
        reasons, warnings, follow, True, approval if status == "LOCKED" else None,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brief", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        result = json.dumps(
            asdict(classify(json.loads(args.brief.read_text(encoding="utf-8")))),
            ensure_ascii=False, indent=2,
        ) + "\n"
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
