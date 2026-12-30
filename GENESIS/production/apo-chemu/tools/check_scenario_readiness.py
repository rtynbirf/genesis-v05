#!/usr/bin/env python3
"""Чекер готовности сценария эпизода по ТЗ — машина вердикта для условия 2
статьи 3 ЗАКОНА КРИТЕРИЯ (2026-12-31): «сценарий EP001/EP002 соответствует
критериям готовности по ТЗ (полнота, структура, проверяемость)».

Проверяет ровно три семейства критериев, машинно проверяемых без семантики:

  ПОЛНОТА
    metadata            — шапка носителя: Episode ID, Версия, Дата,
                          Целевая длительность, Аудитория, Формат, Статус,
                          Связанные документы.
    editorial_lock      — 4 обязательных поля замка смысла: Один вопрос,
                          Одно открытие, Не преувеличивать, Отдельная аналогия.
    scenes_count        — ядро >= 6 сцен (стандарт серии: 8).
    scene_structure     — в каждой сцене: Тайминг, Драматургическая функция,
                          **Кадр:** и >= 1 реплика персонажа.

  СТРУКТУРА (педагогический контракт ТЗ §6)
    arc_phenomenon      — сцена 1: хук (наблюдаемое явление, действие до логотипа).
    arc_hypothesis      — ложная гипотеза ребёнка заводит интригу и НЕ высмеивается.
    arc_safe_check      — безопасная проверка/опыт/наблюдение; в кадре взрослый.
    arc_explanation     — объяснение-модель + границы применимости
                          (замок «Не преувеличивать»).
    arc_transfer        — перенос в жизнь / хвост-хук на следующую серию
                          (функция одной из двух последних сцен).

  ПРОВЕРЯЕМОСТЬ
    timing              — интервалы парсятся, начинаются с 0:00, непрерывны
                          (без разрывов и наложений), ядро заканчивается
                          в 180–300 с.
    pipeline_g2_linkage — PRODUCTION_PIPELINE.json: продукт эпизода существует,
                          ворота G2 = PASS и файл сценария числится в evidence.

Семантика (юмор, возрастная точность, качество диалогов) остаётся за
человеческим/агентным ревью и этим чекером НЕ подменяется.

Выход: JSON-отчёт в stdout; коды: 0 — PASS, 1 — FAIL, 3 — ошибка аргументов.
Python stdlib only. Воспроизводим любым исполнителем на том же SHA.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

CHECKER_VERSION = "check_scenario_readiness v1.0 (criterion-law art.3 cond.2)"

META_FIELDS = ("Episode ID", "Версия", "Дата", "Целевая длительность",
               "Аудитория", "Формат", "Статус", "Связанные документы")
LOCK_FIELDS = ("Один вопрос", "Одно открытие", "Не преувеличивать", "Отдельная аналогия")
LABELS_NOT_SPEAKERS = {"Кадр", "SFX", "Режиссёр"}
SCENE_RE = re.compile(r"^### Сцена (\d+) —", re.M)
TIMING_RE = re.compile(r"Тайминг\s+(\d{1,2}):(\d{2})\s*[–—-]\s*(\d{1,2}):(\d{2})")
FUNC_RE = re.compile(r"Драматургическая функция:\s*([^\n]+)")
SPEAKER_RE = re.compile(r"\*\*([А-ЯЁA-Z][А-ЯЁA-Z\- ]+(?:\s*\([^)]*\))?):\*\*")
EPISODE_ID_RE = re.compile(r"Episode ID:\s*([A-Za-z0-9\-]+)")


def _to_sec(m: int, s: int) -> int:
    return m * 60 + s


def parse_scenes(text: str) -> list[dict]:
    """Сцены: номер, тайминг (сек), функция, спикеры, есть ли Кадр."""
    blocks = re.split(r"(?=^### Сцена \d+ )", text, flags=re.M)
    scenes = []
    for block in blocks:
        head = re.match(r"### Сцена (\d+) —", block)
        if not head:
            continue
        timing = TIMING_RE.search(block)
        func = FUNC_RE.search(block)
        speakers = sorted({s.strip() for s in SPEAKER_RE.findall(block)}
                          - LABELS_NOT_SPEAKERS)
        scenes.append({
            "num": int(head.group(1)),
            "timing": (_to_sec(int(timing.group(1)), int(timing.group(2))),
                       _to_sec(int(timing.group(3)), int(timing.group(4))))
            if timing else None,
            "func": func.group(1).strip() if func else None,
            "speakers": speakers,
            "has_frame": "**Кадр:**" in block,
        })
    return scenes


def check_screenplay(text: str, pipeline: dict, filename: str) -> dict:
    checks: list[dict] = []

    def add(name: str, ok: bool, detail: str) -> None:
        checks.append({"name": name, "pass": bool(ok), "detail": detail})

    low = text.lower()

    # --- ПОЛНОТА ---
    missing_meta = [f for f in META_FIELDS if f not in text]
    add("metadata", not missing_meta,
        "все поля шапки на месте" if not missing_meta else "нет полей: " + ", ".join(missing_meta))

    missing_lock = [f for f in LOCK_FIELDS if f not in text]
    add("editorial_lock", not missing_lock,
        "замок смысла полон" if not missing_lock else "нет полей: " + ", ".join(missing_lock))

    scenes = parse_scenes(text)
    add("scenes_count", len(scenes) >= 6,
        "ядровых сцен: %d (минимум 6)" % len(scenes))

    bad = []
    for s in scenes:
        why = []
        if s["timing"] is None:
            why.append("нет тайминга")
        if not s["func"]:
            why.append("нет функции")
        if not s["has_frame"]:
            why.append("нет Кадра")
        if not s["speakers"]:
            why.append("нет реплик")
        if why:
            bad.append("сцена %d: %s" % (s["num"], "; ".join(why)))
    add("scene_structure", not bad,
        "все сцены полны" if not bad else " | ".join(bad[:4]))

    # --- ПРОВЕРЯЕМОСТЬ: тайминг ---
    if scenes and all(s["timing"] for s in scenes):
        errs = []
        if scenes[0]["timing"][0] != 0:
            errs.append("не с 0:00")
        for prev, cur in zip(scenes, scenes[1:]):
            if cur["timing"][0] != prev["timing"][1]:
                errs.append("разрыв %d→%d" % (prev["num"], cur["num"]))
        end = scenes[-1]["timing"][1]
        if not (180 <= end <= 300):
            errs.append("ядро заканчивается на %d с (норма 180–300)" % end)
        add("timing", not errs,
            "ядро 0:00–%d с, непрерывно" % end if not errs else "; ".join(errs[:4]))
    else:
        add("timing", False, "тайминги не парсятся")

    # --- СТРУКТУРА (ТЗ §6) ---
    funcs = [s["func"] or "" for s in scenes]
    add("arc_phenomenon", bool(funcs) and "хук" in funcs[0].lower(),
        "сцена 1 — хук/явление" if funcs and "хук" in funcs[0].lower() else "сцена 1 без хука")

    hyp = any(("гипотеза" in f.lower()) or ("догадка" in f.lower()) for f in funcs)
    no_mock = re.search(r"не\s+высмеива", text) is not None
    add("arc_hypothesis", hyp and no_mock,
        "гипотеза ребёнка заводит интригу и не высмеивается" if hyp and no_mock
        else "гипотеза: %s; запрет высмеивания: %s" % (hyp, no_mock))

    # основы слов: понятие ТЗ «безопасная проверка/наблюдение» во всех формах
    check = any(w in f.lower() for f in funcs
                for w in ("опыт", "проверк", "наблюд", "сканир", "демонстрац"))
    adult = "взросл" in low  # основа: взрослый/взрослым/взрослого/…
    add("arc_safe_check", check and adult,
        "безопасная проверка в драме, взрослый в кадре" if check and adult
        else "проверка: %s; взрослый: %s" % (check, adult))

    expl = any(w in f.lower() for f in funcs for w in ("объяснение", "открытие"))
    bounds = "Не преувеличивать" in text
    add("arc_explanation", expl and bounds,
        "объяснение-модель с границами применимости" if expl and bounds
        else "объяснение: %s; границы: %s" % (expl, bounds))

    tail = " | ".join(funcs[-2:]).lower() if len(funcs) >= 2 else ""
    transfer = any(w in tail for w in ("хук", "вопрос", "миссия", "следующ", "перенос"))
    add("arc_transfer", transfer,
        "перенос/хвост-хук в финальных сценах" if transfer else "финал без переноса/хука")

    # --- ПРОВЕРЯЕМОСТЬ: связь с конвейером ---
    m = EPISODE_ID_RE.search(text)
    episode_id = m.group(1) if m else None
    if not episode_id:
        add("pipeline_g2_linkage", False, "Episode ID не найден в шапке")
    else:
        product = (pipeline.get("products") or {}).get(episode_id)
        if not product:
            add("pipeline_g2_linkage", False, "продукт %s отсутствует в pipeline" % episode_id)
        else:
            g2 = (product.get("gates") or {}).get("G2") or {}
            linked = g2.get("status") == "PASS" and filename in (g2.get("evidence") or [])
            add("pipeline_g2_linkage", linked,
                "%s G2=%s, файл в evidence" % (episode_id, g2.get("status")) if linked
                else "%s G2=%s, файл в evidence: %s" % (episode_id, g2.get("status"), filename in (g2.get("evidence") or [])))

    verdict = "PASS" if all(c["pass"] for c in checks) else "FAIL"
    return {"checker": CHECKER_VERSION, "file": filename, "episode_id": episode_id,
            "verdict": verdict, "checks": checks}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Готовность сценария по ТЗ (закон критерия, ст.3 усл.2)")
    ap.add_argument("--screenplay", action="append", required=True, help="путь к .md сценарию (можно повторять)")
    ap.add_argument("--pipeline", required=True, help="путь к PRODUCTION_PIPELINE.json")
    args = ap.parse_args(argv)

    try:
        pipeline = json.loads(Path(args.pipeline).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        print(json.dumps({"verdict": "FAIL", "error": "pipeline не читается: %s" % e}, ensure_ascii=False))
        return 3

    reports = []
    for path in args.screenplay:
        p = Path(path)
        try:
            text = p.read_text(encoding="utf-8")
        except OSError as e:
            reports.append({"file": path, "verdict": "FAIL", "error": str(e)})
            continue
        reports.append(check_screenplay(text, pipeline, p.name))

    overall = "PASS" if all(r["verdict"] == "PASS" for r in reports) else "FAIL"
    print(json.dumps({"verdict": overall, "reports": reports}, ensure_ascii=False, indent=1))
    return 0 if overall == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
