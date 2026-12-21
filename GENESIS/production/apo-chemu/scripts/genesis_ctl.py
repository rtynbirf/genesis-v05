#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""genesis_ctl — единый пульт над уже существующими механизмами GENESIS-производства.

Читает PRODUCTION_PIPELINE.json и ничего не запускает из производства. Команды:
  status [--json]   честный срез: ворота, заморозка, вердикт guard, итог валидатора
  check             код 0, если снимок progress_snapshot совпадает с воротами и состояние паузы непротиворечиво
  sync [--write]    показать (или записать) пересчитанный progress_snapshot; статусы ворот не меняются
Числа берутся только из статусов ворот (правило ТЗ: «пересчёт по pipeline, не по тексту отчёта»).
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from production_guard import ensure_production_active  # noqa: E402

APO = HERE.parent
PIPELINE = APO / "PRODUCTION_PIPELINE.json"
GATES = [f"G{i}" for i in range(8)]


def load(path: Path = PIPELINE) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def compute(pipeline: dict) -> dict:
    counts = {"PASS": 0, "BLOCKED": 0, "NOT_STARTED": 0, "FAIL": 0}
    per_episode = {}
    for pid, product in pipeline.get("products", {}).items():
        gates = product.get("gates", {})
        row = [(gates.get(g) or {}).get("status", "MISSING") for g in GATES]
        per_episode[pid] = row.count("PASS")
        for st in row:
            counts[st] = counts.get(st, 0) + 1
    total = 8 * len(per_episode)
    pct = round(100.0 * counts["PASS"] / total, 2) if total else 0.0
    return {"total_gates": total, "passed": counts["PASS"], "blocked": counts["BLOCKED"],
            "not_started": counts["NOT_STARTED"], "gate_coverage_pct": pct, "per_episode": per_episode,
            "unknown": {k: v for k, v in counts.items() if k not in ("PASS", "BLOCKED", "NOT_STARTED", "FAIL")}}


def problems(pipeline: dict) -> list[str]:
    """Расхождения учёта и противоречия состояния паузы. Пустой список — всё сходится."""
    out = []
    calc = compute(pipeline)
    snap = pipeline.get("progress_snapshot", {})
    for key in ("total_gates", "passed", "blocked", "not_started"):
        if snap.get(key) != calc[key]:
            out.append(f"progress_snapshot.{key}={snap.get(key)!r}, по воротам {calc[key]}")
    if abs(float(snap.get("gate_coverage_pct", -1)) - calc["gate_coverage_pct"]) > 0.01:
        out.append(f"progress_snapshot.gate_coverage_pct={snap.get('gate_coverage_pct')!r}, по воротам {calc['gate_coverage_pct']}")
    if calc["unknown"]:
        out.append(f"неизвестные статусы ворот: {calc['unknown']}")
    status = pipeline.get("project_status")
    freeze = (pipeline.get("operational_freeze") or {}).get("status")
    if status == "ACTIVE" and freeze == "ACTIVE":
        out.append("project_status=ACTIVE при operational_freeze=ACTIVE: пауза снята не до конца")
    if status == "PAUSED":
        loose = [pid for pid, p in pipeline.get("products", {}).items()
                 if p.get("production_status") != "BLOCKED"]
        if loose:
            out.append(f"пауза активна, но эпизоды не BLOCKED: {loose}")
    return out


def guard_verdict() -> str:
    try:
        ensure_production_active(PIPELINE)
        return "ALLOWED"
    except RuntimeError as exc:
        return f"BLOCKED: {exc}"


def validator_summary() -> str:
    try:
        r = subprocess.run([sys.executable, str(APO / "PRODUCTION_VALIDATOR.py")], capture_output=True,
                           text=True, timeout=120, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return f"не запущен: {exc}"
    m = re.search(r"ИТОГО: PASS=(\d+) FAIL=(\d+) WARN=(\d+)", r.stdout)
    return m.group(0) if m else "итог не найден"


def cmd_status(args: argparse.Namespace) -> int:
    p = load()
    calc = compute(p)
    info = {"project_status": p.get("project_status"),
            "operational_freeze": (p.get("operational_freeze") or {}).get("status"),
            "guard": guard_verdict(), "gate_coverage": f"{calc['passed']}/{calc['total_gates']} = {calc['gate_coverage_pct']}%",
            "per_episode": calc["per_episode"], "not_started": calc["not_started"],
            "released_historical": p.get("progress_snapshot", {}).get("released_episodes"),
            "validator": validator_summary(), "problems": problems(p)}
    if args.json:
        print(json.dumps(info, ensure_ascii=False, indent=1))
    else:
        for k, v in info.items():
            print(f"{k:20} {v}")
        print("\nПока пауза: разрешён только read-only аудит и работа над механизмом блокировки/контроля.")
    return 0


def cmd_check(_: argparse.Namespace) -> int:
    found = problems(load())
    for line in found:
        print("ПРОБЛЕМА:", line)
    print("учёт сходится" if not found else f"проблем: {len(found)}")
    return 1 if found else 0


def cmd_sync(args: argparse.Namespace) -> int:
    calc = compute(load())
    fields = {"total_gates": calc["total_gates"], "passed": calc["passed"], "blocked": calc["blocked"],
              "not_started": calc["not_started"], "gate_coverage_pct": calc["gate_coverage_pct"]}
    print(json.dumps(fields, ensure_ascii=False))
    if args.write:
        text = PIPELINE.read_text(encoding="utf-8")
        for k, v in fields.items():
            text, n = re.subn(rf'("{k}"\s*:\s*)[0-9.]+', rf"\g<1>{v}", text, count=1)
            if n != 1:
                print(f"поле {k} не найдено", file=sys.stderr)
                return 2
        PIPELINE.write_text(text, encoding="utf-8")
        print("progress_snapshot обновлён; статусы ворот не тронуты")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("status")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_status)
    sub.add_parser("check").set_defaults(fn=cmd_check)
    y = sub.add_parser("sync")
    y.add_argument("--write", action="store_true")
    y.set_defaults(fn=cmd_sync)
    args = ap.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
