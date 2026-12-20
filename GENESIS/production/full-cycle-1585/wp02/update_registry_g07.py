#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Внесение следа G07-Э01 в машинный реестр registry.json:
гейт G07 (экземпляр Э01), артефакт AP/E01-STORYBOARD#V1.0.0, решения JR-0021/JR-0022."""
import json
from pathlib import Path

P = Path(__file__).resolve().parent.parent / "wp01/data/evidence/ap/registry.json"
r = json.loads(P.read_text(encoding="utf-8"))

# 1. Гейт G07: статус экземпляра Э01
for g in r["gates"]:
    if g["gate"] == "G07":
        g["status"] = "CLOSED · APPROVED (экземпляр Э01)"
        g["convened"] = "2026-12-20"
        g["verdict"] = "APPROVED (машинная часть 20/20)"
        g["score"] = "20 PASS / 0 CONDITIONAL / 0 REJECTED"
        g["instance"] = "AP/G07-Э01"
        g["artifact"] = "AP/E01-STORYBOARD#V1.0.0"
        g["report"] = "gates/G07_Gate_Report_E01.md"
        g["producers"] = "смена прораба WP02"
        g["validator"] = "wp02/validate_storyboard.py → wp02/out/E01_storyboard_qa.json"
        break
else:
    raise SystemExit("G07 не найден в gates")

# 2. Решения JR-0021/JR-0022
have = {d["id"] for d in r["decisions"]}
add = [
    {"id": "JR-0021", "date": "2026-12-20", "type": "DECISION", "author": "ORCHESTRATOR",
     "gate": "AP/G07-Э01",
     "what": "G07-Э01: раскадровка 15 планов закрыта машинно (20/20); камера/композиция/звук/style-lock по каждой панели; 28 клипов 3–15 с поставлены в очередь Н3–Н4"},
    {"id": "JR-0022", "date": "2026-12-20", "type": "DECISION", "author": "ORCHESTRATOR",
     "gate": "AP/G07-Э01",
     "what": "Числа человекочитаемых производственных документов генерируются из машинных артефактов (детерминированный экспорт wp02/gen_storyboard_md.py); ручное редактирование таймингов в MD запрещено"},
]
for d in add:
    if d["id"] not in have:
        r["decisions"].append(d)

# 3. Артефакт
arts = {a["id"] for a in r["artifacts"]}
art = {
    "id": "AP/E01-STORYBOARD#V1.0.0",
    "name": "Раскадровка Э01: 15 панелей, 330 с, камера/композиция/звук/style-lock, 28 клипов 3–15 с (QA 20/20)",
    "status": "APPROVED (машинная часть)",
    "gate": "AP/G07-Э01",
    "file": "wp02/out/E01_storyboard.json + wp02/STORYBOARD_E01.md",
    "date": "2026-12-20",
    "produced_by": "смена прораба WP02",
    "validator": "wp02/validate_storyboard.py",
    "human_boundary": ["table read панели ЦА T1 — после аниматика, до G08-Э01"],
}
if art["id"] not in arts:
    r["artifacts"].append(art)

P.write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding="utf-8")
print("OK: gates.G07 → CLOSED · APPROVED; decisions =", len(r["decisions"]),
      "(последний", r["decisions"][-1]["id"], "); artifacts =", len(r["artifacts"]))
