#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEN-PROD-025: compile an immutable, branching artifact version register."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any

ITEM_ID = "GEN-PROD-025"
VERSION = "1.0.0"
ARTIFACT_FIELDS = {"artifact_id", "artifact_type", "name", "versions"}
VERSION_FIELDS = {"version_id", "version", "parent_version_id", "change_type", "summary",
                  "content_sha256", "created_by", "created_at", "status", "evidence",
                  "approved_by", "approved_at"}
CHANGE_TYPES = {"initial", "major", "minor", "patch"}
VERSION_STATUSES = {"draft", "review", "approved", "rejected", "superseded"}
SEMVER = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")


def _text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}: требуется непустая строка")
    return value.strip()


def _timestamp(value: Any, field: str) -> str:
    raw = _text(value, field)
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})", raw):
        raise ValueError(f"{field}: требуется timezone-aware ISO-8601")
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field}: некорректная дата") from exc
    if parsed.utcoffset() is None:
        raise ValueError(f"{field}: часовой пояс обязателен")
    return raw


def _semver(value: Any, field: str) -> tuple[int, int, int]:
    raw = _text(value, field)
    match = SEMVER.fullmatch(raw)
    if not match:
        raise ValueError(f"{field}: требуется SemVer MAJOR.MINOR.PATCH")
    return tuple(int(part) for part in match.groups())


def _strings(value: Any, field: str, *, required: bool = False) -> list[str]:
    if not isinstance(value, list) or any(not isinstance(x, str) or not x.strip() for x in value):
        raise ValueError(f"{field} должен быть списком непустых строк")
    result = list(dict.fromkeys(x.strip() for x in value))
    if required and not result:
        raise ValueError(f"{field} не может быть пустым")
    return result


def _digest(payload: dict[str, Any]) -> str:
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _check_bump(parent: tuple[int, int, int], child: tuple[int, int, int], change: str, label: str) -> None:
    major, minor, patch = parent
    if change == "major":
        expected = (major + 1, 0, 0)
    elif change == "minor":
        expected = (major, minor + 1, 0)
    elif change == "patch":
        expected = (major, minor, patch + 1)
    else:
        raise ValueError(f"{label}: дочерняя версия не может иметь change_type=initial")
    if child != expected:
        raise ValueError(f"{label}: версия {child} не соответствует change_type={change}; ожидается {expected}")


