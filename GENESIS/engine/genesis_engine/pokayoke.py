# -*- coding: utf-8 -*-
"""GENESIS ENGINE v2 — пока-ёкэ (poka-yoke) и происхождение (lineage).

Пока-ёкэ (TPS, защита от ошибок): артефакт не допускается до проверки ворот,
пока обязательные маркеры не предъявлены — дефект ловится У ИСТОЧНИКА, а не
на воротах. Валидаторы — по типам документов конвейера (наследие валидатора
«А ПОЧЕМУ?», усилено контентными маркерами, не только существованием файла).

Lineage (OpenLineage/Dagster): операции — job'ы с inputs/outputs; граф
происхождения отвечает «что питает этот артефакт» и «что сломается при
отказе этого входа». Свежесть артефакта — материализация по факту файла.
"""
from __future__ import annotations

import hashlib
import pathlib
import time

from .core import Registry, DependencyEngine, REPO_ROOT

PIPE_ROOT = REPO_ROOT / "GENESIS" / "production" / "apo-chemu"

# обязательные маркеры по типам документов (пока-ёкэ до подачи на ворота)
# маркеры согласованы с реальными разделами карточек конвейера
# (.validate_pipeline.py MARKERS — практика дома; пока-ёкэ усиливает их контентно)
ARTIFACT_VALIDATORS = {
    "science_card": {
        "match": ("SCIENCE", "НАУЧН"),
        "markers": ["Утверждения", "не говорим", "Источники"],
        "hint": "карточка науки: разделы утверждений, запретов и источников обязательны",
    },
    "safety_card": {
        "match": ("SAFETY", "БЕЗОПАС"),
        "markers": ["Риски", "Меры", "Рекомендации зрителям"],
        "hint": "карточка безопасности: риски, меры и рекомендации зрителям обязательны",
    },
    "screenplay": {
        "match": ("SCREENPLAY", "СЦЕНАРИЙ"),
        "markers": ["Драматургическая функция", "Тайминг"],
        "hint": "сценарий: драматургические функции и тайминг сцен обязательны",
    },
    "storyboard": {
        "match": ("STORYBOARD", "РАСКАДРОВК"),
        "markers": ["|", "сцена"],
        "hint": "раскадровка: план-таблицы по сценам обязательны",
    },
    "wardrobe": {
        "match": ("WARDROBE", "ГАРДЕРОБ"),
        "markers": ["|"],
        "hint": "гардеробная разбивка: таблица по персонажам обязательна",
    },
    "episode_json": {
        "match": ("episodes/", ".json"),
        "markers": [],
        "json_required": True,
        "hint": "JSON изделия должен разбираться без ошибок",
    },
}


def classify(rel_path: str) -> str | None:
    name = rel_path.upper()
    if "episodes/" in rel_path and rel_path.endswith(".json"):
        return "episode_json"
    for kind, spec in ARTIFACT_VALIDATORS.items():
        if kind == "episode_json":
            continue
        if any(m.upper() in name for m in spec["match"]):
            return kind
    return None


class PokaYoke:
    """Дефекты ловятся до ворот: контентные проверки артефактов."""

    def __init__(self, pipe_root: pathlib.Path = PIPE_ROOT):
        self.root = pathlib.Path(pipe_root)

    def check_artifact(self, rel_path: str) -> dict:
        kind = classify(rel_path)
        p = self.root / rel_path
        base = {"artifact": rel_path, "kind": kind, "exists": p.is_file()}
        if not base["exists"]:
            return {**base, "ok": False, "violations": ["файл отсутствует"]}
        text = p.read_text(encoding="utf-8", errors="replace")
        if kind == "episode_json":
            import json as _json
            try:
                _json.loads(text)
                return {**base, "ok": True, "violations": []}
            except _json.JSONDecodeError as e:
                return {**base, "ok": False, "violations": [f"JSON не разбирается: {e}"]}
        spec = ARTIFACT_VALIDATORS.get(kind)
        if not spec:
            return {**base, "ok": True, "violations": ["валидатор не задан — пропуск"]}
        up = text.upper()
        violations = [m for m in spec["markers"] if m.upper() not in up]
        return {**base, "ok": not violations, "violations": violations,
                "hint": spec["hint"]}

    def check_product(self, product: dict) -> dict:
        """Пока-ёкэ изделия: все доказательства всех PASS-ворот — контентно."""
        results, rejected = [], []
        for gid, g in sorted(product.get("gates", {}).items()):
            if g.get("status") != "PASS":
                continue
            for ev in g.get("evidence", []):
                r = self.check_artifact(ev)
                r["gate"] = gid
                results.append(r)
                if not r["ok"]:
                    rejected.append(r)
        return {
            "product": product.get("product", product.get("title", "?")),
            "checks": results,
            "rejected": rejected,
            "ok": not rejected,
        }


class Lineage:
    """Граф происхождения: операция = job; входы = зависимости; выходы = outputs."""

    def __init__(self, reg: Registry, deps: DependencyEngine):
        self.reg = reg
        self.deps = deps

    def upstream(self, op_id: str) -> list[str]:
        return self.deps.deps_of(op_id)

    def downstream(self, op_id: str) -> list[str]:
        return self.deps.descendants_of(op_id)

    def producers_of(self, artifact_hint: str) -> list[str]:
        """Кто производит артефакт с таким подсказкой-именем (по outputs)."""
        hint = artifact_hint.lower()
        return sorted(
            o.id for o in self.reg.ops.values()
            if any(hint in out.lower() for out in o.outputs)
        )

    def consumers_of(self, op_id: str) -> list[str]:
        """Операции, чьи выходы упомянуты как зависимость контекста (Э-ссылки)."""
        op = self.reg.get(op_id)
        return [o.id for o in self.reg.ops.values() if op_id in self.deps.deps_of(o.id)]

    def blast_radius(self, op_id: str) -> dict:
        """Радиус поражения при отказе: прямые потребители + весь каскад."""
        direct = self.downstream(op_id)
        return {"op": op_id, "direct_consumers": len(direct),
                "total_descendants": len(direct)}


def artifact_fingerprint(path: pathlib.Path) -> dict | None:
    """Материализация артефакта (Dagster-практика): факт, хэш, свежесть."""
    p = pathlib.Path(path)
    if not p.is_file():
        return None
    return {
        "path": str(p),
        "bytes": p.stat().st_size,
        "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
        "mtime": int(p.stat().st_mtime),
        "age_s": int(time.time() - p.stat().st_mtime),
    }
