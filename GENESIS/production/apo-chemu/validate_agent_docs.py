#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Объективный критерий приёмки документов мультиагентной системы.

Проверяет AGENT_SYSTEM_TZ_v2.md, AGENT_SYSTEM_ROADMAP_v2.md, AGENT_SYSTEM_RESEARCH_BRIEF_2026-12.md:
  C1  у каждого требования AS-* есть формулировка и способ проверки (непустые ячейки);
  C2  идентификаторы AS-* уникальны и имеют вид AS-<ГРУППА>-<номер>;
  C3  дорожная карта ссылается только на существующие требования и группы;
  C4  ТЗ и карта ссылаются только на существующие решения D1–D9 записки;
  C5  файлы, названные в документах, существуют (кроме заранее объявленных будущих артефактов);
  C6  в записке у каждой находки F1–F9 есть решение и источник.
Код выхода: 0 — все критерии выполнены; 1 — есть нарушения. stdlib-only.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TZ, ROADMAP, BRIEF = (HERE / n for n in (
    "AGENT_SYSTEM_TZ_v2.md", "AGENT_SYSTEM_ROADMAP_v2.md", "AGENT_SYSTEM_RESEARCH_BRIEF_2026-12.md"))

# Артефакты, которые документы называют будущими (создаются в фазах дорожной карты).
PLANNED = {"PROVENANCE.json", "canary_report.json", "AGENT_SYSTEM_TRIAGE_2026-12.md"}
FILE_RE = re.compile(r"`([A-Za-z0-9_./-]+\.(?:md|json|py|yml|csv))`")
ID_RE = re.compile(r"^AS-([A-Z]+)-(\d+)$")


def requirements(tz_text: str) -> tuple[dict[str, tuple[str, str]], list[str]]:
    reqs: dict[str, tuple[str, str]] = {}
    errs: list[str] = []
    for line in tz_text.splitlines():
        if not line.startswith("| AS-"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        rid = cells[0]
        if not ID_RE.match(rid):
            errs.append(f"C2: неверный вид идентификатора «{rid}»")
            continue
        if rid in reqs:
            errs.append(f"C2: повтор идентификатора {rid}")
        if len(cells) < 3 or not cells[1] or not cells[2]:
            errs.append(f"C1: у {rid} нет формулировки или способа проверки")
        reqs[rid] = (cells[1] if len(cells) > 1 else "", cells[2] if len(cells) > 2 else "")
    return reqs, errs


def check(tz_text: str, rm_text: str, brief_text: str, root: Path = HERE) -> list[str]:
    reqs, errs = requirements(tz_text)
    if not reqs:
        errs.append("C1: в ТЗ не найдено ни одного требования AS-*")
    groups = {ID_RE.match(r).group(1) for r in reqs if ID_RE.match(r)}
    # C3
    for m in re.finditer(r"AS-([A-Z]+)-(\d+)", rm_text):
        rid = f"AS-{m.group(1)}-{m.group(2)}"
        if rid not in reqs:
            errs.append(f"C3: карта ссылается на несуществующее требование {rid}")
    for m in re.finditer(r"AS-([A-Z]+)-\*", rm_text):
        if m.group(1) not in groups:
            errs.append(f"C3: карта ссылается на несуществующую группу AS-{m.group(1)}")
    # C4
    defined = {f"D{n}" for n in re.findall(r"\*\*Решение D(\d+)\.?\*\*", brief_text)}
    for name, text in (("ТЗ", tz_text), ("карта", rm_text)):
        for d in sorted(set(re.findall(r"\bD(\d+)\b", text)), key=int):
            if f"D{d}" not in defined:
                errs.append(f"C4: {name} ссылается на решение D{d}, которого нет в записке")
    # C5
    for name, text in (("ТЗ", tz_text), ("карта", rm_text), ("записка", brief_text)):
        for f in sorted(set(FILE_RE.findall(text))):
            if f in PLANNED or "<" in f or "NNN" in f or f.startswith("agents/"):
                continue
            base = f.split("/")[-1]
            if not ((root / f).exists() or (root / base).exists() or (root.parents[2] / f).exists()):
                errs.append(f"C5: {name} называет файл `{f}`, которого нет")
    # C6
    findings = re.split(r"^### F(\d+)\.", brief_text, flags=re.M)
    for i in range(1, len(findings), 2):
        body = findings[i + 1]
        if "**Решение D" not in body:
            errs.append(f"C6: у находки F{findings[i]} нет решения")
        if "Источник" not in body:
            errs.append(f"C6: у находки F{findings[i]} нет источников")
    if len(findings) // 2 < 9:
        errs.append(f"C6: в записке находок {len(findings) // 2}, ожидалось ≥ 9")
    return errs


def main() -> int:
    for p in (TZ, ROADMAP, BRIEF):
        if not p.exists():
            print(f"FATAL: нет файла {p.name}", file=sys.stderr)
            return 2
    errs = check(TZ.read_text(encoding="utf-8"), ROADMAP.read_text(encoding="utf-8"),
                 BRIEF.read_text(encoding="utf-8"))
    reqs, _ = requirements(TZ.read_text(encoding="utf-8"))
    print(f"[validate_agent_docs] требований AS-*: {len(reqs)}")
    for e in errs:
        print(f"  ✗ {e}")
    print("ИТОГ: " + (f"НАРУШЕНИЙ {len(errs)}" if errs else "все критерии выполнены"))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
