#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEN-PROD-023: compile a safe project directory and identifier manifest."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path, PurePosixPath
from typing import Any

ITEM_ID = "GEN-PROD-023"
VERSION = "1.0.0"
ENTITY_TYPES = {"sequence", "episode", "scene", "shot", "character", "environment",
                "prop", "asset", "audio", "document", "task", "version"}
ENTITY_FIELDS = {"entity_type", "local_id", "name", "evidence"}
DIRECTORY_TEMPLATE = (
    "00_management", "01_research", "02_concept", "03_story",
    "04_design/characters", "04_design/environments", "04_design/props",
    "05_preproduction/storyboard", "05_preproduction/animatic", "05_preproduction/previs",
    "06_assets/source", "06_assets/working", "06_assets/approved",
    "07_production/scenes", "07_production/renders", "07_production/audio",
    "08_postproduction/edit", "08_postproduction/compositing", "08_postproduction/sound",
    "09_delivery/masters", "09_delivery/platform_exports",
    "10_archive", "99_evidence",
)


def _text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}: требуется непустая строка")
    return value.strip()


def _slug(value: Any, field: str) -> str:
    raw = _text(value, field)
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", raw):
        raise ValueError(f"{field}: используйте lowercase ASCII slug (a-z, 0-9, дефис)")
    return raw


def _safe_relative_path(value: Any, field: str) -> str:
    raw = _text(value, field)
    if "\\" in raw or any(ord(ch) < 32 for ch in raw):
        raise ValueError(f"{field}: недопустимые символы пути")
    path = PurePosixPath(raw)
    if path.is_absolute() or raw.startswith("/") or any(part in {"", ".", ".."} for part in raw.split("/")):
        raise ValueError(f"{field}: требуется безопасный относительный путь без traversal")
    if not re.fullmatch(r"[A-Za-z0-9._/-]+", raw):
        raise ValueError(f"{field}: разрешены только ASCII-буквы, цифры, точка, дефис, подчёркивание и /")
    return path.as_posix().rstrip("/")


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


def compile_project_structure(brief: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(brief, dict):
        raise ValueError("Project Brief должен быть JSON-объектом")
    project_id = _text(brief.get("project_id"), "project_id")
    project_slug = _slug(brief.get("project_slug"), "project_slug")
    root_path = _safe_relative_path(brief.get("root_path"), "root_path")
    prefix = _text(brief.get("id_prefix"), "id_prefix")
    if not re.fullmatch(r"[A-Z][A-Z0-9]{1,11}", prefix):
        raise ValueError("id_prefix: 2–12 символов A-Z/0-9, первый символ — буква")
    reviewed = brief.get("structure_reviewed")
    if not isinstance(reviewed, bool):
        raise ValueError("structure_reviewed должен быть boolean")
    raw_entities = brief.get("entities", [])
    if not isinstance(raw_entities, list):
        raise ValueError("entities должен быть массивом")

    entities: list[dict[str, Any]] = []
    seen_local: set[str] = set()
    seen_local_casefold: set[str] = set()
    seen_pairs: set[tuple[str, str]] = set()
    missing: list[str] = []
    for index, raw in enumerate(raw_entities):
        label = f"entities[{index}]"
        if not isinstance(raw, dict):
            raise ValueError(f"{label} должен быть объектом")
        unknown = sorted(set(raw) - ENTITY_FIELDS)
        if unknown:
            raise ValueError(f"{label}: неизвестные поля {unknown}")
        entity_type = _text(raw.get("entity_type"), f"{label}.entity_type")
        if entity_type not in ENTITY_TYPES:
            raise ValueError(f"{label}.entity_type: допустимы {sorted(ENTITY_TYPES)}")
        local_id = _text(raw.get("local_id"), f"{label}.local_id")
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", local_id):
            raise ValueError(f"{label}.local_id: недопустимый формат")
        pair = (entity_type, local_id)
        if pair in seen_pairs or local_id in seen_local or local_id.casefold() in seen_local_casefold:
            raise ValueError(f"Повторный local_id в проекте (с учётом регистра): {local_id}")
        seen_pairs.add(pair)
        seen_local.add(local_id)
        seen_local_casefold.add(local_id.casefold())
        name = _text(raw.get("name"), f"{label}.name")
        evidence = raw.get("evidence")
        if not isinstance(evidence, list) or any(not isinstance(x, str) or not x.strip() for x in evidence):
            raise ValueError(f"{label}.evidence должен быть списком непустых строк")
        evidence = sorted(set(x.strip() for x in evidence))
        if not evidence:
            missing.append(f"{local_id}.evidence")
        entities.append({
            "entity_type": entity_type, "local_id": local_id, "name": name,
            "identifier": f"{prefix}-{entity_type.upper()}-{local_id}",
            "evidence": evidence,
        })
    if not entities:
        missing.append("entities")
    if not reviewed:
        missing.append("structure_reviewed")
    entities.sort(key=lambda item: (item["entity_type"], item["local_id"]))
    directories = [f"{root_path}/{project_slug}/{entry}" for entry in DIRECTORY_TEMPLATE]
    result: dict[str, Any] = {
        "item_id": ITEM_ID, "algorithm_version": VERSION, "project_id": project_id,
        "project_slug": project_slug, "root_path": root_path,
        "directories": directories,
        "identifier_format": f"{prefix}-{{ENTITY_TYPE}}-{{LOCAL_ID}}",
        "identifier_rules": {
            "entity_type": "uppercase enum token",
            "local_id": "immutable project-unique local identifier",
            "display_name_mutable": True,
        },
        "entities": entities, "entity_count": len(entities),
        "status": "NEEDS_INPUT" if missing else "READY_FOR_APPROVAL",
        "missing_fields": sorted(set(missing)),
        "warnings": [
            "Каталоги перечислены декларативно; этот алгоритм не создаёт их в удалённом хранилище.",
            "Идентификаторы не следует переиспользовать после удаления сущности.",
        ],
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
                result["warnings"].append("Утверждение не применено: структура или реестр сущностей неполны.")
        elif state in {"PENDING", "REJECTED", None}:
            result["warnings"].append("Ожидается человеческое утверждение структуры проекта.")
        else:
            raise ValueError("decision.status: допустимы APPROVED, PENDING, REJECTED")
    result["manifest_sha256"] = _digest(result)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Project Brief JSON")
    parser.add_argument("--output", type=Path, help="Project Structure Manifest JSON (stdout by default)")
    args = parser.parse_args(argv)
    try:
        result = compile_project_structure(json.loads(args.input.read_text(encoding="utf-8")))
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
