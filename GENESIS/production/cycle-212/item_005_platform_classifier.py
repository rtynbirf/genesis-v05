#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEN-PROD-005: define the intended viewing platform(s), not distribution format."""
from __future__ import annotations
import argparse, json, sys
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

ITEM_ID = "GEN-PROD-005"
VERSION = "1.1.0"
CATEGORIES = {"cinema", "television", "streaming_service", "web_video", "social_video",
              "mobile_app", "educational_platform", "other"}
CONTEXT_FIELDS = ("device", "screen", "audio", "connectivity", "viewing_environment",
                  "accessibility_requirements")

@dataclass
class PlatformDecision:
    item_id: str
    algorithm_version: str
    status: str
    primary_platform: dict[str, Any] | None
    secondary_platforms: list[dict[str, Any]]
    playback_context: dict[str, str]
    platform_constraints: list[str]
    rationale: str | None
    confidence: float
    reasons: list[str]
    warnings: list[str]
    required_followups: list[str]
    distinction_from_distribution: str
    requires_human_approval: bool = True
    decision: dict[str, Any] | None = None

def _platform(value: Any, field: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"{field} должен быть объектом")
    name, category = value.get("name"), value.get("category")
    if not isinstance(name, str) or not name.strip():
        raise ValueError(f"{field}.name обязателен")
    if category not in CATEGORIES:
        raise ValueError(f"{field}.category должен быть одним из: {', '.join(sorted(CATEGORIES))}")
    notes = value.get("notes")
    if notes is not None and (not isinstance(notes, str) or not notes.strip()):
        raise ValueError(f"{field}.notes должен быть непустой строкой")
    result = {"name": name.strip(), "category": category}
    if notes:
        result["notes"] = notes.strip()
    return result

def _valid_aware_timestamp(value: Any) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return False
    return parsed.tzinfo is not None and parsed.utcoffset() is not None

def classify(brief: dict[str, Any]) -> PlatformDecision:
    if not isinstance(brief, dict):
        raise ValueError("brief должен быть JSON-объектом")
    raw = brief.get("viewing_platform")
    if raw is not None and not isinstance(raw, dict):
        raise ValueError("viewing_platform должен быть объектом")
    raw = raw or {}
    primary_raw = raw.get("primary")
    primary = _platform(primary_raw, "viewing_platform.primary") if primary_raw is not None else None
    secondary_raw = raw.get("secondary", [])
    if not isinstance(secondary_raw, list):
        raise ValueError("viewing_platform.secondary должен быть массивом")
    secondary = [_platform(x, f"viewing_platform.secondary[{i}]") for i, x in enumerate(secondary_raw)]
    names = [p["name"].casefold() for p in ([primary] if primary else []) + secondary]
    if len(names) != len(set(names)):
        raise ValueError("Платформы должны иметь уникальные названия")
    context = raw.get("playback_context", {})
    if not isinstance(context, dict):
        raise ValueError("playback_context должен быть объектом")
    clean_context = {}
    for key in CONTEXT_FIELDS:
        value = context.get(key)
        if value is not None and (not isinstance(value, str) or not value.strip()):
            raise ValueError(f"playback_context.{key} должен быть непустой строкой")
        if value:
            clean_context[key] = value.strip()
    constraints = raw.get("platform_constraints", [])
    if not isinstance(constraints, list) or any(not isinstance(x, str) or not x.strip() for x in constraints):
        raise ValueError("platform_constraints должен быть массивом непустых строк")
    rationale = raw.get("rationale")
    if rationale is not None and (not isinstance(rationale, str) or not rationale.strip()):
        raise ValueError("viewing_platform.rationale должен быть непустой строкой")
    followups, warnings, reasons = [], [], []
    if not primary:
        followups.append("Указать одну основную предполагаемую платформу просмотра.")
    if not rationale:
        followups.append("Обосновать выбор основной платформы с учётом цели и аудитории.")
    if not clean_context:
        followups.append("Описать условия просмотра: устройство, экран, звук, среду или доступность.")
    if primary:
        reasons.append("Основная платформа указана явно; алгоритм не выводит её из жанра, аудитории или типа произведения.")
    if primary and primary["category"] in {"social_video", "mobile_app"} and "screen" not in clean_context:
        warnings.append("Для платформы с вероятным просмотром на малом экране требуется явно проверить читаемость изображения и текста.")
    if primary and primary["category"] == "cinema" and "audio" not in clean_context:
        warnings.append("Для кинопросмотра требуется подтвердить условия многоканального/зального звука либо ограничения площадки.")
    status = "NEEDS_INPUT" if followups else ("NEEDS_REVIEW" if warnings else "READY_FOR_APPROVAL")
    approval = raw.get("decision")
    approved = (
        isinstance(approval, dict)
        and approval.get("status") == "APPROVED"
        and isinstance(approval.get("approved_by"), str)
        and bool(approval["approved_by"].strip())
        and _valid_aware_timestamp(approval.get("approved_at"))
    )
    if isinstance(approval, dict) and approval.get("status") == "APPROVED" and not approved:
        warnings.append("Аттестация APPROVED неполная или некорректная: нужны непустой approved_by и корректный ISO-8601 approved_at с часовым поясом.")
        status = "NEEDS_REVIEW"
    if approved and status == "READY_FOR_APPROVAL":
        status = "LOCKED"
    elif approved:
        warnings.append("Утверждение не принято: остаются вопросы или предупреждения.")
    return PlatformDecision(
        ITEM_ID, VERSION, status, primary, secondary, clean_context,
        [x.strip() for x in constraints], rationale.strip() if rationale else None,
        1.0 if primary and rationale and clean_context else 0.0, reasons, warnings, followups,
        "Платформа просмотра описывает целевую среду воспроизведения; формат распространения (пункт 6) фиксируется отдельно.",
        True, approval if status == "LOCKED" else None)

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
