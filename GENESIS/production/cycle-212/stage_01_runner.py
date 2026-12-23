#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Deterministic, resumable execution for GENESIS production strategy items 001-030.

Dependencies are data dependencies, not merely scheduling edges. An algorithm with
upstream dependencies must explicitly accept an `upstream` keyword argument.
Artifacts are reusable only when source, input, algorithm code/version and every
upstream artifact digest match. Execution never implies acceptance.
"""
from __future__ import annotations

import argparse
import dataclasses
import hashlib
import importlib.util
import inspect
import json
import os
import re
import sys
import tempfile
from pathlib import Path
from typing import Any

ITEMS: dict[int, tuple[str, str]] = {
    1: ("item_001_format_classifier.py", "classify"),
    2: ("item_002_purpose_classifier.py", "classify"),
    3: ("item_003_audience_classifier.py", "classify"),
    4: ("item_004_age_classifier.py", "classify"),
    5: ("item_005_platform_classifier.py", "classify"),
    6: ("item_006_distribution_classifier.py", "classify"),
    7: ("item_007_genre_classifier.py", "classify"),
    8: ("item_008_subgenre_classifier.py", "classify"),
    9: ("item_009_artistic_concept.py", "classify"),
    10: ("item_010_emotional_impact.py", "classify"),
    11: ("item_011_content_mix.py", "classify"),
    12: ("item_012_runtime.py", "classify"),
    13: ("item_013_series_plan.py", "classify"),
    14: ("item_014_technical_profile.py", "compile_profile"),
    15: ("item_015_production_method.py", "compile_method_profile"),
    16: ("item_016_scale_profile.py", "compile_scale_profile"),
    17: ("item_017_constraints_register.py", "compile_constraints_register"),
    18: ("item_018_resource_envelope.py", "compile_resource_envelope"),
    19: ("item_019_calendar_plan.py", "compile_calendar_plan"),
    20: ("item_020_team_roster.py", "compile_team_roster"),
    21: ("item_021_ownership_register.py", "compile_ownership_register"),
    22: ("item_022_production_regulation.py", "compile_production_regulation"),
    23: ("item_023_project_structure.py", "compile_project_structure"),
    24: ("item_024_task_management.py", "compile_task_system"),
    25: ("item_025_versioning.py", "compile_version_register"),
    26: ("item_026_storage.py", "compile_storage_manifest"),
    27: ("item_027_approval_rules.py", "compile_material_approval_rules"),
    28: ("item_028_quality_control.py", "compile_quality_system"),
    29: ("item_029_change_log.py", "compile_change_ledger"),
    30: ("item_030_acceptance_criteria.py", "compile_acceptance_manifest"),
}
ROOT = Path(__file__).resolve().parents[3]
DEFAULT_SOURCE = ROOT / "GENESIS/production/full-cycle-1585/SOURCE_ITEMS_001_1585.md"
SCHEMA_VERSION = "2.0.0"


def canonical_bytes(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def atomic_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(value, ensure_ascii=False, sort_keys=True,
                      indent=2, allow_nan=False).encode("utf-8") + b"\n"
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise


def load_source_titles(source: Path) -> dict[int, str]:
    found: dict[int, str] = {}
    for line in source.read_text(encoding="utf-8-sig").splitlines():
        match = re.match(r"^\s*(\d{1,4})[.)]\s+(.+?)\s*$", line)
        if not match:
            continue
        item_id, title = int(match.group(1)), match.group(2).strip()
        if 1 <= item_id <= 30:
            if item_id in found:
                raise ValueError(f"Повторный исходный ID {item_id}")
            found[item_id] = title
    missing = sorted(set(range(1, 31)) - set(found))
    if missing:
        raise ValueError(f"В SOURCE_ITEMS отсутствуют пункты: {missing}")
    return found


def topological_order(dependencies: dict[int, list[int]]) -> list[int]:
    nodes = set(dependencies)
    indegree = {node: 0 for node in nodes}
    children = {node: [] for node in nodes}
    for node, deps in dependencies.items():
        if len(deps) != len(set(deps)):
            raise ValueError(f"{node}: повторная зависимость")
        for dep in deps:
            if dep not in nodes:
                raise ValueError(f"{node}: зависимость {dep} не входит в текущий план")
            if dep == node:
                raise ValueError(f"{node}: самозависимость")
            indegree[node] += 1
            children[dep].append(node)
    ready = sorted(node for node, degree in indegree.items() if degree == 0)
    ordered: list[int] = []
    while ready:
        node = ready.pop(0)
        ordered.append(node)
        for child in sorted(children[node]):
            indegree[child] -= 1
            if indegree[child] == 0:
                ready.append(child)
                ready.sort()
    if len(ordered) != len(nodes):
        raise ValueError(f"Циклические зависимости: {sorted(n for n, d in indegree.items() if d)}")
    return ordered


def _load_module(item_id: int, items_dir: Path):
    filename, function_name = ITEMS[item_id]
    path = items_dir / filename
    if not path.is_file():
        raise FileNotFoundError(f"{item_id}: отсутствует алгоритм {path}")
    name = f"genesis_stage01_item_{item_id:03d}"
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"{item_id}: невозможно загрузить {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    function = getattr(module, function_name, None)
    if not callable(function):
        raise TypeError(f"{item_id}: {filename} не экспортирует {function_name}()")
    expected = f"GEN-PROD-{item_id:03d}"
    if getattr(module, "ITEM_ID", None) != expected:
        raise ValueError(f"{item_id}: ITEM_ID модуля не равен {expected}")
    return module, function, path


def _jsonable(value: Any) -> Any:
    if dataclasses.is_dataclass(value):
        return dataclasses.asdict(value)
    if hasattr(value, "model_dump") and callable(value.model_dump):
        return value.model_dump(mode="json")
    if hasattr(value, "dict") and callable(value.dict):
        return value.dict()
    if isinstance(value, (dict, list)):
        return value
    raise TypeError(f"Алгоритм вернул неподдерживаемый тип: {type(value).__name__}")


def _read_input(path: Path) -> tuple[dict[str, Any], list[int]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or set(payload) - {"brief", "depends_on"}:
        raise ValueError(f"{path}: ожидается объект с полями brief и depends_on")
    brief, deps = payload.get("brief"), payload.get("depends_on", [])
    if not isinstance(brief, dict):
        raise ValueError(f"{path}: brief должен быть JSON-объектом")
    if not isinstance(deps, list) or any(type(x) is not int or x not in ITEMS for x in deps):
        raise ValueError(f"{path}: depends_on должен содержать ID 1..30")
    if len(deps) != len(set(deps)):
        raise ValueError(f"{path}: повторные depends_on")
    return brief, sorted(deps)


def _read_verified_artifact(path: Path, item_id: int) -> dict[str, Any]:
    artifact = json.loads(path.read_text(encoding="utf-8"))
    if artifact.get("schema_version") != SCHEMA_VERSION:
        raise ValueError(f"{path}: неподдерживаемая schema_version")
    if artifact.get("source_item_id") != item_id:
        raise ValueError(f"{path}: source_item_id не совпадает")
    result = artifact.get("result")
    if not isinstance(result, (dict, list)):
        raise ValueError(f"{path}: отсутствует структурированный result")
    if sha256_bytes(canonical_bytes(result)) != artifact.get("result_sha256"):
        raise ValueError(f"{path}: result SHA-256 не совпадает")
    digest_fields = ("source_sha256", "input_sha256", "algorithm_sha256")
    for field in digest_fields:
        value = artifact.get(field)
        if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value):
            raise ValueError(f"{path}: некорректный {field}")
    algorithm_version = artifact.get("algorithm_version")
    algorithm_item_id = artifact.get("algorithm_item_id")
    if not isinstance(algorithm_version, str) or not algorithm_version.strip():
        raise ValueError(f"{path}: отсутствует algorithm_version")
    if algorithm_item_id != f"GEN-PROD-{item_id:03d}":
        raise ValueError(f"{path}: algorithm_item_id не совпадает с source_item_id")
    upstream_hashes = artifact.get("upstream_result_sha256")
    if not isinstance(upstream_hashes, dict) or any(
        not isinstance(key, str) or not key.isdigit()
        or not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value)
        for key, value in upstream_hashes.items()
    ):
        raise ValueError(f"{path}: некорректный upstream_result_sha256")
    fingerprint_payload = {
        "schema_version": artifact["schema_version"],
        "source_sha256": artifact["source_sha256"],
        "input_sha256": artifact["input_sha256"],
        "algorithm_sha256": artifact["algorithm_sha256"],
        "algorithm_version": algorithm_version,
        "upstream_result_sha256": upstream_hashes,
    }
    expected_fingerprint = sha256_bytes(canonical_bytes(fingerprint_payload))
    if artifact.get("fingerprint") != expected_fingerprint:
        raise ValueError(f"{path}: fingerprint provenance не совпадает")
    return artifact



def _read_current_artifact(item_id: int, source_hash: str, inputs_dir: Path,
                           output_dir: Path, items_dir: Path,
                           visiting: set[int] | None = None) -> dict[str, Any]:
    """Verify an external artifact against today's source, input, code and full lineage."""
    visiting = set() if visiting is None else visiting
    if item_id in visiting:
        raise ValueError(f"Циклическая provenance-зависимость: {sorted(visiting | {item_id})}")
    visiting.add(item_id)
    try:
        input_path = inputs_dir / f"{item_id:03d}.json"
        if not input_path.is_file():
            raise ValueError(f"Нет текущего входа для upstream-пункта {item_id}")
        _, dependencies = _read_input(input_path)
        module, _, module_path = _load_module(item_id, items_dir)
        artifact_path = output_dir / f"GEN-PROD-{item_id:03d}.json"
        if not artifact_path.is_file():
            raise ValueError(f"Отсутствует upstream-артефакт {item_id}")
        artifact = _read_verified_artifact(artifact_path, item_id)

        current_upstream = {
            dep: _read_current_artifact(dep, source_hash, inputs_dir, output_dir,
                                        items_dir, visiting)
            for dep in dependencies
        }
        upstream_hashes = {str(dep): current_upstream[dep]["result_sha256"]
                           for dep in dependencies}
        module_version = str(getattr(module, "VERSION", "unknown"))
        expected_payload = {
            "schema_version": SCHEMA_VERSION,
            "source_sha256": source_hash,
            "input_sha256": sha256_file(input_path),
            "algorithm_sha256": sha256_file(module_path),
            "algorithm_version": module_version,
            "upstream_result_sha256": upstream_hashes,
        }
        expected_fingerprint = sha256_bytes(canonical_bytes(expected_payload))
        if artifact.get("fingerprint") != expected_fingerprint:
            raise ValueError(
                f"Устаревший upstream-артефакт {item_id}: изменились источник, "
                "вход, алгоритм или один из upstream-результатов"
            )
        return artifact
    finally:
        visiting.remove(item_id)

