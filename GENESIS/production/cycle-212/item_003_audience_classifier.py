#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEN-PROD-003: define and validate the intended audience profile."""
from __future__ import annotations
import argparse, json, sys
from datetime import datetime
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

ITEM_ID = "GEN-PROD-003"
VERSION = "1.1.0"
FIELDS = ("needs", "interests", "viewing_context", "accessibility_needs", "prior_knowledge")

@dataclass
class AudienceDecision:
    item_id: str
    algorithm_version: str
    status: str
    primary_audience: dict[str, Any] | None
    secondary_audiences: list[dict[str, Any]]
    excluded_audiences: list[str]
    audience_rationale: str | None
    confidence: float
    reasons: list[str]
    warnings: list[str]
    required_followups: list[str]
    requires_human_approval: bool = True
    decision: dict[str, Any] | None = None

def _profile(value: Any, field: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"{field} должен быть объектом")
    name = value.get("name")
    if not isinstance(name, str) or not name.strip():
        raise ValueError(f"{field}.name обязателен")
    result = {"name": name.strip()}
    accessibility_status = value.get("accessibility_review_status", "NOT_ASSESSED")
    if not isinstance(accessibility_status, str) or accessibility_status not in {"ASSESSED_NEEDS", "ASSESSED_NONE", "NOT_ASSESSED"}:
        raise ValueError(f"{field}.accessibility_review_status недопустим")
    accessibility_evidence = value.get("accessibility_review_evidence", [])
    if not isinstance(accessibility_evidence, list) or any(not isinstance(x, str) or not x.strip() for x in accessibility_evidence):
        raise ValueError(f"{field}.accessibility_review_evidence должен быть массивом непустых строк")
    accessibility_evidence = [x.strip() for x in accessibility_evidence]
    if accessibility_status != "NOT_ASSESSED" and not accessibility_evidence:
        raise ValueError(f"{field}: завершённая проверка доступности требует evidence")
    result["accessibility_review_status"] = accessibility_status
    result["accessibility_review_evidence"] = accessibility_evidence
    for key in FIELDS:
        item = value.get(key, [])
        if not isinstance(item, list) or any(not isinstance(x, str) or not x.strip() for x in item):
            raise ValueError(f"{field}.{key} должен быть массивом непустых строк")
        cleaned = [x.strip() for x in item]
        if len({x.casefold() for x in cleaned}) != len(cleaned):
            raise ValueError(f"{field}.{key} содержит дубликаты")
        result[key] = cleaned
    description = value.get("description")
    if description is not None and (not isinstance(description, str) or not description.strip()):
        raise ValueError(f"{field}.description должен быть непустой строкой")
    if description:
        result["description"] = description.strip()
    if accessibility_status == "ASSESSED_NONE" and result["accessibility_needs"]:
        raise ValueError(f"{field}: ASSESSED_NONE несовместим с перечисленными accessibility_needs")
    if accessibility_status == "ASSESSED_NEEDS" and not result["accessibility_needs"]:
        raise ValueError(f"{field}: ASSESSED_NEEDS требует перечислить accessibility_needs")
    return result

def _valid_timestamp(value: Any) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        return parsed.tzinfo is not None and parsed.utcoffset() is not None
    except ValueError:
        return False

def classify(brief: dict[str, Any]) -> AudienceDecision:
    if not isinstance(brief, dict):
        raise ValueError("brief должен быть JSON-объектом")
    raw = brief.get("primary_audience")
    primary = _profile(raw, "primary_audience") if raw is not None else None
    secondary_raw = brief.get("secondary_audiences", [])
    if not isinstance(secondary_raw, list):
        raise ValueError("secondary_audiences должен быть массивом")
    secondary = [_profile(x, f"secondary_audiences[{i}]") for i, x in enumerate(secondary_raw)]
    names = [x["name"].casefold() for x in ([primary] if primary else []) + secondary]
    if len(names) != len(set(names)):
        raise ValueError("Сегменты аудитории должны иметь уникальные названия")
    excluded = brief.get("excluded_audiences", [])
    if not isinstance(excluded, list) or any(not isinstance(x, str) or not x.strip() for x in excluded):
        raise ValueError("excluded_audiences должен быть массивом непустых строк")
    excluded = [x.strip() for x in excluded]
    if len({x.casefold() for x in excluded}) != len(excluded):
        raise ValueError("excluded_audiences содержит дубликаты")
    threshold = brief.get("secondary_audience_review_threshold")
    if threshold is not None and (isinstance(threshold, bool) or not isinstance(threshold, int) or threshold < 1):
        raise ValueError("secondary_audience_review_threshold должен быть положительным целым числом или null")
    rationale = brief.get("audience_rationale")
    if rationale is not None and (not isinstance(rationale, str) or not rationale.strip()):
        raise ValueError("audience_rationale должен быть непустой строкой")
    followups, warnings, reasons = [], [], []
    if primary:
        reasons.append("Основной сегмент аудитории явно задан в брифе; алгоритм не выводит аудиторию из жанра или платформы.")
    else:
        followups.append("Определить один основной сегмент целевой аудитории.")
    if primary:
        missing = [k for k in ("needs", "interests", "viewing_context", "prior_knowledge") if not primary[k]]
        if missing:
            followups.append("Описать для основного сегмента: " + ", ".join(missing) + ".")
    if not rationale:
        followups.append("Обосновать выбор целевой аудитории и связь с основной целью произведения.")
    if primary and primary["accessibility_review_status"] == "NOT_ASSESSED":
        warnings.append("Потребности доступности основного сегмента не оценены; провести проверку и приложить evidence.")
    if threshold is not None and len(secondary) > threshold:
        warnings.append(f"Число вторичных сегментов превышает настраиваемый порог проекта ({threshold}); проверьте адресность.")
    approval = brief.get("decision")
    approved = (isinstance(approval, dict) and approval.get("status") == "APPROVED"
                and isinstance(approval.get("approved_by"), str) and approval["approved_by"].strip()
                and _valid_timestamp(approval.get("approved_at")))
    if approval is not None and not approved:
        warnings.append("Запись утверждения неполна или некорректна; она не может блокировать профиль.")
    status = "NEEDS_INPUT" if followups else ("NEEDS_REVIEW" if warnings else "READY_FOR_APPROVAL")
    if approved and status == "READY_FOR_APPROVAL":
        status = "LOCKED"
    elif approved:
        warnings.append("Утверждение не принято: остаются вопросы или предупреждения.")
    return AudienceDecision(ITEM_ID, VERSION, status, primary, secondary,
        excluded, rationale.strip() if rationale else None,
        1.0 if primary and rationale and primary["accessibility_review_status"] != "NOT_ASSESSED" else 0.0, reasons, warnings, followups, True,
        approval if status == "LOCKED" else None)

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brief", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        result = json.dumps(asdict(classify(json.loads(args.brief.read_text(encoding="utf-8")))),
                            ensure_ascii=False, indent=2) + "\n"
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
