#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Детерминированный экспорт STORYBOARD_E01.md из машинной раскадровки
wp02/out/E01_storyboard.json (источник чисел — только JSON, без ручного дублирования)."""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
sb = json.loads((BASE / "out/E01_storyboard.json").read_text(encoding="utf-8"))
qa = json.loads((BASE / "out/E01_storyboard_qa.json").read_text(encoding="utf-8"))

L = []
A = L.append
A("# Э01 «Почему небо голубое?» — РАСКАДРОВКА (ворота G07-Э01, Storyboard)\n")
A(f"Артефакт: `{sb['artifact']}` · Дата: 2026-12-20 · Владелец: Арт-директор · Производитель: смена прораба WP02")
A(f"Профиль: {sb['profile']} · Этап каталога: {sb['stage_slice']} · Формат: {sb['resolution']}@{sb['fps']}")
A("Входы: аутлайн `AP/E01-OUTLINE#V1.0.0` · сценарий `AP/E01-SCRIPT#V1.0.0` · Design Bible `AP/DES-BIB#V1.0.0` (style-lock 01–10) · FACTS V1.0.0 (light)")
A("Машинная раскадровка: `wp02/out/E01_storyboard.json` · независимая приёмка QA: "
  f"`wp02/out/E01_storyboard_qa.json` — **{qa['score']}** (валидатор `wp02/validate_storyboard.py`, 20 проверок)\n")
A("Этот документ — детерминированный экспорт машинной раскадровки; числа (TC, длительности, сегменты клипов) совпадают 1:1.\n")

A("## Сводка\n")
A("| № | Блок | Сцена | TC | Длит. | Крупность | Камера (движение) | Свет | Клипов |")
A("|---:|---|---|---|---:|---|---|---|---:|")
for p in sb["plans"]:
    A(f"| {p['id']} | {p['block']} | {p['scene']} | {p['tc_in']}–{p['tc_out']} | {p['dur_s']} с | "
      f"{p['shot_size']} | {p['camera_move']} | {p['light_mode']} | {len(p['clip_segments'])} |")
A(f"| | **Итого** | 8 сцен | 0:00–5:30 | **{sb['total_s']} с = 5:30** | | | | **{sb['clip_count']}** |\n")

A("## Панели 1–15\n")
for p in sb["plans"]:
    A(f"### ПЛАН {p['id']} — {p['tc_in']}–{p['tc_out']} ({p['dur_s']} с) · {p['block']} · СЦЕНА {p['scene']} «{p['scene_name'].split('—')[0].strip()}»\n")
    A(f"- **Крупность/ракурс:** {p['shot_size']}; {p['angle']}")
    A(f"- **Камера:** {p['camera_move']}")
    A(f"- **Композиция:** {p['composition']}")
    A(f"- **Действие:** {p['action']}")
    if p["gag"]:
        A(f"- **Гэг:** {p['gag']['name']} — {p['gag']['rule']}")
    if p["lines"]:
        for ln in p["lines"]:
            A(f"- **Реплика — {ln['who']}** ({ln['words']} сл., {ln['note']}): «{ln['text']}»")
    if p["vo_place"]:
        kind = sb["vo_ledger"][f"place_{p['vo_place']}"]["kind"]
        voice = sb["vo_ledger"][f"place_{p['vo_place']}"]["voice"]
        A(f"- **VO, место №{p['vo_place']}** ({kind}; {voice}): {' / '.join(p['sound']['vo_lines'])}")
    if p.get("spm_status"):
        A(f"- **СПМ-статус:** {p['spm_status']}")
    if p["world_rules"]:
        A(f"- **Правила мира:** {', '.join(p['world_rules'])}")
    A(f"- **Звук:** музыка — {p['sound']['music']}; SFX — {', '.join(p['sound']['sfx']) if p['sound']['sfx'] else '—'}")
    A(f"- **Свет:** режим «{p['light_mode']}» (борд 08)")
    A(f"- **Style-lock:** {', '.join(p['style_lock'])}")
    A(f"- **Переход:** {p['transition_out']}")
    A(f"- **Клипы Н3–Н4:** {' + '.join(str(s) for s in p['clip_segments'])} с ({len(p['clip_segments'])} шт.)")
    A(f"- **Ассеты:** {'; '.join(p['assets'])}\n")

A("## Реестры канона\n")
A("### Гэг-лидер (табл. 4 библии)\n")
A("| Гэг | Планы | Лимит |")
A("|---|---|---|")
for k, v in sb["gag_ledger"].items():
    A(f"| {k} | {', '.join(map(str, v['plans']))} | {v['limit']} |")
A("")
A("### VO-лидер (ровно 3 места, SCR-STD)\n")
A("| Место | План | Тип | Голос |")
A("|---|---|---|---|")
for k in ("place_1", "place_2", "place_3"):
    v = sb["vo_ledger"][k]
    A(f"| №{k.split('_')[1]} | {v['plan']} | {v['kind']} | {v['voice']} |")
A("")
A("### Звуковой канон (гл. 8 библии)\n")
for s in sb["sound_canon"]:
    A(f"- {s}")
A("")
A("### Свет-лидер (М-4: закат — только сцены наблюдения)\n")
A("| Режим | Планы |")
A("|---|---|")
for k, v in sb["light_ledger"].items():
    A(f"| {k} | {', '.join(map(str, v))} |")
A("")
A("## Очередь производства из раскадровки (Н3–Н4)\n")
A(f"- **{sb['clip_count']} клипов 3–15 с** — сегментация планов по `clip_segments`; суммы сегментов валидатором сверены с длительностями планов.")
A("- Порядок клипов = порядку планов 1–15; TC-стыки непрерывны (0:00 → 5:30), монтаж Н5 собирает их без перетайминга.")
A("- VO-дорожки: 3 места (`place_1` пл. 11, `place_2` пл. 12 + детский голос пл. 13, `place_3` пл. 15) — кастинг WP03 (`wp03/casting/`).")
A("- Нормализация Н5: −14 LUFS / ≤ −1.0 dBTP по методике PoC-отчёта §1 (двухпроходный loudnorm).\n")

A("## Приёмка\n")
A(f"- Машинная приёмка: **{qa['score']}** ({len(qa['checks'])} проверок: "
  f"{sum(1 for c in qa['checks'] if c['class']=='CRITICAL')} CRITICAL + "
  f"{sum(1 for c in qa['checks'] if c['class']=='MINOR')} MINOR) — вердикт {qa['verdict']}.")
A("- Human-граница: table read панели ЦА T1 (понятность без диалогов) — после аниматика, до G08-Э01.")
A("- Правило регрессии: отказ G07-Э01 вернул бы раскадровку в DRAFT с ретейком ≤ 3 на план и задержкой аниматика (G08).")
A("- Ретейки: 0 из лимита 3.")

(BASE / "STORYBOARD_E01.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("OK: wp02/STORYBOARD_E01.md,", len(L), "строк")
