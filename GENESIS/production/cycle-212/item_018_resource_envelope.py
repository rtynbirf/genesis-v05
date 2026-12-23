#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEN-PROD-018: compile an explicit, evidence-backed resource envelope."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

ITEM_ID = "GEN-PROD-018"
VERSION = "1.1.0"
BUDGET_STATUSES = {"known", "resource_only", "not_set"}
RESOURCE_CATEGORIES = {"people", "software", "hardware", "facilities", "services", "materials", "other"}
RESOURCE_STATUSES = {"available", "requested", "unavailable"}
RESOURCE_FIELDS = {"resource_id", "category", "name", "quantity", "unit", "status", "evidence", "available_period"}


def _text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}: требуется непустая строка")
    return value.strip()


def _timestamp(value: Any) -> str:
    value = _text(value, "decision.approved_at")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})", value):
        raise ValueError("decision.approved_at: требуется timezone-aware ISO-8601")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("decision.approved_at: некорректная дата") from exc
    if parsed.utcoffset() is None:
        raise ValueError("decision.approved_at: часовой пояс обязателен")
    return value


def _digest(value: dict[str, Any]) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _compile_resource(item: Any, index: int, seen: set[str], missing: list[str]) -> dict[str, Any]:
    prefix = f"resources[{index}]"
    if not isinstance(item, dict):
        raise ValueError(f"{prefix} должен быть объектом")
    unknown = sorted(set(item) - RESOURCE_FIELDS)
    if unknown:
        raise ValueError(f"{prefix}: неизвестные поля {unknown}")

    resource_id = _text(item.get("resource_id"), f"{prefix}.resource_id")
    if resource_id in seen:
        raise ValueError(f"Дублирующийся resource_id: {resource_id}")
    seen.add(resource_id)

    category = _text(item.get("category"), f"{prefix}.category")
    if category not in RESOURCE_CATEGORIES:
        raise ValueError(f"{prefix}.category: допустимы {sorted(RESOURCE_CATEGORIES)}")
    name = _text(item.get("name"), f"{prefix}.name")
    unit = _text(item.get("unit"), f"{prefix}.unit")
    status = _text(item.get("status"), f"{prefix}.status")
    if status not in RESOURCE_STATUSES:
        raise ValueError(f"{prefix}.status: допустимы {sorted(RESOURCE_STATUSES)}")

    quantity = item.get("quantity")
    if isinstance(quantity, bool) or not isinstance(quantity, (int, float)):
        raise ValueError(f"{prefix}.quantity должен быть числом")
    if not math.isfinite(quantity) or quantity <= 0:
        raise ValueError(f"{prefix}.quantity должен быть конечным положительным числом")

    evidence = item.get("evidence", [])
    if not isinstance(evidence, list) or any(not isinstance(x, str) or not x.strip() for x in evidence):
        raise ValueError(f"{prefix}.evidence должен быть списком непустых строк")
    normalized_evidence = sorted(set(x.strip() for x in evidence))
    if status == "available" and not normalized_evidence:
        missing.append(f"{prefix}.evidence")

    result = {
        "resource_id": resource_id,
        "category": category,
        "name": name,
        "quantity": quantity,
        "unit": unit,
        "status": status,
        "evidence": normalized_evidence,
    }
    if item.get("available_period") is not None:
        result["available_period"] = _text(item["available_period"], f"{prefix}.available_period")
    return result


