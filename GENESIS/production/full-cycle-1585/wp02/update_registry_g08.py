#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Внесение следа G08-Э01 (аниматик) в машинный реестр registry.json."""
import json
from pathlib import Path

P = Path(__file__).resolve().parent.parent / "wp01/data/evidence/ap/registry.json"
r = json.loads(P.read_text(encoding="utf-8"))

for g in r["gates"]:
    if g["gate"] == "G08":
        g["status"] = "CLOSED · APPROVED (машинная часть; экземпляр Э01; панель ЦА T1 — human-граница)"
        g["convened"] = "2026-12-20"
        g["verdict"] = "APPROVED (машинная часть 10/10)"
        g["score"] = "10 PASS / 0 CONDITIONAL / 0 REJECTED"
        g["instance"] = "AP/G08-Э01"
        g["artifact"] = "AP/E01-ANIMATIC#V0.5"
        g["report"] = "gates/G08_Gate_Report_E01.md"
        g["producers"] = "смена прораба"
        break
else:
    raise SystemExit("G08 не найден")

have = {d["id"] for d in r["decisions"]}
for d in [
    {"id": "JR-0023", "date": "2026-12-20", "type": "DECISION", "author": "ORCHESTRATOR",
     "gate": "AP/G08-Э01",
     "what": "G08-Э01: аниматик 330.00 с из 15 клипов по машинной раскадровке; Ken Burns по камере планов; музыка seed 42; VO 200/220/250/310 с; −14.0 LUFS"},
    {"id": "JR-0024", "date": "2026-12-20", "type": "DECISION", "author": "ORCHESTRATOR",
     "gate": "AP/G08-Э01",
     "what": "Ограничение среды: ре-энкод 330 с превышает окно сборки — fade-обрамление перенесено на Н5; аниматик собирается remux-ом faststart (тайминг и нормализация полные)"},
]:
    if d["id"] not in have:
        r["decisions"].append(d)

arts = {a["id"] for a in r["artifacts"]}
art = {
    "id": "AP/E01-ANIMATIC#V0.5",
    "name": "Аниматик Э01: 15 клипов, 330.00 с, Ken Burns, музыка seed 42, VO 3 места + детский голос, −14.0 LUFS",
    "status": "APPROVED (машинная часть)",
    "gate": "AP/G08-Э01",
    "file": "pilot/E01_Animatic_330s.mp4 + pilot/Animatic_REPORT.md",
    "date": "2026-12-20",
    "produced_by": "смена прораба",
    "human_boundary": ["панель ЦА T1 (понятность без диалогов) — до закрытия G08-Э01"],
}
if art["id"] not in arts:
    r["artifacts"].append(art)

P.write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding="utf-8")
print("OK: gates.G08 → CLOSED · APPROVED (машинная часть); decisions =", len(r["decisions"]),
      "; artifacts =", len(r["artifacts"]))
