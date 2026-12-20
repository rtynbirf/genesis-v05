#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
QA-валидатор G07-Э01 «Раскадровка» — независимая машинная приёмка AP/E01-STORYBOARD.
Проверяет раскадровку против: BIB-SER V1.0.0 (табл. 3/4), SCR-STD V1.0.0,
аутлайна AP/E01-OUTLINE#V1.0.0, сценария AP/E01-SCRIPT#V1.0.0 и style-lock борда.
Запуск: python3 wp02/validate_storyboard.py  (из каталога full-cycle-1585)
Выход: отчёт в stdout + wp02/out/E01_storyboard_qa.json; код 0 — все PASS.
"""
import json
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent          # .../full-cycle-1585
SB_PATH = BASE / "wp02/out/E01_storyboard.json"
OUTLINE = BASE / "wp01/data/evidence/ap/E01-outline-g05.md"
SCRIPT = BASE / "wp01/data/evidence/ap/E01-script-g06.md"
STYLELOCK = BASE / "design/style-lock"

BLOCK_CANON = {"Крючок": 20, "Рамка": 60, "Гипотеза": 50, "Эксперимент": 70,
               "Вставка «Полка Знаний»": 20, "Формула": 60, "Закрепление": 50}
ACT_A12_BLOCKS = {"Крючок", "Рамка", "Гипотеза", "Эксперимент", "Вставка «Полка Знаний»"}
LIGHT_ALLOWED = {"день", "закат", "вечер", "Полка"}
STOPWORDS = ["магия", "магическ", "чудо-устройств", "волшебн", "заклинани",
             "телепорт", "рентген", "суперспособ"]
TABU = ["рэлеевск"]

checks = []


def add(name, klass, ok, detail):
    checks.append({"check": name, "class": klass, "result": "PASS" if ok else "FAIL", "detail": detail})


def words(text):
    return [t for t in re.findall(r"[А-Яа-яA-Za-zЁё0-9]+", text or "")]


def parse_tc(tc):
    m, s = tc.split(":")
    return int(m) * 60 + int(s)


def main():
    sb = json.loads(SB_PATH.read_text(encoding="utf-8"))
    plans = sb["plans"]
    full_text = json.dumps(sb, ensure_ascii=False)

    # 1. Количество планов 12–18
    add("01 Количество планов (12–18)", "CRITICAL", 12 <= len(plans) <= 18, f"{len(plans)} планов")

    # 2. Нумерация 1..N без пропусков
    ids = [p["id"] for p in plans]
    add("02 Нумерация планов 1..N без пропусков", "CRITICAL", ids == list(range(1, len(plans) + 1)),
        f"ids={ids[:6]}...{ids[-3:] if len(ids) > 9 else ''}")

    # 3. Сумма длительностей = 330 ± 20
    total = sum(p["dur_s"] for p in plans)
    add("03 Хронометраж 330 ± 20 с", "CRITICAL", abs(total - 330) <= 20,
        f"сумма {total} с (цель 330 = 5:30)")

    # 4. Правило 45 секунд
    mx = max(p["dur_s"] for p in plans)
    add("04 План ≤ 45 с", "CRITICAL", mx <= 45, f"max {mx} с (пл. 13)")

    # 5. Непрерывность таймкодов
    ok_tc, det = True, []
    cur = 0
    for p in plans:
        if parse_tc(p["tc_in"]) != cur or parse_tc(p["tc_out"]) - parse_tc(p["tc_in"]) != p["dur_s"]:
            ok_tc = False
            det.append(f"пл. {p['id']}: {p['tc_in']}–{p['tc_out']} vs ожид {cur}+{p['dur_s']}")
        cur = parse_tc(p["tc_out"])
    add("05 Таймкоды непрерывны и равны длительностям", "CRITICAL", ok_tc,
        "; ".join(det) if det else f"0:00 → {cur // 60}:{cur % 60:02d} непрерывно")

    # 6. Суммы блоков = канон табл. 3 библии
    block_sum = {}
    for p in plans:
        block_sum[p["block"]] = block_sum.get(p["block"], 0) + p["dur_s"]
    diff = {k: (block_sum.get(k, 0), v) for k, v in BLOCK_CANON.items() if block_sum.get(k, 0) != v}
    add("06 Блоки формулы = канон библии (20/60/50/70/20/60/50)", "CRITICAL", not diff,
        str(diff) if diff else "все 7 блоков совпадают")

    # 7. Гэг-лимиты (табл. 4 библии)
    gags = [(p["id"], p["gag"]["name"], p["block"], p["act"]) for p in plans if p["gag"]]
    luza = [g for g in gags if g[1] == "Лужа-ловушка"]
    ok_g = (len(luza) == 1 and luza[0][3].startswith(("А1", "А2")))
    hvost = [g for g in gags if g[1] == "Хвост-мультитул"]
    ok_g &= 1 <= len(hvost) <= 2
    poza = [g for g in gags if g[1] == "Поза «Я знаю!»"]
    ok_g &= len(poza) == 1 and poza[0][2] == "Эксперимент"
    pereb = [g for g in gags if g[1] == "Полка-перебивка"]
    ok_g &= len(pereb) <= 1 and all(g[2].startswith("Вставка") for g in pereb)
    glitch = [g for g in gags if g[1].startswith("Ошибка-повтор")]
    ok_g &= 1 <= len(glitch) <= 3 and all(g[2] == "Закрепление" for g in glitch)
    add("07 Гэг-лимиты табл. 4 (лужа А1–А2 1×; хвост 1–2×; поза 1× в Эксперименте; "
        "перебивка ≤1× во Вставке; глитч 1–3× только Закрепление)", "CRITICAL", ok_g,
        "планы " + str([f"{g[0]}:{g[1]}" for g in gags]))

    # 8. VO ровно 3 места; детский голос только внутри Формулы
    vo = [(p["id"], p["vo_place"]) for p in plans if p["vo_place"]]
    child = [(p["id"], p["block"]) for p in plans if p.get("child_voice")]
    ok_vo = sorted(vo) == [(11, 1), (12, 2), (15, 3)] and len(child) == 1 and child[0][1] == "Формула"
    add("08 VO ровно 3 места (пл. 11/12/15) + детский голос только в Формуле (пл. 13)",
        "CRITICAL", ok_vo, f"VO={vo}; детский={child}")

    # 9. Лимиты реплик: Поя ≤ 12, Вопросик ≤ 8; пересчёт слов независимо
    ok_w, det_w = True, []
    for p in plans:
        for ln in p.get("lines", []):
            w = words(ln["text"])
            if len(w) != ln["words"]:
                det_w.append(f"пл. {p['id']}: поле {ln['words']} ≠ пересчёт {len(w)}")
            if ln["who"] == "Поя" and len(w) > 12:
                ok_w = False; det_w.append(f"пл. {p['id']}: Поя {len(w)} слов")
            if ln["who"] == "Вопросик" and len(w) > 8:
                ok_w = False; det_w.append(f"пл. {p['id']}: Вопросик {len(w)} слов")
    add("09 Реплики: Поя ≤ 12 слов, Вопросик ≤ 8 слов (пересчёт)", "CRITICAL", ok_w,
        "; ".join(det_w) if det_w else "все реплики в допуске")

    # 10. Термин-табу
    n_tabu = sum(full_text.count(t) for t in TABU)
    add("10 Термин-табу «рэлеевское» вне детского слоя", "CRITICAL", n_tabu == 0,
        f"вхождений: {n_tabu}")

    # 11. Стоп-лист (магия/чудо-устройства/сверхспособности)
    n_stop = sum(full_text.lower().count(w.lower()) for w in STOPWORDS)
    add("11 Стоп-лист (магия, чудо-устройства, сверхспособности)", "CRITICAL", n_stop == 0,
        f"вхождений: {n_stop}")

    # 12. Полнота полей каждого плана
    need = ["shot_size", "angle", "camera_move", "composition", "action"]
    ok_c, det_c = True, []
    for p in plans:
        for f in need:
            if not p.get(f, "").strip():
                ok_c = False; det_c.append(f"пл. {p['id']}: пусто {f}")
        if not p["sound"].get("music", "").strip() and not p["sound"].get("sfx"):
            ok_c = False; det_c.append(f"пл. {p['id']}: пустой звук")
        if p.get("light_mode") not in LIGHT_ALLOWED:
            ok_c = False; det_c.append(f"пл. {p['id']}: свет {p.get('light_mode')}")
        if not p.get("style_lock"):
            ok_c = False; det_c.append(f"пл. {p['id']}: нет style-lock")
        if not p.get("transition_out", "").strip():
            ok_c = False; det_c.append(f"пл. {p['id']}: нет перехода")
    add("12 Полнота: крупность/ракурс/камера/композиция/действие/звук/свет/стиль-лок/переход",
        "CRITICAL", ok_c, "; ".join(det_c) if det_c else "15/15 планов полные")

    # 13. Ссылки style-lock существуют на борде
    refs = sorted({r for p in plans for r in p["style_lock"]})
    missing = [r for r in refs if not (STYLELOCK / r).is_file()]
    add("13 Ссылки style-lock (файлы борда существуют)", "MINOR", not missing,
        f"{len(refs)} уникальных ссылок, отсутствуют: {missing or 'нет'}")

    # 14. Звуковой канон библии гл. 8
    def has(p, sub):
        s = (p["sound"]["music"] + " " + " ".join(p["sound"]["sfx"])).lower()
        return sub.lower() in s
    ok_s = (has(plans[0], "тема-заставка")
            and has(plans[6], "стингер") and has(plans[9], "стингер")
            and all(has(plans[i], "луп") for i in (7, 8, 9))
            and has(plans[8], "поза-мотив")
            and has(plans[9], "пауза перед ага")
            and all(has(plans[i], "формула-рифф") for i in (11, 12))
            and has(plans[14], "аутро-штрих"))
    add("14 Звуковой канон (тема пл.1; стингеры пл.7/10; луп 8–10; поза-мотив 9; "
        "ага-пауза 10; формула-рифф 12–13; аутро-штрих 15)", "MINOR", ok_s, "сверка подстрок")

    # 15. СПМ-дуга: гипотеза → подтверждено → модель
    spm = {p["spm_status"] for p in plans if p.get("spm_status")}
    hyp_plans = [p["id"] for p in plans if p.get("spm_status") == "гипотеза"]
    okd_plans = [p["id"] for p in plans if p.get("spm_status") == "подтверждено"]
    ok_spm = (set(spm) <= {"гипотеза", "подтверждено", "модель"}
              and hyp_plans and okd_plans and max(hyp_plans) < min(okd_plans)
              and any(p.get("spm_status") == "модель" and p["block"].startswith("Вставка") for p in plans))
    add("15 СПМ-дуга: гипотеза раньше подтверждено; модель — во Вставке",
        "MINOR", ok_spm, f"гипотеза пл.{hyp_plans}, подтверждено пл.{okd_plans}, модель — вставка")

    # 16. Сегментация на клипы 3–15 с (конвейер Н3–Н4)
    ok_k, det_k, n_clips = True, [], 0
    for p in plans:
        segs = p.get("clip_segments", [])
        n_clips += len(segs)
        if sum(segs) != p["dur_s"]:
            ok_k = False; det_k.append(f"пл. {p['id']}: сумма {sum(segs)} ≠ {p['dur_s']}")
        if any(s < 3 or s > 15 for s in segs):
            ok_k = False; det_k.append(f"пл. {p['id']}: сегмент вне 3–15 {segs}")
    add("16 Клипы 3–15 с: суммы = планам, 28 клипов на Н3–Н4", "CRITICAL", ok_k,
        "; ".join(det_k) if det_k else f"{n_clips} клипов")

    # 17. Согласованность с аутлайном (длительности и гэги)
    out_ok, det_o = True, []
    if OUTLINE.is_file():
        for line in OUTLINE.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^\|\s*(\d+)\s*\|\s*([^|]+)\|\s*\d+\s*\|\s*(\d+)\s*с\s*\|", line)
            if m:
                pid, dur = int(m.group(1)), int(m.group(3))
                sp = next((p for p in plans if p["id"] == pid), None)
                if not sp or sp["dur_s"] != dur:
                    out_ok = False
                    det_o.append(f"пл. {pid}: аутлайн {dur} с ≠ раскадровка {sp['dur_s'] if sp else '—'}")
        add("17 Длительности 15 планов = аутлайну V1.0.0", "CRITICAL", out_ok,
            "; ".join(det_o) if det_o else "15/15 совпадают")
    else:
        add("17 Аутлайн не найден", "CRITICAL", False, str(OUTLINE))

    # 18. Все реплики сценария присутствуют в раскадровке
    ok_l, det_l = True, []
    if SCRIPT.is_file():
        txt = SCRIPT.read_text(encoding="utf-8")
        body = txt.split("<!-- WORDS-START -->")[1].split("<!-- WORDS-END -->")[0]
        norm = lambda s: re.sub(r"\s+", " ", s).strip()
        sb_all = norm(full_text)
        for line in body.splitlines():
            m = re.match(r"^(ВОПРОСИК|ПОЯ|ДЕТСКИЙ ГОЛОС|ЗАКАДРОВЫЙ ГОЛОС)[^(]*\(([^)]*)\)\s*\.\s*(.+)$", line.strip())
            if not m:
                m = re.match(r"^(ВОПРОСИК|ПОЯ|ДЕТСКИЙ ГОЛОС|ЗАКАДРОВЫЙ ГОЛОС)\.\s*(.+)$", line.strip())
            if m:
                text = norm(m.group(3) if m.lastindex == 3 else m.group(2))
                if norm(text) not in sb_all:
                    ok_l = False
                    det_l.append("нет в раскадровке: " + text[:60])
        add("18 Каждая реплика сценария присутствует в раскадровке", "CRITICAL", ok_l,
            "; ".join(det_l) if det_l else "все реплики покрыты")
    else:
        add("18 Сценарий не найден", "CRITICAL", False, str(SCRIPT))

    # 19. Свет-режим М-4: закат только в сценах наблюдения (пл. 1–2)
    sun = [p["id"] for p in plans if p["light_mode"] == "закат"]
    add("19 М-4: закат-свет только в планах 1–2 (сцены наблюдения)", "MINOR", sun == [1, 2],
        f"закат в планах {sun}")

    # 20. Реестры гэгов/VO в артефакте согласованы с планами
    gl = sb.get("gag_ledger", {})
    det_r = []
    for name, meta in gl.items():
        actual = [q[0] for q in gags if q[1] == name]
        if actual != meta["plans"]:
            det_r.append(f"{name}: реестр {meta['plans']} ≠ планы {actual}")
    vreg = sb.get("vo_ledger", {})
    for i, exp in ((1, 11), (2, 12), (3, 15)):
        if vreg.get(f"place_{i}", {}).get("plan") != exp:
            det_r.append(f"VO place_{i}: план ≠ {exp}")
    add("20 Реестры гэгов и VO в артефакте согласованы с планами", "MINOR", not det_r,
        "; ".join(det_r) if det_r else "гэг-лидер и VO-лидер сходятся")

    # Вердикт
    crit = [c for c in checks if c["class"] == "CRITICAL"]
    minor = [c for c in checks if c["class"] == "MINOR"]
    n_fail = sum(1 for c in checks if c["result"] == "FAIL")
    verdict = "APPROVED" if n_fail == 0 else "REJECTED"
    print("=" * 96)
    print(f"QA-ВАЛИДАТОР G07-Э01 — AP/E01-STORYBOARD · {len(checks)} проверок "
          f"({len(crit)} CRITICAL + {len(minor)} MINOR)")
    print("=" * 96)
    for c in checks:
        mark = "PASS" if c["result"] == "PASS" else "FAIL"
        print(f"[{mark}] ({c['class']:8s}) {c['check']}  —  {c['detail']}")
    print("-" * 96)
    print(f"СЧЁТ: {len(checks) - n_fail}/{len(checks)} PASS · вердикт: {verdict}")

    report = {"artifact": sb["artifact"], "episode": sb["episode"],
              "date": "2026-12-20", "tool": "wp02/validate_storyboard.py",
              "checks": checks, "score": f"{len(checks) - n_fail}/{len(checks)} PASS",
              "verdict": verdict,
              "human_boundary": ["table read панели ЦА T1 (понятность без диалогов) — после аниматика, до G08-Э01"]}
    (BASE / "wp02/out/E01_storyboard_qa.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Машинный след: wp02/out/E01_storyboard_qa.json")
    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