def compile_resource_envelope(brief: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(brief, dict):
        raise ValueError("Project Brief должен быть JSON-объектом")
    project_id = _text(brief.get("project_id"), "project_id")
    budget = brief.get("budget")
    if not isinstance(budget, dict):
        raise ValueError("budget должен быть объектом")
    unknown_budget = sorted(set(budget) - {"status", "amount", "currency"})
    if unknown_budget:
        raise ValueError(f"budget: неизвестные поля {unknown_budget}")
    budget_status = _text(budget.get("status"), "budget.status")
    if budget_status not in BUDGET_STATUSES:
        raise ValueError(f"budget.status: допустимы {sorted(BUDGET_STATUSES)}")

    normalized_budget: dict[str, Any] = {"status": budget_status}
    missing: list[str] = []
    if budget_status == "known":
        if "amount" not in budget or isinstance(budget["amount"], bool):
            raise ValueError("budget.amount обязателен для known")
        try:
            amount = Decimal(str(budget["amount"]))
        except (InvalidOperation, ValueError) as exc:
            raise ValueError("budget.amount должен быть числом") from exc
        if not amount.is_finite() or amount < 0:
            raise ValueError("budget.amount должен быть конечным неотрицательным числом")
        currency = _text(budget.get("currency"), "budget.currency").upper()
        if not re.fullmatch(r"[A-Z]{3}", currency):
            raise ValueError("budget.currency должен быть трёхбуквенным кодом валюты")
        normalized_budget.update({"amount": format(amount, "f"), "currency": currency})
    elif budget_status == "not_set":
        missing.append("budget.amount/currency or explicit resource_only decision")

    raw_resources = brief.get("resources", [])
    if not isinstance(raw_resources, list):
        raise ValueError("resources должен быть массивом")
    seen: set[str] = set()
    resources = [_compile_resource(item, i, seen, missing) for i, item in enumerate(raw_resources)]

    available = sum(item["status"] == "available" for item in resources)
    requested = sum(item["status"] == "requested" for item in resources)
    unavailable = sum(item["status"] == "unavailable" for item in resources)
    if budget_status == "resource_only" and available == 0:
        missing.append("at least one evidenced available resource")

    assumptions = brief.get("assumptions", [])
    if not isinstance(assumptions, list) or any(not isinstance(x, str) or not x.strip() for x in assumptions):
        raise ValueError("assumptions должен быть списком непустых строк")

    status = "NEEDS_INPUT" if missing else "READY_FOR_APPROVAL"
    result: dict[str, Any] = {
        "item_id": ITEM_ID,
        "algorithm_version": VERSION,
        "project_id": project_id,
        "budget": normalized_budget,
        "resources": sorted(resources, key=lambda x: x["resource_id"]),
        "available_resource_count": available,
        "requested_resource_count": requested,
        "unavailable_resource_count": unavailable,
        "assumptions": [x.strip() for x in assumptions],
        "status": status,
        "missing_fields": sorted(set(missing)),
        "warnings": [],
        "requires_human_approval": True,
    }

    decision = brief.get("decision")
    if decision is not None:
        if not isinstance(decision, dict):
            raise ValueError("decision должен быть объектом")
        unknown_decision = sorted(set(decision) - {"status", "approved_by", "approved_at"})
        if unknown_decision:
            raise ValueError(f"decision: неизвестные поля {unknown_decision}")
        decision_status = decision.get("status")
        if decision_status == "APPROVED":
            approved_by = _text(decision.get("approved_by"), "decision.approved_by")
            approved_at = _timestamp(decision.get("approved_at"))
            if not missing:
                result["status"] = "LOCKED"
                result["approval"] = {
                    "status": "APPROVED",
                    "approved_by": approved_by,
                    "approved_at": approved_at,
                    "identity_verified": False,
                }
            else:
                result["warnings"].append("Утверждение не применено: ресурсный конверт неполон.")
        elif decision_status in {"PENDING", "REJECTED", None}:
            result["warnings"].append("Ожидается человеческое утверждение ресурсного конверта.")
        else:
            raise ValueError("decision.status: допустимы APPROVED, PENDING, REJECTED")

    result["envelope_sha256"] = _digest(result)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Project Brief JSON")
    parser.add_argument("--output", type=Path, help="Output envelope JSON (stdout by default)")
    args = parser.parse_args(argv)
    try:
        result = compile_resource_envelope(json.loads(args.input.read_text(encoding="utf-8")))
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
