#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEN-PROD-016: compile an explicit visual and narrative scale brief."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

ITEM_ID = "GEN-PROD-016"
VERSION = "1.0.0"
VISUAL_SCALES = {"intimate", "local", "regional", "global", "cosmic"}
NARRATIVE_SCALES = {"moment", "short_form", "feature", "episodic", "multi_season", "franchise"}


def _text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}: требуется непустая строка")
    return value.strip()


def _approval_timestamp(value: Any) -> str:
    timestamp = _text(value, "decision.approved_at")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})", timestamp):
        raise ValueError("decision.approved_at: требуется timezone-aware ISO-8601")
    try:
        parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("decision.approved_at: некорректная дата") from exc
    if parsed.utcoffset() is None:
        raise ValueError("decision.approved_at: часовой пояс обязателен")
    return timestamp


def _digest(value: dict[str, Any]) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def compile_scale_profile(brief: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(brief, dict):
        raise ValueError("Project Brief должен быть JSON-объектом")
    project_id = _text(brief.get("project_id"), "project_id")
    scale = brief.get("scale")
    if not isinstance(scale, dict):
        raise ValueError("scale должен быть объектом")
    allowed = {
        "visual", "narrative", "visual_scope", "narrative_scope",
        "rationale", "constraints",
    }
    unknown = sorted(set(scale) - allowed)
    if unknown:
        raise ValueError(f"Неизвестные поля scale: {unknown}")

    missing = []
    visual = scale.get("visual")
    narrative = scale.get("narrative")
    if visual is None:
        missing.append("scale.visual")
    elif not isinstance(visual, str) or visual not in VISUAL_SCALES:
        raise ValueError(f"scale.visual: допустимо {sorted(VISUAL_SCALES)}")
    if narrative is None:
        missing.append("scale.narrative")
    elif not isinstance(narrative, str) or narrative not in NARRATIVE_SCALES:
        raise ValueError(f"scale.narrative: допустимо {sorted(NARRATIVE_SCALES)}")

    text_fields = {}
    for field in ("visual_scope", "narrative_scope", "rationale"):
        value = scale.get(field)
        if value is None or (isinstance(value, str) and not value.strip()):
            missing.append(f"scale.{field}")
        elif not isinstance(value, str):
            raise ValueError(f"scale.{field}: ожидается строка")
        else:
            text_fields[field] = value.strip()

    constraints = scale.get("constraints", [])
    if not isinstance(constraints, list) or any(
        not isinstance(value, str) or not value.strip() for value in constraints
    ):
        raise ValueError("scale.constraints: ожидается список непустых строк")

    result: dict[str, Any] = {
        "item_id": ITEM_ID,
        "algorithm_version": VERSION,
        "project_id": project_id,
        "visual_scale": visual,
        "narrative_scale": narrative,
        "visual_scope": text_fields.get("visual_scope"),
        "narrative_scope": text_fields.get("narrative_scope"),
        "rationale": text_fields.get("rationale"),
        "constraints": [value.strip() for value in constraints],
        "status": "NEEDS_INPUT" if missing else "READY_FOR_APPROVAL",
        "missing_fields": missing,
        "warnings": [],
        "requires_human_approval": True,
    }

    decision = brief.get("decision")
    if decision is not None:
        if not isinstance(decision, dict):
            raise ValueError("decision должен быть объектом")
        status = decision.get("status")
        if status == "APPROVED":
            approved_by = _text(decision.get("approved_by"), "decision.approved_by")
            approved_at = _approval_timestamp(decision.get("approved_at"))
            if not missing:
                result["status"] = "LOCKED"
                result["approval"] = {
                    "status": "APPROVED",
                    "approved_by": approved_by,
                    "approved_at": approved_at,
                    "identity_verified": False,
                }
            else:
                result["warnings"].append("Утверждение не применено: обязательные поля не заполнены.")
        elif status not in {"PENDING", "REJECTED", None}:
            raise ValueError("decision.status: допустимы APPROVED, PENDING, REJECTED")
        else:
            result["warnings"].append("Ожидается человеческое утверждение масштаба.")

    result["profile_sha256"] = _digest(result)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        result = compile_scale_profile(json.loads(args.input.read_text(encoding="utf-8")))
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
