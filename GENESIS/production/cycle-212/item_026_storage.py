#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEN-PROD-026: compile a secure-by-declaration storage and materials manifest."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit
from typing import Any

ITEM_ID = "GEN-PROD-026"
VERSION = "1.0.0"
URI_SCHEMES = {"https", "s3", "gs", "az"}
STORAGE_KINDS = {"object_storage", "version_control", "shared_drive", "local_workspace", "archive", "other"}
ACCESS_SCOPES = {"private", "team", "project", "public"}
BACKUP_STATES = {"verified", "configured", "unknown", "not_configured"}
MATERIAL_CATEGORIES = {"source", "working", "approved", "delivery", "archive"}
CLASSIFICATIONS = {"public", "internal", "confidential", "restricted"}
LOCATION_FIELDS = {"storage_id", "provider", "uri", "kind", "owner_id", "access_scope",
                   "encryption_at_rest", "backup_state", "evidence"}
MATERIAL_FIELDS = {"material_id", "name", "category", "storage_id", "locator", "version_id",
                   "content_sha256", "classification", "retention_policy", "evidence"}


def _text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}: требуется непустая строка")
    return value.strip()


def _strings(value: Any, field: str) -> list[str]:
    if not isinstance(value, list) or any(not isinstance(x, str) or not x.strip() for x in value):
        raise ValueError(f"{field} должен быть списком непустых строк")
    return sorted(set(x.strip() for x in value))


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


def _uri(value: Any, field: str) -> str:
    raw = _text(value, field)
    if any(ord(ch) < 32 for ch in raw) or "\\" in raw:
        raise ValueError(f"{field}: недопустимые символы")
    parts = urlsplit(raw)
    if parts.scheme not in URI_SCHEMES or not parts.netloc:
        raise ValueError(f"{field}: разрешены URI схемы {sorted(URI_SCHEMES)} с authority")
    if parts.username or parts.password:
        raise ValueError(f"{field}: credentials нельзя встраивать в URI")
    if any(segment in {".", ".."} for segment in parts.path.split("/")):
        raise ValueError(f"{field}: traversal в URI запрещён")
    return raw


def _locator(value: Any, field: str) -> str:
    raw = _text(value, field)
    if any(ord(ch) < 32 for ch in raw) or "\\" in raw:
        raise ValueError(f"{field}: недопустимые символы")
    parts = urlsplit(raw)
    if parts.scheme:
        return _uri(raw, field)
    if raw.startswith("/") or re.match(r"^[A-Za-z]:", raw):
        raise ValueError(f"{field}: требуется относительный locator или URI")
    if any(segment in {"", ".", ".."} for segment in raw.split("/")):
        raise ValueError(f"{field}: пустые сегменты и traversal запрещены")
    if not re.fullmatch(r"[A-Za-z0-9._/-]+", raw):
        raise ValueError(f"{field}: недопустимые символы относительного пути")
    return raw


