#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS x «А ПОЧЕМУ?» — общий валидатор производственных материалов.

Проверяет целостность производственного конвейера серии: наличие артефактов,
структуру научных карточек (доказательство + границы применимости), согласованность
JSON-реестров эпизодов с карточками, честность статусов приёмки, непрерывность
гардероба, математику дорожной карты и сам реестр решений.

stdlib-only. Запуск: python3 PRODUCTION_VALIDATOR.py [путь_к_папке_apo-chemu]
Код возврата: 0 — нет FAIL; 1 — есть FAIL.
"""
import json
import re
import sys
from pathlib import Path

BASE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent

results = []


def add(check, verdict, detail=""):
    results.append((check, verdict, detail))


def read(p):
    return p.read_text(encoding="utf-8") if p.exists() else ""


# V01 — наличие обязательных артефактов
required = [
    "CHARACTER_BIBLE.md", "VISUAL_BIBLE.md", "CHARACTER_WARDROBE_SYSTEM.md",
    "EPISODE_001_WARDROBE_BREAKDOWN.md", "CHARACTER_MODEL_SHEETS_SPEC.md",
    "PILOT_001_SCRIPT.md", "EPISODE_001_SCREENPLAY.md",
    "EPISODE_002_SCREENPLAY.md", "EPISODE_003_SCREENPLAY.md",
    "EPISODE_001_SCIENCE_CARD.md", "EPISODE_003_SCIENCE_CARD.md",
    "PILOT_001_SCIENCE_SAFETY_REVIEW.md", "PILOT_001_ANIMATIC_TIMING.md",
    "PILOT_001_VOICE_DIRECTION.md", "MUSIC_SONG_SOUND_SYSTEM.md",
    "PILOT_001_RELEASE_MANIFEST.json", "PILOT_002_RELEASE_MANIFEST.json",
    "YOUTUBE_LAUNCH_PACKAGE.md", "TZ_ADDENDUM_v1.1.md", "ROADMAP_v1.1.md",
    "REGISTRY.md", "PRODUCTION_VALIDATOR.py",
    "episodes/apo-chemu-001.json", "episodes/apo-chemu-002.json", "episodes/apo-chemu-003.json",
]
missing = [f for f in required if not (BASE / f).exists()]
add("V01 обязательные артефакты", "FAIL" if missing else "PASS",
    "нет файлов: " + ", ".join(missing) if missing else f"{len(required)}/{len(required)} на месте")

# V02 — научные карточки: каждое утверждение имеет Доказательство и Границы
# (два допустимых формата: блоки «### CLAIM-…» со строками «Доказательство:»/«Границы применимости:»
#  или таблица «Утверждения серии» со заполненными столбцами «Источник» и «Границы применимости»)
def card_claims(text):
    """→ (количество, список проблем)"""
    problems = []
    blocks = re.split(r"^### ", text, flags=re.M)[1:]
    claim_blocks = [b for b in blocks if b.startswith("CLAIM-")]
    for b in claim_blocks:
        if "Доказательство:" not in b or "Границы применимости:" not in b:
            problems.append(b.split("\n")[0] + " (блок без Доказательства/Границ)")
    rows = re.findall(r"^\|\s*claim-\d+\s*\|(.+)\|\s*$", text, flags=re.M)
    has_table_header = ("| Источник" in text and "Границы применимости |" in text)
    for r in rows:
        cells = [c.strip() for c in r.split("|")]
        if not has_table_header or len(cells) < 4 or any(not c for c in cells):
            problems.append(f"строка {cells[0][:16] if cells else '?'} (таблица без источника/границ)")
    return len(claim_blocks) + len(rows), problems

for card in ("EPISODE_001_SCIENCE_CARD.md", "EPISODE_003_SCIENCE_CARD.md"):
    n, bad = card_claims(read(BASE / card))
    add(f"V02 карточка {card}", "FAIL" if (n == 0 or bad) else "PASS",
        f"утверждений {n}" + (f", без доказательства/границ: {bad}" if bad else ", у всех есть доказательство и границы"))

# V03 — структура сценария EP003 + запрещённые утверждения
sc = read(BASE / "EPISODE_003_SCREENPLAY.md")
need_sections = ["## Логлайн", "## Драматургический контракт", "## Сценарий и тайминг",
                 "## Закрывающий learning recap", "Финальная загадка"]
absent = [s for s in need_sections if s not in sc]
myths = [m for m in ["небо синее, потому что отражает", "небо отражает океан, потому что"] if m in sc]
add("V03 сценарий EP003: структура и must-not-say", "FAIL" if (absent or myths) else "PASS",
    (f"нет секций: {absent}; " if absent else "") + (f"утверждены мифы: {myths}" if myths else "все секции на месте, мифы не утверждены"))

# V12 — детская реплика EP003 не превращает расчётную оценку claim-003 в универсальный факт
sc_v1 = read(BASE / "EPISODE_003_SCREENPLAY_v1.md")
cue_v1 = read(BASE / "PILOT_003_AUDIO_CUE_SHEET.md")
numeric_child_claim = "в шесть раз веселее красного" in sc_v1
safe_wording = "Синий свет рассеивается заметнее красного!" in sc_v1
cue_aligned = "Синий свет рассеивается заметнее красного!" in cue_v1
add("V12 научная формулировка EP003", "PASS" if (sc_v1 and cue_v1 and not numeric_child_claim and safe_wording and cue_aligned) else "FAIL",
    f"численная реплика снята: {not numeric_child_claim}; безопасная формулировка в сценарии: {safe_wording}; cue sheet синхронизирована: {cue_aligned}")

# V04 — согласованность JSON эпизода с научной карточкой
try:
    j3 = json.loads(read(BASE / "episodes/apo-chemu-003.json"))
    card3 = read(BASE / "EPISODE_003_SCIENCE_CARD.md")
    n_claims_card = (len(re.findall(r"^### CLAIM-", card3, flags=re.M))
                     + len(re.findall(r"^\|\s*claim-\d+\s*\|", card3, flags=re.M)))
    ok_claims = len(j3.get("scientific_claims", [])) == n_claims_card
    ok_chars = set(j3.get("characters", [])) == {"tim", "mira", "beep", "pixel", "bublik"}
    add("V04 JSON(003) ↔ карточка", "PASS" if (ok_claims and ok_chars) else "FAIL",
        f"claims: json {len(j3.get('scientific_claims', []))} / карточка {n_claims_card}; characters ok: {ok_chars}")
except Exception as e:
    add("V04 JSON(003) ↔ карточка", "FAIL", f"ошибка разбора: {e}")
try:
    j1 = json.loads(read(BASE / "episodes/apo-chemu-001.json"))
    card1 = read(BASE / "EPISODE_001_SCIENCE_CARD.md")
    n1_card = len(re.findall(r"^### CLAIM-", card1, flags=re.M))
    ok1 = len(j1.get("scientific_claims", [])) == n1_card
    add("V04 JSON(001) ↔ карточка (исправленный реестр)", "PASS" if ok1 else "FAIL",
        f"claims: json {len(j1.get('scientific_claims', []))} / карточка {n1_card}")
except Exception as e:
    add("V04 JSON(001) ↔ карточка", "FAIL", f"ошибка разбора: {e}")

# V05 — честность приёмок: производство не должно обгонять утверждения
def honesty(path, deliver_key="deliverables", appr_key="acceptance"):
    d = json.loads(read(BASE / path))
    ahead = []
    for it in d.get(deliver_key, []) if isinstance(d.get(deliver_key), list) else []:
        st = str(it.get("status", "")).lower()
        if st in {"created", "done", "published", "final", "master_ready"}:
            ahead.append(it.get("asset_id"))
    appr = d.get(appr_key, {})
    unapproved = [k for k, v in appr.items() if v is False]
    return ahead, unapproved

issues = []
for f in ("episodes/apo-chemu-001.json", "episodes/apo-chemu-003.json"):
    ahead, unapproved = honesty(f)
    if ahead:
        issues.append(f"{f}: готовые артефакты при неподписанных приёмках: {ahead}")
add("V05 приёмки не обходятся", "FAIL" if issues else "PASS",
    "; ".join(issues) if issues else "готовых артефактов без подписанных ворот нет")

# V06 — математика дорожной карты (таблица «Блок | Оценка % | Вес %»)
rm = read(BASE / "ROADMAP_v1.1.md")
rows = re.findall(r"\|\s*([^|]+)\|\s*(\d+)%\s*\|\s*(\d+)%", rm)
total = sum(int(p) / 100 * int(w) / 100 for _, p, w in rows) * 100
m = re.search(r"~(\d+(?:[.,]\d+)?)%", rm)
declared = float(m.group(1).replace(",", ".")) if m else None
if not rows or declared is None:
    add("V06 проценты дорожной карты", "FAIL",
        f"не найдены строки «оценка % + вес %» ({len(rows)} шт) или декларация «~NN%» — дорожная карта не согласована с валидатором")
else:
    diff = abs(total - declared)
    verdict = "PASS" if (len(rows) >= 6 and diff <= 5) else "FAIL"
    add("V06 проценты дорожной карты", verdict,
        f"блоков {len(rows)}, расчёт {total:.2f}%, декларация ~{declared}%, расхождение {diff:.2f} п.п. (допуск 5)")

# V07 — непрерывность гардероба между сериями
anchors = ["бирюзовый худи", "жёлтая куртка", "фиолетовый рюкзак", "графитовая шерсть",
           "кремовая шерсть", "оранжевый платок"]
sc2 = read(BASE / "EPISODE_002_SCREENPLAY.md")
lost2 = [a for a in anchors if a not in sc2]
lost3 = [a for a in anchors if a not in sc]
add("V07 гардеробные якоря EP02↔EP03", "PASS" if not (lost2 or lost3) else "FAIL",
    f"в EP02 нет: {lost2}; в EP03 нет: {lost3}" if (lost2 or lost3) else "шесть якорей в обеих сериях")

# V08 — реестр решений существует и append-only
rg_ = read(BASE / "REGISTRY.md")
has_entries = bool(re.search(r"R-\d{3}", rg_)) and bool(re.search(r"D-\d{3}", rg_))
has_dates = "2026-12-16" in rg_
add("V08 реестр решений", "PASS" if (has_entries and has_dates) else "FAIL",
    f"записи R/D есть: {has_entries}; даты есть: {has_dates}")

# V09 — ворота G0–G7 в ТЗ
tz = read(BASE / "TZ_ADDENDUM_v1.1.md")
gates = [f"G{i}" for i in range(8) if re.search(rf"\|\s*G{i}\s*\|", tz)]
add("V09 ворота G0–G7", "PASS" if len(gates) == 8 else "FAIL",
    f"найдено ворот {len(gates)}/8: {gates}")

# V10 — JSON-реестры парсятся и содержат ключевые поля
json_ok, json_err = [], []
for f in ("episodes/apo-chemu-001.json", "episodes/apo-chemu-002.json", "episodes/apo-chemu-003.json"):
    try:
        d = json.loads(read(BASE / f))
        assert "episode_id" in d or "canonical_subject" in d
        json_ok.append(f)
    except Exception as e:
        json_err.append(f"{f}: {e}")
add("V10 JSON-реестры эпизодов", "FAIL" if json_err else "PASS",
    "; ".join(json_err) if json_err else f"{len(json_ok)}/3 парсятся")

def _project_state_ok(pipeline: dict) -> bool:
    """Состояние проекта: PAUSED (историческая пауза РШ-027) либо снятие паузы
    по закону критерия 2026-12-31, статья 3 — fail-closed на любых иных значениях."""
    ps = pipeline.get("project_status")
    if ps == "PAUSED":
        return True
    if ps == "ACTIVE_BY_CRITERION":
        freeze = pipeline.get("operational_freeze") or {}
        lift = freeze.get("lift") or {}
        return (freeze.get("status") == "LIFTED_BY_CRITERION"
                and bool(lift.get("law"))
                and bool(lift.get("ledger_pr"))
                and isinstance(lift.get("conditions_met"), list)
                and len(lift.get("conditions_met")) >= 3)
    return False


def _project_state_label(pipeline: dict) -> str:
    ps = pipeline.get("project_status")
    if ps == "PAUSED":
        return "PAUSED"
    if ps == "ACTIVE_BY_CRITERION":
        return "ACTIVE_BY_CRITERION (lift: " + str((pipeline.get("operational_freeze") or {}).get("status")) + ")"
    return "UNKNOWN(" + str(ps) + ")"


# V11 — сверка дорожной карты с фактическими статусами pipeline (8 ворот на каждый зарегистрированный эпизод)
try:
    pipeline = json.loads(read(BASE / "PRODUCTION_PIPELINE.json"))
    products = pipeline.get("products", {})
    gate_total = 0
    gate_pass = 0
    gate_bad = []
    for pid, product in products.items():
        gates = product.get("gates", {})
        for gate in [f"G{i}" for i in range(8)]:
            status = (gates.get(gate) or {}).get("status")
            gate_total += 1
            if status == "PASS":
                gate_pass += 1
            elif status not in {"FAIL", "BLOCKED", "NOT_STARTED"}:
                gate_bad.append(f"{pid}/{gate}={status!r}")
    pct = (100.0 * gate_pass / gate_total) if gate_total else 0.0
    roadmap = read(BASE / "ROADMAP_v1.1.md")
    # Use the latest explicitly dated machine-readable snapshot; earlier
    # 20/24 figures remain valid historical records after EP004 registration.
    marker = "## Текущий срез pipeline v1.9"
    current_snapshot = roadmap.rsplit(marker, 1)[-1] if marker in roadmap else ""
    pct_match = re.search(r"([0-9]+(?:[.,][0-9]+)?)% gate coverage", current_snapshot)
    count_match = re.search(r"Машиночитаемая запись[^\n]*?([0-9]+)/([0-9]+) PASS", current_snapshot)
    declared_pct = float(pct_match.group(1).replace(",", ".")) if pct_match else None
    declared_counts = (int(count_match.group(1)), int(count_match.group(2))) if count_match else None
    expected_total = len(products) * 8
    ok = (len(products) > 0 and gate_total == expected_total and not gate_bad
          and declared_pct is not None and abs(declared_pct - pct) < 0.01
          and declared_counts == (gate_pass, gate_total)
          and pipeline.get("progress_snapshot", {}).get("passed") == gate_pass
          and pipeline.get("progress_snapshot", {}).get("total_gates") == gate_total
          and pipeline.get("progress_snapshot", {}).get("not_started") == gate_total - gate_pass
          and abs(float(pipeline.get("progress_snapshot", {}).get("gate_coverage_pct", -999)) - pct) < 0.01
          and _project_state_ok(pipeline))
    state = _project_state_label(pipeline)
    add("V11 дорожная карта ↔ pipeline", "PASS" if ok else "FAIL",
        f"pipeline {gate_pass}/{gate_total} ({pct:.1f}%); roadmap {declared_counts}/{declared_pct}; products: {len(products)}; invalid: {gate_bad}; state: {state}")
except Exception as e:
    add("V11 дорожная карта ↔ pipeline", "FAIL", f"ошибка сверки: {e}")


# V13 — EP003 audio-session manifest is complete, traceable, and does not invent recordings
try:
    audio = json.loads(read(BASE / "EP003_AUDIO_SESSION_MANIFEST.json"))
    cue = read(BASE / "PILOT_003_AUDIO_CUE_SHEET.md")
    cue_ids = re.findall(r"^\| (E3-S[0-9]+-[0-9]+) \|", cue, re.M)
    items = audio.get("items", [])
    item_ids = [x.get("cue_id") for x in items]
    unique = len(item_ids) == len(set(item_ids))
    complete = sorted(cue_ids) == sorted(item_ids) and len(items) == 20
    cue_rows = {}
    for line in cue.splitlines():
        if re.match(r"^\| E3-S[0-9]+-[0-9]+ \|", line):
            cols = [part.strip() for part in line.split("|")]
            match = re.search(r"«([^»]*)»", cols[4])
            cue_rows[cols[1]] = {
                "scene": int(cols[2]),
                "performer": cols[3],
                "text": match.group(1) if match else None,
            }
    manifest_rows = {x.get("cue_id"): x for x in items}
    content_aligned = all(
        cue_rows.get(cid) is not None
        and manifest_rows[cid].get("scene") == cue_rows[cid]["scene"]
        and manifest_rows[cid].get("performer") == cue_rows[cid]["performer"]
        and manifest_rows[cid].get("text") == cue_rows[cid]["text"]
        for cid in cue_ids if cid in manifest_rows
    ) and set(cue_rows) == set(manifest_rows)
    blocked_ok = all(x.get("audio_asset") is None and x.get("takes") == 0
                     for x in items if x.get("status") == "BLOCKED_BY_SCIENCE_REVIEW")
    truthful = (audio.get("state") == "PREPARATION_ONLY_NOT_RECORDED"
                and audio.get("recording_authorized") is False
                and all(x.get("audio_asset") is None and x.get("takes") == 0 for x in items))
    add("V13 EP003 audio manifest ↔ cue sheet", "PASS" if (unique and complete and content_aligned and blocked_ok and truthful) else "FAIL",
        f"cue IDs {len(cue_ids)} / manifest {len(items)}; unique={unique}; scene/performer/text aligned={content_aligned}; blocked guarded={blocked_ok}; no fictitious takes/assets={truthful}")
except Exception as e:
    add("V13 EP003 audio manifest ↔ cue sheet", "FAIL", f"ошибка сверки: {e}")

# Отчёт
print("GENESIS x «А ПОЧЕМУ?» — валидатор производственных материалов")
print(f"База: {BASE}")
print("-" * 72)
for check, verdict, detail in results:
    mark = {"PASS": "PASS", "FAIL": "FAIL", "WARN": "WARN"}[verdict]
    print(f"[{mark}] {check} — {detail}")
fails = sum(1 for _, v, _ in results if v == "FAIL")
warns = sum(1 for _, v, _ in results if v == "WARN")
passes = sum(1 for _, v, _ in results if v == "PASS")
print("-" * 72)
print(f"ИТОГО: PASS={passes} FAIL={fails} WARN={warns}")
sys.exit(1 if fails else 0)
