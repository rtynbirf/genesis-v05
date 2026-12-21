#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEN-PROD-022: compile an evidence-backed production regulation."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

ITEM_ID = "GEN-PROD-022"
VERSION = "1.0.0"
AREAS = {"workflow", "communication", "quality", "approval", "security", "assets", "escalation", "other"}
RULE_FIELDS = {"rule_id", "area", "statement", "owner", "applies_to", "evidence", "mandatory"}
PROCEDURE_FIELDS = {"procedure_id", "trigger", "steps", "owner", "output", "evidence"}


def _text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}: требуется непустая строка")
    return value.strip()


def _strings(value: Any, field: str, *, required: bool = False) -> list[str]:
    if not isinstance(value, list) or any(not isinstance(x, str) or not x.strip() for x in value):
        raise ValueError(f"{field} должен быть списком непустых строк")
    # Keep authored order: procedure steps and escalation routes are sequences.
    normalized = list(dict.fromkeys(x.strip() for x in value))
    if required and not normalized:
        raise ValueError(f"{field} не может быть пустым")
    return normalized


def _timestamp(value: Any) -> str:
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
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def compile_production_regulation(brief: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(brief, dict):
        raise ValueError("Project Brief должен быть JSON-объектом")
    project_id = _text(brief.get("project_id"), "project_id")
    reviewed = brief.get("regulation_reviewed")
    if not isinstance(reviewed, bool):
        raise ValueError("regulation_reviewed должен быть boolean")

    scope_raw = brief.get("scope")
    if not isinstance(scope_raw, dict):
        raise ValueError("scope должен быть объектом")
    unknown_scope = sorted(set(scope_raw) - {"included", "excluded", "assumptions"})
    if unknown_scope:
        raise ValueError(f"scope: неизвестные поля {unknown_scope}")
    scope = {
        "included": _strings(scope_raw.get("included", []), "scope.included"),
        "excluded": _strings(scope_raw.get("excluded", []), "scope.excluded"),
        "assumptions": _strings(scope_raw.get("assumptions", []), "scope.assumptions"),
    }
    missing: list[str] = []
    for key, values in scope.items():
        if not values:
            missing.append(f"scope.{key}")

    raw_rules = brief.get("rules", [])
    if not isinstance(raw_rules, list):
        raise ValueError("rules должен быть массивом")
    rules: list[dict[str, Any]] = []
    seen_rules: set[str] = set()
    for index, raw in enumerate(raw_rules):
        prefix = f"rules[{index}]"
        if not isinstance(raw, dict):
            raise ValueError(f"{prefix} должен быть объектом")
        unknown = sorted(set(raw) - RULE_FIELDS)
        if unknown:
            raise ValueError(f"{prefix}: неизвестные поля {unknown}")
        rule_id = _text(raw.get("rule_id"), f"{prefix}.rule_id")
        if rule_id in seen_rules:
            raise ValueError(f"Повторный rule_id: {rule_id}")
        seen_rules.add(rule_id)
        area = _text(raw.get("area"), f"{prefix}.area")
        if area not in AREAS:
            raise ValueError(f"{prefix}.area: допустимы {sorted(AREAS)}")
        statement = _text(raw.get("statement"), f"{prefix}.statement")
        owner = raw.get("owner")
        if not isinstance(owner, str) or not owner.strip():
            missing.append(f"{rule_id}.owner")
        applies_to = _strings(raw.get("applies_to", []), f"{prefix}.applies_to")
        if not applies_to:
            missing.append(f"{rule_id}.applies_to")
        evidence = _strings(raw.get("evidence", []), f"{prefix}.evidence")
        if not evidence:
            missing.append(f"{rule_id}.evidence")
        mandatory = raw.get("mandatory")
        if not isinstance(mandatory, bool):
            raise ValueError(f"{prefix}.mandatory должен быть boolean")
        rules.append({
            "rule_id": rule_id, "area": area, "statement": statement,
            "owner": owner.strip() if isinstance(owner, str) else "",
            "applies_to": applies_to, "evidence": evidence, "mandatory": mandatory,
        })
    if not rules:
        missing.append("rules")
    rules.sort(key=lambda item: item["rule_id"])

    raw_procedures = brief.get("procedures", [])
    if not isinstance(raw_procedures, list):
        raise ValueError("procedures должен быть массивом")
    procedures: list[dict[str, Any]] = []
    seen_procedures: set[str] = set()
    for index, raw in enumerate(raw_procedures):
        prefix = f"procedures[{index}]"
        if not isinstance(raw, dict):
            raise ValueError(f"{prefix} должен быть объектом")
        unknown = sorted(set(raw) - PROCEDURE_FIELDS)
        if unknown:
            raise ValueError(f"{prefix}: неизвестные поля {unknown}")
        procedure_id = _text(raw.get("procedure_id"), f"{prefix}.procedure_id")
        if procedure_id in seen_procedures:
            raise ValueError(f"Повторный procedure_id: {procedure_id}")
        seen_procedures.add(procedure_id)
        trigger = _text(raw.get("trigger"), f"{prefix}.trigger")
        steps = _strings(raw.get("steps", []), f"{prefix}.steps", required=True)
        owner = raw.get("owner")
        if not isinstance(owner, str) or not owner.strip():
            missing.append(f"{procedure_id}.owner")
        output = _text(raw.get("output"), f"{prefix}.output")
        evidence = _strings(raw.get("evidence", []), f"{prefix}.evidence")
        if not evidence:
            missing.append(f"{procedure_id}.evidence")
        procedures.append({
            "procedure_id": procedure_id, "trigger": trigger, "steps": steps,
            "owner": owner.strip() if isinstance(owner, str) else "",
            "output": output, "evidence": evidence,
        })
    if not procedures:
        missing.append("procedures")
    procedures.sort(key=lambda item: item["procedure_id"])

    escalation_raw = brief.get("escalation")
    if not isinstance(escalation_raw, dict):
        raise ValueError("escalation должен быть объектом")
    unknown_escalation = sorted(set(escalation_raw) - {"route", "response_target", "evidence"})
    if unknown_escalation:
        raise ValueError(f"escalation: неизвестные поля {unknown_escalation}")
    escalation = {
        "route": _strings(escalation_raw.get("route", []), "escalation.route"),
        "response_target": _text(escalation_raw.get("response_target"), "escalation.response_target"),
        "evidence": _strings(escalation_raw.get("evidence", []), "escalation.evidence"),
    }
    if not escalation["route"]:
        missing.append("escalation.route")
    if not escalation["evidence"]:
        missing.append("escalation.evidence")
    if not reviewed:
        missing.append("regulation_reviewed")

    result: dict[str, Any] = {
        "item_id": ITEM_ID, "algorithm_version": VERSION, "project_id": project_id,
        "scope": scope, "rules": rules, "procedures": procedures, "escalation": escalation,
        "rule_count": len(rules), "mandatory_rule_count": sum(r["mandatory"] for r in rules),
        "procedure_count": len(procedures),
        "status": "NEEDS_INPUT" if missing else "READY_FOR_APPROVAL",
        "missing_fields": sorted(set(missing)),
        "warnings": ["Регламент фиксирует предоставленные правила; он не создаёт юридические нормы, SLA или сроки ответа."],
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
            approved_by = _text(decision.get("approved_by"), "decision.approved_by")
            approved_at = _timestamp(decision.get("approved_at"))
            if not missing:
                result["status"] = "LOCKED"
                result["approval"] = {"status": "APPROVED", "approved_by": approved_by,
                                      "approved_at": approved_at, "identity_verified": False}
            else:
                result["warnings"].append("Утверждение не применено: производственный регламент неполон.")
        elif state in {"PENDING", "REJECTED", None}:
            result["warnings"].append("Ожидается человеческое утверждение производственного регламента.")
        else:
            raise ValueError("decision.status: допустимы APPROVED, PENDING, REJECTED")
    result["regulation_sha256"] = _digest(result)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Project Brief JSON")
    parser.add_argument("--output", type=Path, help="Production Regulation JSON (stdout by default)")
    args = parser.parse_args(argv)
    try:
        result = compile_production_regulation(json.loads(args.input.read_text(encoding="utf-8")))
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
