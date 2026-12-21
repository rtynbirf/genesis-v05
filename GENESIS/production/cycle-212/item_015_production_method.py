#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEN-PROD-015: deterministic production-method profile compiler.

The algorithm validates an explicit human choice; it never chooses a method.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

ITEM_ID = "GEN-PROD-015"
VERSION = "1.0.0"

METHODS = {"2d", "3d", "stop_motion", "hybrid", "motion_graphics", "mixed"}
CONCRETE_METHODS = {"2d", "3d", "stop_motion", "motion_graphics"}
COMPOSITION_MODES = {"hybrid": "integrated", "mixed": "sequence_based"}


def _text(value: Any, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name}: требуется непустая строка")
    return value.strip()


def _timestamp(value: Any) -> str:
    value = _text(value, "decision.approved_at")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})", value):
        raise ValueError("decision.approved_at: требуется timezone-aware ISO-8601 timestamp")
    from datetime import datetime
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("decision.approved_at: некорректная дата/время") from exc
    if parsed.utcoffset() is None:
        raise ValueError("decision.approved_at: часовой пояс обязателен")
    return value


def _canonical_hash(value: dict[str, Any]) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def compile_method_profile(brief: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(brief, dict):
        raise ValueError("Project Brief должен быть JSON-объектом")
    project_id = _text(brief.get("project_id"), "project_id")
    choice = brief.get("production_method")
    if not isinstance(choice, dict):
        raise ValueError("production_method должен быть объектом")
    allowed = {"primary", "components", "composition_mode", "rationale", "constraints"}
    unknown = sorted(set(choice) - allowed)
    if unknown:
        raise ValueError(f"Неизвестные поля production_method: {unknown}")

    missing: list[str] = []
    primary = choice.get("primary")
    if primary is None:
        missing.append("production_method.primary")
    elif not isinstance(primary, str) or primary not in METHODS:
        raise ValueError(f"production_method.primary: ожидается одно из {sorted(METHODS)}")

    rationale = choice.get("rationale")
    if rationale is None or (isinstance(rationale, str) and not rationale.strip()):
        missing.append("production_method.rationale")
    elif not isinstance(rationale, str):
        raise ValueError("production_method.rationale: ожидается строка")

    components = choice.get("components", [])
    if not isinstance(components, list) or any(
        not isinstance(item, str) or item not in CONCRETE_METHODS for item in components
    ):
        raise ValueError(f"production_method.components: допустимы только {sorted(CONCRETE_METHODS)}")
    if len(components) != len(set(components)):
        raise ValueError("production_method.components: повторяющиеся технологии недопустимы")

    composition_mode = choice.get("composition_mode")
    if primary in COMPOSITION_MODES:
        if len(components) < 2:
            missing.append("production_method.components (at least two distinct methods)")
        expected_mode = COMPOSITION_MODES[primary]
        if composition_mode is None:
            missing.append("production_method.composition_mode")
        elif composition_mode != expected_mode:
            raise ValueError(
                f"production_method.composition_mode: для {primary} требуется {expected_mode}"
            )
    else:
        if components:
            raise ValueError("production_method.components допустимы только для hybrid или mixed")
        if composition_mode is not None:
            raise ValueError("production_method.composition_mode допустим только для hybrid или mixed")

    constraints = choice.get("constraints", [])
    if not isinstance(constraints, list) or any(
        not isinstance(item, str) or not item.strip() for item in constraints
    ):
        raise ValueError("production_method.constraints: ожидается список непустых строк")

    profile_status = "NEEDS_INPUT" if missing else "READY_FOR_APPROVAL"
    profile: dict[str, Any] = {
        "item_id": ITEM_ID,
        "algorithm_version": VERSION,
        "project_id": project_id,
        "status": profile_status,
        "primary": primary,
        "components": sorted(components),
        "composition_mode": composition_mode,
        "rationale": rationale.strip() if isinstance(rationale, str) else None,
        "constraints": [item.strip() for item in constraints],
        "missing_fields": missing,
        "validation_errors": [],
        "warnings": [],
        "requires_human_approval": True,
    }

    decision = brief.get("decision")
    if decision is not None:
        if not isinstance(decision, dict):
            raise ValueError("decision должен быть объектом")
        decision_status = decision.get("status")
        if decision_status == "APPROVED":
            approved_by = _text(decision.get("approved_by"), "decision.approved_by")
            approved_at = _timestamp(decision.get("approved_at"))
            if missing:
                profile["warnings"].append("Аттестация не применена: профиль содержит обязательные пробелы.")
            else:
                profile["status"] = "LOCKED"
                profile["approval"] = {
                    "status": "APPROVED",
                    "approved_by": approved_by,
                    "approved_at": approved_at,
                    "identity_verified": False,
                }
        elif decision_status in {"PENDING", "REJECTED", None}:
            profile["warnings"].append("Человеческое решение отсутствует или не является APPROVED.")
        else:
            raise ValueError("decision.status: допустимы APPROVED, PENDING или REJECTED")

    profile["profile_sha256"] = _canonical_hash(profile)
    return profile


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Project Brief JSON")
    parser.add_argument("--output", type=Path, help="Output profile JSON (stdout by default)")
    args = parser.parse_args(argv)
    try:
        result = compile_method_profile(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