def _supports_upstream(function: Any) -> bool:
    parameters = inspect.signature(function).parameters
    return "upstream" in parameters or any(
        p.kind is inspect.Parameter.VAR_KEYWORD for p in parameters.values()
    )


def execute_stage(source: Path, inputs_dir: Path, output_dir: Path,
                  items_dir: Path, item_ids: list[int] | None = None) -> dict[str, Any]:
    titles = load_source_titles(source)
    selected = sorted(set(range(1, 31) if item_ids is None else item_ids))
    if not selected or any(type(x) is not int or x not in ITEMS for x in selected):
        raise ValueError("Запрошены недопустимые ID; допустимы 1..30")

    inputs: dict[int, dict[str, Any]] = {}
    dependencies: dict[int, list[int]] = {}
    input_hashes: dict[int, str] = {}
    for item_id in selected:
        path = inputs_dir / f"{item_id:03d}.json"
        if not path.is_file():
            raise FileNotFoundError(f"Нет входного брифа для пункта {item_id}: {path}")
        brief, deps = _read_input(path)
        inputs[item_id], dependencies[item_id] = brief, deps
        input_hashes[item_id] = sha256_file(path)

    output_dir.mkdir(parents=True, exist_ok=True)
    external = sorted({dep for deps in dependencies.values() for dep in deps if dep not in selected})
    artifacts: dict[int, dict[str, Any]] = {}
    source_hash = sha256_file(source)
    for dep in external:
        artifacts[dep] = _read_current_artifact(
            dep, source_hash, inputs_dir, output_dir, items_dir
        )

    order = topological_order({node: [dep for dep in deps if dep in selected]
                               for node, deps in dependencies.items()})
    completed: list[dict[str, Any]] = []

    for item_id in order:
        module, function, module_path = _load_module(item_id, items_dir)
        algorithm_version = str(getattr(module, "VERSION", "unknown"))
        algorithm_hash = sha256_file(module_path)
        upstream = {dep: artifacts[dep]["result"] for dep in dependencies[item_id]}
        upstream_hashes = {str(dep): artifacts[dep]["result_sha256"]
                           for dep in dependencies[item_id]}
        fingerprint_payload = {
            "schema_version": SCHEMA_VERSION,
            "source_sha256": source_hash,
            "input_sha256": input_hashes[item_id],
            "algorithm_sha256": algorithm_hash,
            "algorithm_version": algorithm_version,
            "upstream_result_sha256": upstream_hashes,
        }
        fingerprint = sha256_bytes(canonical_bytes(fingerprint_payload))
        artifact_path = output_dir / f"GEN-PROD-{item_id:03d}.json"

        if artifact_path.is_file():
            old = _read_verified_artifact(artifact_path, item_id)
            if old.get("fingerprint") == fingerprint:
                artifacts[item_id] = old
                completed.append({"item_id": item_id, "status": "REUSED",
                                  "result_sha256": old["result_sha256"]})
                continue

        if upstream and not _supports_upstream(function):
            raise TypeError(
                f"{item_id}: объявлены зависимости {sorted(upstream)}, "
                "но алгоритм не принимает upstream=; зависимость нельзя считать исполненной"
            )
        raw_result = function(inputs[item_id], upstream=upstream) if upstream else function(inputs[item_id])
        result = _jsonable(raw_result)
        result_hash = sha256_bytes(canonical_bytes(result))
        artifact = {
            "schema_version": SCHEMA_VERSION,
            "execution_status": "EXECUTED_NOT_ACCEPTED",
            "source_item_id": item_id,
            "source_title": titles[item_id],
            "algorithm_item_id": getattr(module, "ITEM_ID"),
            "algorithm_version": algorithm_version,
            **fingerprint_payload,
            "fingerprint": fingerprint,
            "result_sha256": result_hash,
            "result": result,
        }
        atomic_json(artifact_path, artifact)
        artifacts[item_id] = artifact
        completed.append({"item_id": item_id, "status": "EXECUTED_NOT_ACCEPTED",
                          "result_sha256": result_hash})

    report = {
        "schema_version": SCHEMA_VERSION,
        "stage_id": 1,
        "stage_title": "Формирование проекта и производственной стратегии",
        "source_sha256": source_hash,
        "selected_ids": selected,
        "execution_order": order,
        "completed": completed,
        "accepted_count": 0,
        "note": "EXECUTED_NOT_ACCEPTED is not ACCEPTED; item-level QA and authorized approvals remain mandatory.",
    }
    atomic_json(output_dir / "stage-01-execution-report.json", report)
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("build/stage-01"))
    parser.add_argument("--items-dir", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--ids", default="1-30")
    args = parser.parse_args(argv)
    try:
        if "-" in args.ids:
            first, last = (int(x) for x in args.ids.split("-", 1))
            ids = list(range(first, last + 1))
        else:
            ids = [int(x) for x in args.ids.split(",") if x.strip()]
        report = execute_stage(args.source, args.inputs, args.output, args.items_dir, ids)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, TypeError, ImportError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
