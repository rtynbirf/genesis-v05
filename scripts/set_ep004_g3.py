# -*- coding: utf-8 -*-
"""Обновление PRODUCTION_PIPELINE.json: EP004 G3 → PASS по доказательствам
(раскадровка v2.0 + гардеробная разбивка + канон-листы РШ-018).

Правила конвейера: PASS только по существующим непустым файлам; PASS не
ставится через пропущенные ворота (G0→G1→G2 EP004 уже PASS по v2.0).
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent / "GENESIS" / "production" / "apo-chemu"
P = ROOT / "PRODUCTION_PIPELINE.json"

pipe = json.loads(P.read_text(encoding="utf-8"))
prod = pipe["products"]["apo-chemu-004"]

assert prod["gates"]["G2"]["status"] == "PASS", "PASS не ставится через пропущенные ворота"
for ev in ["EPISODE_004_STORYBOARD_v2.md", "EPISODE_004_WARDROBE_BREAKDOWN.md",
           "assets/model-sheets/MS_TIM_v1.png", "assets/model-sheets/MS_MIRA_v1.png",
           "assets/model-sheets/MS_BEEP_v1.png", "assets/model-sheets/MS_PIXEL_v1.png",
           "assets/model-sheets/MS_BUBLIK_v1.png"]:
    f = ROOT / ev
    assert f.is_file() and f.stat().st_size > 0, f"нет доказательства: {ev}"

g3 = prod["gates"]["G3"]
g3.update({
    "status": "PASS",
    "date": "2026-12-20",
    "who": "полимат-агент (мандат хозяина)",
    "evidence": [
        "EPISODE_004_STORYBOARD_v2.md",
        "EPISODE_004_WARDROBE_BREAKDOWN.md",
        "assets/model-sheets/MS_TIM_v1.png",
        "assets/model-sheets/MS_MIRA_v1.png",
        "assets/model-sheets/MS_BEEP_v1.png",
        "assets/model-sheets/MS_PIXEL_v1.png",
        "assets/model-sheets/MS_BUBLIK_v1.png",
    ],
    "signoff": "полимат-агент (мандат хозяина, РШ-018)",
    "note": ("раскадровка v2.0 согласована со сценарием v2.0 (9 сцен, 34 плана, 280 с — "
             "машинная проверка scripts/check_ep004_storyboard_v2.py); гардеробная разбивка по "
             "канон-листам РШ-018; музейный объект выбран: Met 1988.433.1 (Public Domain CC0, "
             "DP293243.jpg); раскадровка v1 заменена v2 (ЗАМ-015); ЗАМ-014 (sign-off "
             "ассириолога перед записью) — ОТКРЫТО, блокирует запись, не G3"),
})
prod["status"] = "DIRECTING"

pipe["version"] = "2.1"
pipe["updated"] = "2026-12-20"
P.write_text(json.dumps(pipe, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("PRODUCTION_PIPELINE.json → v2.1: apo-chemu-004 G3 PASS")
