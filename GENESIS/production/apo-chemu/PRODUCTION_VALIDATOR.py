#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS x «А ПОЧЕМУ?» — общий валидатор производственных материалов.

stdlib-only. Запуск: python3 PRODUCTION_VALIDATOR.py [путь_к_папке_apo-chemu]
Код возврата: 0 — нет FAIL; 1 — есть FAIL.

P0 2026-12-18: fail-closed — G4/G5 with signoff=null cannot be PASS.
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


# V01 — список обязательных артефактов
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

# V02 — научные карточки
def card_claims(text):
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

# V03 — структура сценария EP003
sc = read(BASE / "EPISODE_003_SCREENPLAY.md")
need_sections = ["## Логлайн", "## Драматургический контракт", "## Сценарий и тайминг",
                 "## Закрывающий learning recap", "Финальная загадка"]
absent = [s for s in need_sections if s not in sc]
myths = [m for m in ["небо синее, потому что отражает", "небо отражает океан, потому что"] if m in sc]
add("V03 сценарий EP003: структура и must-not-say", "FAIL" if (absent or myths) else "PASS",
    (f"нет секций: {absent}; " if absent else "") + (f"утверждены мифы: {myths}" if myths else "все секции на месте, мифы не утверждены"))

# V12 — детская реплика EP003
sc_v1 = read(BASE / "EPISODE_003_SCREENPLAY_v1.md")
cue_v1 = read(BASE / "PILOT_003_AUDIO_CUE_SHEET.md")
numeric_child_claim = "в шесть раз веселее красного" in sc_v1
safe_wording = "Синий свет рассеивается заметнее красного!" in sc_v1
cue_aligned = "Синий свет рассеивается заметнее красного!" in cue_v1
add("V12 научная формулировка EP003", "PASS" if (sc_v1 and cue_v1 and not numeric_child_claim and safe_wording and cue_aligned) else "FAIL",
    f"численная реплика снята: {not numeric_child_claim}; безопасная формулировка: {safe_wording}; cue: {cue_aligned}")

# V04 — JSON ↔ карточка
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
    add("V04 JSON(001) ↔ карточка", "PASS" if ok1 else "FAIL",
        f"claims: json {len(j1.get('scientific_claims', []))} / карточка {n1_card}")
except Exception as e:
    add("V04 JSON(001) ↔ карточка", "FAIL", f"ошибка разбора: {e}")

# V05 — честность приёмок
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

# V06 — математика дорожной карты
rm = read(BASE / "ROADMAP_v1.1.md")
rows = re.findall(r"\|\s*([^|]+)\|\s*(\d+)%\s*\|\s*(\d+)%", rm)
total = sum(int(p) / 100 * int(w) / 100 for _, p, w in rows) * 100
m = re.search(r"~(\d+(?:[.,]\d+)?)%", rm)
declared = float(m.group(1).replace(",", ".")) if m else None
if not rows or declared is None:
    add("V06 проценты дорожной карты", "FAIL",
        f"не найдены строки «оценка % + вес %» ({len(rows)} шт) или декларация «~NN%»")
else:
    diff = abs(total - declared)
    verdict = "PASS" if (len(rows) >= 6 and diff <= 5) else "FAIL"
    add("V06 проценты дорожной карты", verdict,
        f"блоков {len(rows)}, расчёт {total:.2f}%, декларация ~{declared}%, расхождение {diff:.2f} п.п.")

# V07 — гардероб
anchors = ["бирюзовый худи", "жёлтая куртка", "фиолетовый рюкзак", "графитовая шерсть",
           "кремовая шерсть", "оранжевый платок"]
sc2 = read(BASE / "EPISODE_002_SCREENPLAY.md")
lost2 = [a for a in anchors if a not in sc2]
lost3 = [a for a in anchors if a not in sc]
add("V07 гардеробные якоря EP02↔EP03", "PASS" if not (lost2 or lost3) else "FAIL",
    f"в EP02 нет: {lost2}; в EP03 нет: {lost3}" if (lost2 or lost3) else "шесть якорей в обеих сериях")

# V08 — реестр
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

# V10 — JSON-реестры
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

