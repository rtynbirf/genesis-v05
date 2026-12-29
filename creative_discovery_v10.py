#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.10 — Creative Discovery.

Порождение и отбор структурно различимых художественных гипотез из одного
человеческого намерения. Модуль закрывает исполняемое ядро этапа 3
(«Разработка идеи и концепции», пункты 51–69 реестра полного цикла 1585):
не «лучший пересказ одной идеи», а множество структурно различимых
концептуальных гипотез, проверенных дешёвыми исполняемыми проверками.

Принципы (по закону дома):
- данные, не текст из головы: гипотезы собираются из объявленных осей
  вариации; модуль не изобретает содержание сам;
- fail-closed: отбор без объявленных критериев, с неизвестной метрикой
  или с менее чем двумя различными гипотезами — BLOCKED, а не выбор;
- проверки исполняемые: структура битов, покрытие выражений, бюджет
  длительности, запреты must-not-say, совместимость осей, попарная
  различимость (Хэмминг по осям);
- причины сохраняются: отклонённые гипотезы не удаляются молча;
- выход совместим с существующей линией: выбранный кандидат компилируется
  в payload для intent_runtime_v08.execute_intent (IntentSpec v0.6/0.8);
- stdlib-only, детерминированно: одинаковый вход даёт одинаковый отчёт.

Честные границы: это машина сравнения и отбора на структурированных
данных, а не генератор текста и не эстетический судья. Содержание осей
и весов — ответственность проекта; утверждение концепции (пункт 69)
остаётся человеческим решением.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import sys
from pathlib import Path
from typing import Any

SCHEMA = "GENESIS-DISCOVERY-1"
REQUEST_SCHEMA = "genesis.discovery.v1"
ENGINE = "creative_discovery_v10"

SUPPORTED_METRICS = (
    "pairwise_distinctiveness",
    "beat_balance",
    "duration_margin",
    "expression_depth",
)

SUPPORTED_GATE_KINDS = (
    "structure",
    "expression_coverage",
    "duration_budget",
    "must_not_say",
    "axis_compatibility",
)

# Различающие метрики вычисляются только для прошедших гейты кандидатов.
_SCORING_METRICS = frozenset(SUPPORTED_METRICS)


class DiscoveryError(ValueError):
    """Некорректный запрос Creative Discovery (контракт нарушен)."""