def compile_version_register(brief: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(brief, dict):
        raise ValueError("Versioning Brief должен быть JSON-объектом")
    allowed = {"project_id", "versioning_reviewed", "artifacts", "decision"}
    unknown = sorted(set(brief) - allowed)
    if unknown:
        raise ValueError(f"неизвестные поля верхнего уровня: {unknown}")
    project_id = _text(brief.get("project_id"), "project_id")
    reviewed = brief.get("versioning_reviewed")
    if not isinstance(reviewed, bool):
        raise ValueError("versioning_reviewed должен быть boolean")
    raw_artifacts = brief.get("artifacts")
    if not isinstance(raw_artifacts, list):
        raise ValueError("artifacts должен быть массивом")

    artifacts: list[dict[str, Any]] = []
    artifact_ids: set[str] = set()
    version_total = 0
    approved_total = 0
    missing: list[str] = []
    if not raw_artifacts:
        missing.append("artifacts")

    for index, raw_artifact in enumerate(raw_artifacts):
        label = f"artifacts[{index}]"
        if not isinstance(raw_artifact, dict):
            raise ValueError(f"{label} должен быть объектом")
        extra = sorted(set(raw_artifact) - ARTIFACT_FIELDS)
        if extra:
            raise ValueError(f"{label}: неизвестные поля {extra}")
        artifact_id = _text(raw_artifact.get("artifact_id"), f"{label}.artifact_id")
        if artifact_id in artifact_ids:
            raise ValueError(f"Повторный artifact_id: {artifact_id}")
        artifact_ids.add(artifact_id)
        artifact_type = _text(raw_artifact.get("artifact_type"), f"{label}.artifact_type")
        name = _text(raw_artifact.get("name"), f"{label}.name")
        raw_versions = raw_artifact.get("versions")
        if not isinstance(raw_versions, list) or not raw_versions:
            missing.append(f"{artifact_id}.versions")
            raw_versions = []
        versions: dict[str, dict[str, Any]] = {}
        semvers: set[str] = set()
        parsed_versions: dict[str, tuple[int, int, int]] = {}
        for vindex, raw_version in enumerate(raw_versions):
            vlabel = f"{artifact_id}.versions[{vindex}]"
            if not isinstance(raw_version, dict):
                raise ValueError(f"{vlabel} должен быть объектом")
            extra_version = sorted(set(raw_version) - VERSION_FIELDS)
            if extra_version:
                raise ValueError(f"{vlabel}: неизвестные поля {extra_version}")
            version_id = _text(raw_version.get("version_id"), f"{vlabel}.version_id")
            if version_id in versions:
                raise ValueError(f"{artifact_id}: повторный version_id {version_id}")
            semver_raw = _text(raw_version.get("version"), f"{vlabel}.version")
            semver_tuple = _semver(semver_raw, f"{vlabel}.version")
            if semver_raw in semvers:
                raise ValueError(f"{artifact_id}: повторная версия {semver_raw}")
            semvers.add(semver_raw)
            parsed_versions[version_id] = semver_tuple
            parent_id = raw_version.get("parent_version_id")
            if parent_id is not None:
                parent_id = _text(parent_id, f"{vlabel}.parent_version_id")
            change_type = _text(raw_version.get("change_type"), f"{vlabel}.change_type")
            if change_type not in CHANGE_TYPES:
                raise ValueError(f"{vlabel}.change_type: допустимы {sorted(CHANGE_TYPES)}")
            summary = _text(raw_version.get("summary"), f"{vlabel}.summary")
            content_hash = _text(raw_version.get("content_sha256"), f"{vlabel}.content_sha256").lower()
            if not re.fullmatch(r"[0-9a-f]{64}", content_hash):
                raise ValueError(f"{vlabel}.content_sha256: требуется 64 hex-символа SHA-256")
            created_by = _text(raw_version.get("created_by"), f"{vlabel}.created_by")
            created_at = _timestamp(raw_version.get("created_at"), f"{vlabel}.created_at")
            status = _text(raw_version.get("status"), f"{vlabel}.status")
            if status not in VERSION_STATUSES:
                raise ValueError(f"{vlabel}.status: допустимы {sorted(VERSION_STATUSES)}")
            evidence = _strings(raw_version.get("evidence", []), f"{vlabel}.evidence")
            if not evidence:
                missing.append(f"{version_id}.evidence")
            approved_by = raw_version.get("approved_by")
            approved_at = raw_version.get("approved_at")
            if status == "approved":
                approved_by = _text(approved_by, f"{vlabel}.approved_by")
                approved_at = _timestamp(approved_at, f"{vlabel}.approved_at")
                approved_total += 1
            elif approved_by not in (None, "") or approved_at not in (None, ""):
                raise ValueError(f"{vlabel}: approval fields допустимы только для approved")
            versions[version_id] = {
                "version_id": version_id, "version": semver_raw,
                "parent_version_id": parent_id, "change_type": change_type,
                "summary": summary, "content_sha256": content_hash,
                "created_by": created_by, "created_at": created_at,
                "status": status, "evidence": evidence,
                "approved_by": approved_by, "approved_at": approved_at,
            }

        roots = [v for v in versions.values() if v["parent_version_id"] is None]
        if versions and len(roots) != 1:
            raise ValueError(f"{artifact_id}: требуется ровно одна корневая версия")
        if roots and roots[0]["change_type"] != "initial":
            raise ValueError(f"{artifact_id}: корневая версия должна иметь change_type=initial")
        children: dict[str, list[str]] = {version_id: [] for version_id in versions}
        indegree = {version_id: 0 for version_id in versions}
        for version_id, version in versions.items():
            parent_id = version["parent_version_id"]
            if parent_id is None:
                continue
            if parent_id not in versions:
                raise ValueError(f"{artifact_id}/{version_id}: неизвестный parent_version_id {parent_id}")
            if parent_id == version_id:
                raise ValueError(f"{artifact_id}/{version_id}: self-parent запрещён")
            _check_bump(parsed_versions[parent_id], parsed_versions[version_id], version["change_type"], version_id)
            children[parent_id].append(version_id)
            indegree[version_id] += 1
        ready = sorted(version_id for version_id, degree in indegree.items() if degree == 0)
        order: list[str] = []
        while ready:
            current = ready.pop(0)
            order.append(current)
            for child in sorted(children[current]):
                indegree[child] -= 1
                if indegree[child] == 0:
                    ready.append(child)
                    ready.sort()
        if len(order) != len(versions):
            raise ValueError(f"{artifact_id}: граф версий содержит цикл")
        if versions and len(order) != len(versions):
            raise ValueError(f"{artifact_id}: история версий не связна")

        ordered_versions = [versions[version_id] for version_id in sorted(versions, key=lambda x: (parsed_versions[x], x))]
        version_total += len(ordered_versions)
        artifacts.append({
            "artifact_id": artifact_id, "artifact_type": artifact_type,
            "name": name, "versions": ordered_versions,
            "version_count": len(ordered_versions),
            "approved_version_count": sum(v["status"] == "approved" for v in ordered_versions),
        })

    if not reviewed:
        missing.append("versioning_reviewed")
    artifacts.sort(key=lambda item: item["artifact_id"])
    result: dict[str, Any] = {
        "item_id": ITEM_ID, "algorithm_version": VERSION, "project_id": project_id,
        "artifacts": artifacts, "artifact_count": len(artifacts),
        "version_count": version_total, "approved_version_count": approved_total,
        "status": "NEEDS_INPUT" if missing else "READY_FOR_APPROVAL",
        "missing_fields": sorted(set(missing)),
        "warnings": [
            "The register does not store or retrieve binary content.",
            "A declared SHA-256 is not verified against bytes by this compiler."
        ],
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
                "approved_at": _timestamp(decision.get("approved_at"), "decision.approved_at"),
                "identity_verified": False,
            }
        elif state not in {"APPROVED", "PENDING", "REJECTED", None}:
            raise ValueError("decision.status: допустимы APPROVED, PENDING, REJECTED")
    result["version_register_sha256"] = _digest(result)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Versioning Brief JSON")
    parser.add_argument("--output", type=Path, help="Version Register Manifest JSON")
    args = parser.parse_args(argv)
    try:
        result = compile_version_register(json.loads(args.input.read_text(encoding="utf-8")))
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