# V11 — сверка pipeline (обновлено: REVIEW_REQUIRED допустим)
try:
    pipeline = json.loads(read(BASE / "PRODUCTION_PIPELINE.json"))
    products = pipeline.get("products", {})
    gate_total = 0
    gate_pass = 0
    gate_review = 0
    gate_bad = []
    allowed = {"PASS", "FAIL", "BLOCKED", "NOT_STARTED", "REVIEW_REQUIRED"}
    for pid, product in products.items():
        gates = product.get("gates", {})
        for gate in [f"G{i}" for i in range(8)]:
            status = (gates.get(gate) or {}).get("status")
            gate_total += 1
            if status == "PASS":
                gate_pass += 1
            elif status == "REVIEW_REQUIRED":
                gate_review += 1
            elif status not in allowed:
                gate_bad.append(f"{pid}/{gate}={status!r}")
    pct = (100.0 * gate_pass / gate_total) if gate_total else 0.0
    snap = pipeline.get("progress_snapshot", {})
    ok = (len(products) == 3 and gate_total == 24 and not gate_bad
          and snap.get("passed") == gate_pass
          and snap.get("total_gates") == gate_total)
    add("V11 pipeline statuses", "PASS" if ok else "FAIL",
        f"PASS={gate_pass} REVIEW_REQUIRED={gate_review} total={gate_total}; invalid={gate_bad}; snap_ok={ok}")
except Exception as e:
    add("V11 pipeline statuses", "FAIL", f"ошибка сверки: {e}")

# V13 — EP003 audio manifest
try:
    audio = json.loads(read(BASE / "EP003_AUDIO_SESSION_MANIFEST.json"))
    cue = read(BASE / "PILOT_003_AUDIO_CUE_SHEET.md")
    cue_ids = re.findall(r"^\| (E3-S[0-9]+-[0-9]+) \|", cue, re.M)
    items = audio.get("items", [])
    item_ids = [x.get("cue_id") for x in items]
    unique = len(item_ids) == len(set(item_ids))
    complete = sorted(cue_ids) == sorted(item_ids) and len(items) == 20
    truthful = (audio.get("state") == "PREPARATION_ONLY_NOT_RECORDED"
                and audio.get("recording_authorized") is False
                and all(x.get("audio_asset") is None and x.get("takes") == 0 for x in items))
    add("V13 EP003 audio manifest", "PASS" if (unique and complete and truthful) else "FAIL",
        f"cue {len(cue_ids)} / manifest {len(items)}; unique={unique}; no fictitious takes={truthful}")
except Exception as e:
    add("V13 EP003 audio manifest", "FAIL", f"ошибка: {e}")

# V14 — P0 fail-closed: G4/G5 cannot be PASS when signoff is null
try:
    pipeline = json.loads(read(BASE / "PRODUCTION_PIPELINE.json"))
    greenwash = []
    for pid, product in pipeline.get("products", {}).items():
        for gate_id in ("G4", "G5"):
            g = (product.get("gates") or {}).get(gate_id) or {}
            status = g.get("status")
            signoff = g.get("signoff")
            if status == "PASS" and not signoff:
                greenwash.append(f"{pid}/{gate_id}: PASS with signoff=null")
    add("V14 G4/G5 fail-closed (signoff required for PASS)",
        "FAIL" if greenwash else "PASS",
        "; ".join(greenwash) if greenwash else "no PASS with empty signoff on G4/G5")
except Exception as e:
    add("V14 G4/G5 fail-closed", "FAIL", f"ошибка: {e}")

# Отчёт
print("GENESIS x «А ПОЧЕМУ?» — валидатор производственных материалов")
print(f"База: {BASE}")
print("-" * 72)
for check, verdict, detail in results:
    print(f"[{verdict}] {check} — {detail}")
fails = sum(1 for _, v, _ in results if v == "FAIL")
warns = sum(1 for _, v, _ in results if v == "WARN")
passes = sum(1 for _, v, _ in results if v == "PASS")
print("-" * 72)
print(f"ИТОГО: PASS={passes} FAIL={fails} WARN={warns}")
sys.exit(1 if fails else 0)