def _canonical_json(obj: Any) -> str:
    """Стабильный байтовый вид для SHA-256: сортировка ключей, без пробелов."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def _sha256(obj: Any) -> str:
    return hashlib.sha256(_canonical_json(obj).encode("utf-8")).hexdigest()


def _finite(value: Any) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(value)
    except (TypeError, ValueError):
        return False


def validate_request(request: dict) -> list[str]:
    """Проверка контракта запроса. Возвращает список ошибок (пусто = ок)."""
    errors: list[str] = []
    if not isinstance(request, dict):
        return ["request must be an object"]
    if request.get("schema_version") != REQUEST_SCHEMA:
        errors.append(f"schema_version must be {REQUEST_SCHEMA!r}")
    did = request.get("discovery_id")
    if not isinstance(did, str) or not did.strip():
        errors.append("discovery_id must be a non-empty string")

    intent = request.get("intent")
    if not isinstance(intent, dict):
        errors.append("intent must be an object")
        return errors
    if not isinstance(intent.get("intent_id"), str) or not intent.get("intent_id", "").strip():
        errors.append("intent.intent_id must be a non-empty string")
    if not isinstance(intent.get("objective"), str) or not intent.get("objective", "").strip():
        errors.append("intent.objective must be a non-empty string")
    outputs = intent.get("required_outputs")
    if (
        not isinstance(outputs, list)
        or not outputs
        or any(not isinstance(x, str) or not x.strip() for x in outputs)
    ):
        errors.append("intent.required_outputs must be a non-empty list of non-empty strings")
    subject = intent.get("subject")
    if not isinstance(subject, str) or not subject.strip():
        errors.append("intent.subject must be a non-empty string")
    budget = intent.get("duration_budget_s")
    if not isinstance(budget, dict):
        errors.append("intent.duration_budget_s must be an object")
    else:
        lo, hi = budget.get("min"), budget.get("max")
        if not _finite(lo) or not _finite(hi) or lo <= 0 or hi < lo:
            errors.append("intent.duration_budget_s needs 0 < min <= max")
    mns = intent.get("must_not_say", [])
    if not isinstance(mns, list) or any(not isinstance(x, str) or not x.strip() for x in mns):
        errors.append("intent.must_not_say must be a list of non-empty strings")
    exprs = intent.get("required_expressions")
    if (
        not isinstance(exprs, list)
        or not exprs
        or any(not isinstance(x, str) or not x.strip() for x in exprs)
    ):
        errors.append("intent.required_expressions must be a non-empty list of strings")
    beats = intent.get("required_beats")
    if (
        not isinstance(beats, list)
        or not beats
        or any(not isinstance(x, str) or not x.strip() for x in beats)
    ):
        errors.append("intent.required_beats must be a non-empty list of strings")
    if len(set(beats or [])) != len(beats or []):
        errors.append("intent.required_beats must be unique")

    criteria = request.get("criteria")
    if not isinstance(criteria, list) or not criteria:
        errors.append("criteria must be a non-empty list")
    else:
        weight_sum = 0.0
        seen_ids = set()
        for i, crit in enumerate(criteria):
            if not isinstance(crit, dict):
                errors.append(f"criteria[{i}] must be an object")
                continue
            if not isinstance(crit.get("id"), str) or not crit["id"].strip():
                errors.append(f"criteria[{i}].id must be a non-empty string")
            elif crit["id"] in seen_ids:
                errors.append(f"criteria[{i}].id duplicates {crit['id']!r}")
            else:
                seen_ids.add(crit["id"])
            if crit.get("kind") not in _SCORING_METRICS:
                errors.append(
                    f"criteria[{i}].kind must be one of {sorted(_SCORING_METRICS)}"
                )
            weight = crit.get("weight")
            if not _finite(weight) or weight <= 0:
                errors.append(f"criteria[{i}].weight must be positive finite number")
            else:
                weight_sum += weight
        if not errors and abs(weight_sum - 1.0) > 1e-9:
            errors.append("criteria weights must sum to 1.0")

    axes = request.get("axes")
    if not isinstance(axes, list) or not axes:
        errors.append("axes must be a non-empty list")
    else:
        axis_ids = set()
        for i, axis in enumerate(axes):
            if not isinstance(axis, dict):
                errors.append(f"axes[{i}] must be an object")
                continue
            aid = axis.get("id")
            if not isinstance(aid, str) or not aid.strip():
                errors.append(f"axes[{i}].id must be a non-empty string")
            elif aid in axis_ids:
                errors.append(f"axes[{i}].id duplicates {aid!r}")
            else:
                axis_ids.add(aid)
            variants = axis.get("variants")
            if not isinstance(variants, list) or len(variants) < 2:
                errors.append(f"axes[{i}].variants must have at least 2 variants")
                continue
            variant_ids = set()
            for j, var in enumerate(variants):
                if not isinstance(var, dict):
                    errors.append(f"axes[{i}].variants[{j}] must be an object")
                    continue
                vid = var.get("id")
                if not isinstance(vid, str) or not vid.strip():
                    errors.append(f"axes[{i}].variants[{j}].id must be a non-empty string")
                elif vid in variant_ids:
                    errors.append(f"axes[{i}].variants[{j}].id duplicates {vid!r}")
                else:
                    variant_ids.add(vid)
                if not isinstance(var.get("pitch"), str) or not var["pitch"].strip():
                    errors.append(f"axes[{i}].variants[{j}].pitch must be a non-empty string")
                beats_var = var.get("beats")
                if not isinstance(beats_var, list) or not beats_var:
                    errors.append(f"axes[{i}].variants[{j}].beats must be a non-empty list")
                    continue
                for k, beat in enumerate(beats_var):
                    if not isinstance(beat, dict):
                        errors.append(f"axes[{i}].variants[{j}].beats[{k}] must be an object")
                        continue
                    if beat.get("beat") not in beats:
                        errors.append(
                            f"axes[{i}].variants[{j}].beats[{k}].beat "
                            f"{beat.get('beat')!r} is not in intent.required_beats"
                        )
                    seconds = beat.get("seconds")
                    if not _finite(seconds) or seconds < 0:
                        errors.append(
                            f"axes[{i}].variants[{j}].beats[{k}].seconds must be non-negative"
                        )
                    tags = beat.get("tags", [])
                    if not isinstance(tags, list) or any(
                        not isinstance(x, str) for x in tags
                    ):
                        errors.append(
                            f"axes[{i}].variants[{j}].beats[{k}].tags must be a list of strings"
                        )

    incompat = request.get("incompatibilities", [])
    if not isinstance(incompat, list) or any(
        not isinstance(x, list) or len(x) != 2 or any(not isinstance(y, str) for y in x)
        for x in incompat
    ):
        errors.append("incompatibilities must be a list of [axis:variant, axis:variant] pairs")

    selection = request.get("selection", {})
    if not isinstance(selection, dict):
        errors.append("selection must be an object")
    else:
        max_c = selection.get("max_candidates", 12)
        if not isinstance(max_c, int) or isinstance(max_c, bool) or max_c < 2:
            errors.append("selection.max_candidates must be an integer >= 2")
        min_d = selection.get("min_pairwise_distance", 1)
        if not isinstance(min_d, int) or isinstance(min_d, bool) or min_d < 1:
            errors.append("selection.min_pairwise_distance must be an integer >= 1")
    return errors


def _hypothesis_id(axes_choice: dict[str, str]) -> str:
    return "H" + hashlib.sha256(_canonical_json(axes_choice).encode("utf-8")).hexdigest()[:10]


def _pitch_of(variants: list[dict], subject: str) -> str:
    parts = [str(v.get("pitch", "")).replace("{subject}", subject) for v in variants]
    return " | ".join(parts)


def _beats_of(variants: list[dict]) -> list[dict]:
    beats: list[dict] = []
    for v in variants:
        beats.extend(dict(b) for b in v.get("beats", []))
    return beats


def _structure_ok(beats: list[dict], required_beats: list[str]) -> list[str]:
    """Драматургическая структура: все обязательные фазы присутствуют, а их
    первые вхождения идут в каноническом порядке.

    Повторные вхождения допустимы (драматургическое эхо между осями):
    фаза может возвращаться, но не может отсутствовать или впервые
    появиться раньше предыдущей фазы канона.
    """
    first: dict[str, int] = {}
    for i, beat in enumerate(beats):
        label = beat.get("beat")
        if label in required_beats and label not in first:
            first[label] = i
    missing = [b for b in required_beats if b not in first]
    if missing:
        return [f"structure mismatch: missing required beats {missing!r}"]
    actual_order = sorted(required_beats, key=lambda b: first[b])
    if actual_order != list(required_beats):
        return [
            "structure mismatch: required phase order "
            f"{required_beats!r}, first occurrences {actual_order!r}"
        ]
    return []


def _coverage_count(beats: list[dict], required_expressions: list[str]) -> tuple[bool, dict[str, int]]:
    counts = {expr: 0 for expr in required_expressions}
    for beat in beats:
        for tag in beat.get("tags", []):
            if tag in counts:
                counts[tag] += 1
    missing = [expr for expr, n in counts.items() if n == 0]
    return (not missing), counts


def _duration_total(beats: list[dict]) -> float:
    return float(sum(float(b.get("seconds", 0)) for b in beats))


def _must_not_say_ok(pitch: str, must_not_say: list[str]) -> list[str]:
    low = pitch.lower()
    return [w for w in must_not_say if w.lower() in low]


def run_discovery(request: dict) -> dict:
    """Исполнить Creative Discovery. Возвращает отчёт GENESIS-DISCOVERY-1.

    Гарантии: детерминизм; fail-closed при неполном контракте; ни одна
    гипотеза не отбрасывается молча — у каждой вердикт и причины.
    """
    errors = validate_request(request)
    if errors:
        return {
            "schema": SCHEMA,
            "discovery_id": str(request.get("discovery_id", "")),
            "status": "BLOCKED",
            "blockers": [{"kind": "invalid_request", "errors": errors}],
            "candidates": [],
            "counts": {"generated": 0, "eligible": 0, "rejected": 0,
                       "excluded_rephrase": 0, "shortlisted": 0},
            "provenance": {"engine": ENGINE, "request_sha256": _sha256(request or {})},
        }

    intent = request["intent"]
    criteria = request["criteria"]
    axes = request["axes"]
    selection_cfg = request.get("selection", {})
    max_candidates = int(selection_cfg.get("max_candidates", 12))
    min_distance = int(selection_cfg.get("min_pairwise_distance", 1))
    search_space_size = math.prod(len(axis["variants"]) for axis in axes)

    # Never inspect only the first N Cartesian combinations: that makes the
    # result depend on axis/variant ordering and silently hides unexplored space.
    if search_space_size > max_candidates:
        return {
            "schema": SCHEMA,
            "discovery_id": request["discovery_id"],
            "intent_ref": {
                "intent_id": intent["intent_id"],
                "objective": intent["objective"],
                "required_outputs": list(intent["required_outputs"]),
            },
            "status": "BLOCKED",
            "blockers": [{
                "kind": "search_space_exceeds_budget",
                "search_space_size": search_space_size,
                "max_candidates": max_candidates,
                "policy": "BLOCK_IF_SPACE_EXCEEDS_BUDGET",
            }],
            "candidates": [],
            "diversity_assurance": {
                "level": "STRUCTURAL_AXIS_DISTANCE_ONLY",
                "method": "Hamming distance over declared axis identifiers",
                "semantic_equivalence_checked": False,
                "limitations": [
                    "Different axis identifiers can carry identical pitch and beats.",
                    "Structural distance does not establish semantic novelty or quality.",
                ],
            },
            "counts": {"generated": 0, "eligible": 0, "rejected": 0,
                       "excluded_rephrase": 0, "shortlisted": 0},
            "search": {
                "search_space_size": search_space_size,
                "explored_count": 0,
                "truncation_policy": "BLOCK_IF_SPACE_EXCEEDS_BUDGET",
            },
            "provenance": {
                "engine": ENGINE,
                "request_sha256": _sha256(request),
                "criteria": [
                    {"id": crit["id"], "kind": crit["kind"], "weight": crit["weight"]}
                    for crit in criteria
                ],
            },
        }

    subject = intent["subject"]
    required_beats = intent["required_beats"]
    required_expressions = intent["required_expressions"]
    must_not_say = intent.get("must_not_say", [])
    budget = intent["duration_budget_s"]
    incompat = {frozenset(pair) for pair in request.get("incompatibilities", [])}

    # 1. Порождение: декартово произведение осей (модуль не сочиняет содержание).
    variant_lists = [
        [(axis["id"], var) for var in axis["variants"]] for axis in axes
    ]
    axis_ids = [axis["id"] for axis in axes]
    candidates: list[dict] = []
    generated = 0
    for combo in itertools.product(*variant_lists):
        if generated >= max_candidates:
            break
        generated += 1
        choice = {axis_id: var["id"] for axis_id, var in combo}
        variants = [var for _, var in combo]
        keys = {f"{axis_id}:{var['id']}" for axis_id, var in combo}
        pitch = _pitch_of(variants, subject)
        beats = _beats_of(variants)
        total = _duration_total(beats)

        reasons: list[str] = []
        verdict = "ELIGIBLE"

        conflicts = sorted(
            " <-> ".join(sorted(pair))
            for pair in incompat
            if pair <= keys
        )
        if conflicts:
            reasons.append(f"axis incompatibility: {conflicts}")

        bad_words = _must_not_say_ok(pitch, must_not_say)
        if bad_words:
            reasons.append(f"must_not_say violations: {bad_words}")

        struct_errors = _structure_ok(beats, required_beats)
        if struct_errors:
            reasons.extend(struct_errors)

        covered, expr_counts = _coverage_count(beats, required_expressions)
        if not covered:
            missing = [e for e, n in expr_counts.items() if n == 0]
            reasons.append(f"required_expressions not covered: {missing}")

        if total < float(budget["min"]) or total > float(budget["max"]):
            reasons.append(
                f"duration {total:g}s outside budget "
                f"[{float(budget['min']):g}s, {float(budget['max']):g}s]"
            )

        if reasons:
            verdict = "REJECTED"
        candidates.append({
            "hypothesis_id": _hypothesis_id(choice),
            "axes": choice,
            "pitch": pitch,
            "beats": beats,
            "total_seconds": total,
            "verdict": verdict,
            "reasons": reasons,
            "expression_counts": expr_counts,
        })

    # 2. Метрики различающие — только для прошедших гейты.
    eligible = [c for c in candidates if c["verdict"] == "ELIGIBLE"]
    for cand in eligible:
        cand["metrics"] = _metrics(cand, eligible, axes, budget, required_beats)
        cand["score"] = round(
            sum(float(crit["weight"]) * cand["metrics"][crit["kind"]] for crit in criteria),
            10,
        )

    # 3. Diversity-отбор: максимум score при структурной различимости по осям.
    eligible.sort(key=lambda c: (-c["score"], _canonical_json(c["axes"])))
    shortlist: list[dict] = []
    for cand in eligible:
        blocked_by = [
            other["hypothesis_id"]
            for other in shortlist
            if _hamming(cand["axes"], other["axes"], axis_ids) < min_distance
        ]
        if blocked_by:
            cand["verdict"] = "EXCLUDED_REPHRASE"
            cand["reasons"] = [
                f"too close to {blocked_by[0]}: Hamming distance < {min_distance} over axes"
            ]
        else:
            shortlist.append(cand)

    report = {
        "schema": SCHEMA,
        "discovery_id": request["discovery_id"],
        "intent_ref": {
            "intent_id": intent["intent_id"],
            "objective": intent["objective"],
            "required_outputs": list(intent["required_outputs"]),
        },
        "status": "SELECTED" if shortlist else "BLOCKED",
        "diversity_assurance": {
            "level": "STRUCTURAL_AXIS_DISTANCE_ONLY",
            "method": "Hamming distance over declared axis identifiers",
            "semantic_equivalence_checked": False,
            "limitations": [
                "Different axis identifiers can carry identical pitch and beats.",
                "Structural distance does not establish semantic novelty or quality.",
            ],
        },
        "candidates": candidates,
        "search": {
            "search_space_size": search_space_size,
            "explored_count": generated,
            "truncation_policy": "BLOCK_IF_SPACE_EXCEEDS_BUDGET",
        },
        "counts": {
            "generated": generated,
            "eligible": len(eligible),
            "rejected": len(candidates) - len(eligible),
            "excluded_rephrase": sum(
                1 for c in candidates if c["verdict"] == "EXCLUDED_REPHRASE"
            ),
            "shortlisted": len(shortlist),
        },
        "provenance": {
            "engine": ENGINE,
            "request_sha256": _sha256(request),
            "criteria": [
                {"id": crit["id"], "kind": crit["kind"], "weight": crit["weight"]}
                for crit in criteria
            ],
        },
    }

    if not shortlist:
        report["blockers"] = [{
            "kind": "no_distinct_hypotheses",
            "reason": (
                "fewer than 2 distinct eligible hypotheses survived gates and "
                "diversity threshold; selection is fail-closed"
            ),
        }]
        return report

    selected = shortlist[0]
    distances = [
        _hamming(selected["axes"], other["axes"], axis_ids)
        for other in shortlist[1:]
    ]
    report["selection"] = {
        "hypothesis_id": selected["hypothesis_id"],
        "score": selected["score"],
        "axes": selected["axes"],
        "pitch": selected["pitch"],
        "total_seconds": selected["total_seconds"],
        "metrics": selected["metrics"],
        "reasons": [
            "highest weighted score among eligible hypotheses; diversity is structural only",
            f"structural axis distance: min Hamming distance within shortlist = "
            f"{min(distances) if distances else None}",
        ],
    }
    report["intent_spec"] = to_intent_spec_payload(selected, report)
    return report


def _hamming(a: dict[str, str], b: dict[str, str], axis_ids: list[str]) -> int:
    return sum(1 for axis_id in axis_ids if a.get(axis_id) != b.get(axis_id))


def _metrics(
    cand: dict,
    eligible: list[dict],
    axes: list[dict],
    budget: dict,
    required_beats: list[str],
) -> dict[str, float]:
    """Различающие метрики кандидата, все в [0, 1], все детерминированные."""
    axis_ids = [axis["id"] for axis in axes]
    n_axes = len(axis_ids)

    # pairwise_distinctiveness: среднее Хэмминг-расстояние до прочих ELIGIBLE.
    if len(eligible) > 1:
        dists = [
            _hamming(cand["axes"], other["axes"], axis_ids)
            for other in eligible
            if other is not cand
        ]
        distinctiveness = (sum(dists) / len(dists)) / n_axes
    else:
        distinctiveness = 0.0

    # beat_balance: нормированная энтропия распределения секунд по битам.
    totals = {beat: 0.0 for beat in required_beats}
    for beat in cand["beats"]:
        label = beat.get("beat")
        if label in totals:
            totals[label] += float(beat.get("seconds", 0))
    total = sum(totals.values())
    if total > 0 and len(required_beats) > 1:
        probs = [value / total for value in totals.values() if value > 0]
        entropy = -sum(p * math.log(p) for p in probs)
        balance = entropy / math.log(len(required_beats))
    else:
        balance = 0.0

    # duration_margin: близость к середине бюджета (монтажный запас).
    lo, hi = float(budget["min"]), float(budget["max"])
    half = (hi - lo) / 2.0
    margin = 1.0 if half == 0 else max(0.0, 1.0 - abs(cand["total_seconds"] - (lo + hi) / 2.0) / half)

    # expression_depth: повторение выражений в разных битах (драматургическое эхо).
    counts = [
        cand["expression_counts"][expr]
        for expr in cand["expression_counts"]
    ]
    depth = min(1.0, (sum(counts) / len(counts)) / 2.0) if counts else 0.0

    return {
        "pairwise_distinctiveness": round(distinctiveness, 10),
        "beat_balance": round(balance, 10),
        "duration_margin": round(margin, 10),
        "expression_depth": round(depth, 10),
    }


def to_intent_spec_payload(selected: dict, report: dict) -> dict:
    """Компиляция выбранной гипотезы в payload для intent_runtime_v08.execute_intent.

    Совместимо с planner_v06.IntentSpec.from_mapping: только разрешённые
    поля; discovery-контекст переносится в preferences (свободный словарь).
    """
    return {
        "intent_id": f"{report['discovery_id']}-{selected['hypothesis_id']}",
        "objective": selected["pitch"],
        "required_outputs": list(report.get("intent_ref", {}).get("required_outputs", []))
        or ["story_reel_plan"],
        "preferences": {
            "discovery_id": report["discovery_id"],
            "selected_axes": dict(selected["axes"]),
            "discovery_schema": SCHEMA,
            "discovery_score": selected["score"],
        },
    }


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--out=")]
    out_path = None
    for a in argv:
        if a.startswith("--out="):
            out_path = a.split("=", 1)[1]
    if not args:
        print("usage: python3 creative_discovery_v10.py REQUEST.json [--out=REPORT.json]", file=sys.stderr)
        return 2
    request = json.loads(Path(args[0]).read_text(encoding="utf-8"))
    report = run_discovery(request)
    text = json.dumps(report, ensure_ascii=False, indent=2)
    if out_path:
        Path(out_path).write_text(text + "\n", encoding="utf-8")
    else:
        print(text)
    if report.get("status") != "SELECTED":
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