def _digest(payload: dict[str, Any]) -> str:
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def compile_storage_manifest(brief: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(brief, dict):
        raise ValueError("Storage Brief должен быть JSON-объектом")
    allowed = {"project_id", "storage_reviewed", "team_member_ids", "version_ids",
               "storage_locations", "materials", "decision"}
    unknown = sorted(set(brief) - allowed)
    if unknown:
        raise ValueError(f"неизвестные поля верхнего уровня: {unknown}")
    project_id = _text(brief.get("project_id"), "project_id")
    reviewed = brief.get("storage_reviewed")
    if not isinstance(reviewed, bool):
        raise ValueError("storage_reviewed должен быть boolean")
    team_ids = set(_strings(brief.get("team_member_ids"), "team_member_ids"))
    version_ids = set(_strings(brief.get("version_ids"), "version_ids"))
    if not version_ids:
        missing_version_catalog = True
    else:
        missing_version_catalog = False

    raw_locations = brief.get("storage_locations")
    raw_materials = brief.get("materials")
    if not isinstance(raw_locations, list) or not isinstance(raw_materials, list):
        raise ValueError("storage_locations и materials должны быть массивами")
    missing: list[str] = ["version_ids"] if missing_version_catalog else []
    if not raw_locations:
        missing.append("storage_locations")
    if not raw_materials:
        missing.append("materials")

    locations: dict[str, dict[str, Any]] = {}
    for index, raw in enumerate(raw_locations):
        label = f"storage_locations[{index}]"
        if not isinstance(raw, dict):
            raise ValueError(f"{label} должен быть объектом")
        extra = sorted(set(raw) - LOCATION_FIELDS)
        if extra:
            raise ValueError(f"{label}: неизвестные поля {extra}")
        storage_id = _text(raw.get("storage_id"), f"{label}.storage_id")
        if storage_id in locations:
            raise ValueError(f"Повторный storage_id: {storage_id}")
        provider = _text(raw.get("provider"), f"{label}.provider")
        uri = _uri(raw.get("uri"), f"{label}.uri")
        kind = _text(raw.get("kind"), f"{label}.kind")
        if kind not in STORAGE_KINDS:
            raise ValueError(f"{label}.kind: допустимы {sorted(STORAGE_KINDS)}")
        owner = _text(raw.get("owner_id"), f"{label}.owner_id")
        if owner not in team_ids:
            raise ValueError(f"{storage_id}: owner_id отсутствует в team roster")
        scope = _text(raw.get("access_scope"), f"{label}.access_scope")
        if scope not in ACCESS_SCOPES:
            raise ValueError(f"{label}.access_scope: допустимы {sorted(ACCESS_SCOPES)}")
        encryption = raw.get("encryption_at_rest")
        if encryption is not None and not isinstance(encryption, bool):
            raise ValueError(f"{label}.encryption_at_rest должен быть boolean или null")
        backup = _text(raw.get("backup_state"), f"{label}.backup_state")
        if backup not in BACKUP_STATES:
            raise ValueError(f"{label}.backup_state: допустимы {sorted(BACKUP_STATES)}")
        evidence = _strings(raw.get("evidence", []), f"{label}.evidence")
        if not evidence:
            missing.append(f"{storage_id}.evidence")
        if backup == "verified" and not evidence:
            missing.append(f"{storage_id}.backup_evidence")
        locations[storage_id] = {
            "storage_id": storage_id, "provider": provider, "uri": uri,
            "kind": kind, "owner_id": owner, "access_scope": scope,
            "encryption_at_rest": encryption, "backup_state": backup,
            "evidence": evidence,
        }

    materials: list[dict[str, Any]] = []
    seen_materials: set[str] = set()
    for index, raw in enumerate(raw_materials):
        label = f"materials[{index}]"
        if not isinstance(raw, dict):
            raise ValueError(f"{label} должен быть объектом")
        extra = sorted(set(raw) - MATERIAL_FIELDS)
        if extra:
            raise ValueError(f"{label}: неизвестные поля {extra}")
        material_id = _text(raw.get("material_id"), f"{label}.material_id")
        if material_id in seen_materials:
            raise ValueError(f"Повторный material_id: {material_id}")
        seen_materials.add(material_id)
        name = _text(raw.get("name"), f"{label}.name")
        category = _text(raw.get("category"), f"{label}.category")
        if category not in MATERIAL_CATEGORIES:
            raise ValueError(f"{label}.category: допустимы {sorted(MATERIAL_CATEGORIES)}")
        storage_id = _text(raw.get("storage_id"), f"{label}.storage_id")
        if locations and storage_id not in locations:
            raise ValueError(f"{material_id}: неизвестный storage_id {storage_id}")
        locator = _locator(raw.get("locator"), f"{label}.locator")
        version_id = raw.get("version_id")
        if version_id is None or (isinstance(version_id, str) and not version_id.strip()):
            missing.append(f"{material_id}.version_id")
            version_id = None
        else:
            version_id = _text(version_id, f"{label}.version_id")
            if version_id not in version_ids:
                raise ValueError(f"{material_id}: version_id отсутствует в GEN-PROD-025")
        content_hash = _text(raw.get("content_sha256"), f"{label}.content_sha256").lower()
        if not re.fullmatch(r"[0-9a-f]{64}", content_hash):
            raise ValueError(f"{label}.content_sha256: требуется 64 hex-символа SHA-256")
        classification = _text(raw.get("classification"), f"{label}.classification")
        if classification not in CLASSIFICATIONS:
            raise ValueError(f"{label}.classification: допустимы {sorted(CLASSIFICATIONS)}")
        if storage_id in locations and classification in {"confidential", "restricted"} and locations[storage_id]["access_scope"] == "public":
            raise ValueError(f"{material_id}: {classification} материал нельзя размещать в public storage")
        retention = _text(raw.get("retention_policy"), f"{label}.retention_policy")
        evidence = _strings(raw.get("evidence", []), f"{label}.evidence")
        if not evidence:
            missing.append(f"{material_id}.evidence")
        materials.append({
            "material_id": material_id, "name": name, "category": category,
            "storage_id": storage_id, "locator": locator, "version_id": version_id,
            "content_sha256": content_hash, "classification": classification,
            "retention_policy": retention, "evidence": evidence,
        })

    if not reviewed:
        missing.append("storage_reviewed")
    locations_list = [locations[key] for key in sorted(locations)]
    materials.sort(key=lambda item: item["material_id"])
    warnings = [
        "URI availability and access permissions are not probed.",
        "Declared hashes are not recomputed from stored bytes.",
        "Encryption and backup settings are recorded, not configured by this compiler."
    ]
    if any(item["classification"] in {"confidential", "restricted"} for item in materials):
        if any(loc["encryption_at_rest"] is not True for loc in locations_list):
            warnings.append("At least one confidential/restricted material is mapped to storage without confirmed encryption_at_rest=true.")
    if any(loc["backup_state"] != "verified" for loc in locations_list):
        warnings.append("At least one storage location lacks verified backup evidence.")

    result: dict[str, Any] = {
        "item_id": ITEM_ID, "algorithm_version": VERSION, "project_id": project_id,
        "storage_locations": locations_list, "materials": materials,
        "storage_count": len(locations_list), "material_count": len(materials),
        "category_counts": dict(sorted(Counter(x["category"] for x in materials).items())),
        "classification_counts": dict(sorted(Counter(x["classification"] for x in materials).items())),
        "status": "NEEDS_INPUT" if missing else "READY_FOR_APPROVAL",
        "missing_fields": sorted(set(missing)), "warnings": warnings,
        "requires_human_approval": True,
    }
    decision = brief.get("decision")
    if decision is not None:
        if not isinstance(decision, dict) or set(decision) - {"status", "approved_by", "approved_at"}:
            raise ValueError("decision: ожидаются status, approved_by, approved_at")
        state = decision.get("status")
        if state == "APPROVED" and not missing:
            result["status"] = "LOCKED"
            result["approval"] = {
                "status": "APPROVED",
                "approved_by": _text(decision.get("approved_by"), "decision.approved_by"),
                "approved_at": _timestamp(decision.get("approved_at")),
                "identity_verified": False,
            }
        elif state not in {"APPROVED", "PENDING", "REJECTED", None}:
            raise ValueError("decision.status: допустимы APPROVED, PENDING, REJECTED")
    result["storage_manifest_sha256"] = _digest(result)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Storage Brief JSON")
    parser.add_argument("--output", type=Path, help="Storage Manifest JSON")
    args = parser.parse_args(argv)
    try:
        result = compile_storage_manifest(json.loads(args.input.read_text(encoding="utf-8")))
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
