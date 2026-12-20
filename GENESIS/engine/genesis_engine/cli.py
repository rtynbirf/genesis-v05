# -*- coding: utf-8 -*-
"""GENESIS ENGINE — CLI работающего производственного цикла.

Команды:
  plan                  план цикла по профилю (71 этап, ворота, семьи)
  brief <OPS-id|N>      исполнительный бриф операции (OPS-0007 или номер 7)
  tick                  тик цикла: поверка ворот → очередь → брифы → состояние
  status                сводка состояния
  gate <G01|G0>         статус ворот (каталог/конвейер)
  product <id>          честная поверка изделия (PASS vs доказательства)
  recover <OPS-id>      план восстановления при отказе операции
  verify                самопроверка целостности состояния
"""
from __future__ import annotations

import argparse
import json
import sys

from .core import Registry, DependencyEngine, StateMachine, IllegalTransition
from .planner import Planner, PROFILES
from .gates import GateEngine
from .orchestrator import Orchestrator


def _resolve(reg: Registry, ref: str) -> str:
    ref = ref.strip().upper()
    if ref.startswith("OPS-"):
        return ref
    if ref.startswith("Э"):
        found = next((o.id for o in reg.ops.values() if o.hier.upper() == ref), None)
        if found:
            return found
    if ref.isdigit():
        found = reg.ops_by_no().get(int(ref))
        if found:
            return found
    raise SystemExit(f"Не найдена операция {ref!r}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="genesis-engine",
                                 description="GENESIS ENGINE — автомат производственного цикла")
    ap.add_argument("--profile", default="AI-2D-SERIES", choices=list(PROFILES))
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("plan")
    p_brief = sub.add_parser("brief"); p_brief.add_argument("ref")
    sub.add_parser("tick")
    sub.add_parser("status")
    p_gate = sub.add_parser("gate"); p_gate.add_argument("gate_id")
    p_prod = sub.add_parser("product"); p_prod.add_argument("product_id")
    p_rec = sub.add_parser("recover"); p_rec.add_argument("ref")
    sub.add_parser("verify")
    args = ap.parse_args(argv)

    orch = Orchestrator(args.profile)
    reg, deps = orch.reg, orch.deps

    if args.cmd == "plan":
        rows = orch.planner.plan_rows()
        print(f"ПРОФИЛЬ: {args.profile} — {orch.planner.p['title']}")
        print(f"{'Этап':>4} | {'Оп.':>4} | {'Ворота':<5} | Акт | Этап")
        print("-" * 100)
        for r in rows:
            print(f"{r.stage:>4} | {r.ops:>4} | {r.gate:<5} | {'+' if r.active else '·'} | {r.title[:70]}")
        active = [r for r in rows if r.active]
        print("-" * 100)
        print(f"Активных этапов: {len(active)}/{len(rows)} · операций в плане: {sum(r.ops for r in active)}")
        return 0

    if args.cmd == "brief":
        b = orch.full_brief(_resolve(reg, args.ref))
        print(json.dumps(b, ensure_ascii=False, indent=1))
        return 0

    if args.cmd == "tick":
        state = orch.tick()
        path = orch.persist()
        q = state["queue"]
        print(f"ТИК ЗАВЕРШЁН · профиль {state['profile']} · хэш {state['state_hash'][:16]}…")
        print(f"Конвейер: {json.dumps(state['pipeline_check']['products'], ensure_ascii=False)[:160]}")
        print(f"К исполнению: {q['executable_total']} · человек-ворота: {q['human_total']} · блокировки: {q['blocked_total']}")
        print(f"Состояние: {path}")
        for ref in q["next"][:6]:
            print(f"  → {ref['id']} ({ref['hier']}) этап {ref['stage']} → {ref['owner']} {ref['issue']}: {ref['text'][:80]}")
        return 0

    if args.cmd == "status":
        state = orch.tick()
        print(json.dumps(state["stats"], ensure_ascii=False, indent=1))
        print(json.dumps(state["pipeline_check"], ensure_ascii=False, indent=1))
        return 0

    if args.cmd == "gate":
        gid = args.gate_id.upper()
        if gid in reg.catalog_gates:
            print(json.dumps(orch.gates.catalog_gate_status(gid), ensure_ascii=False, indent=1))
        else:
            rep = orch.gates.verify_all()
            match = [p for p in rep["products"]
                     if any(c["gate"] == gid for c in p["gates"])]
            print(json.dumps(match, ensure_ascii=False, indent=1)[:4000])
        return 0

    if args.cmd == "product":
        print(json.dumps(orch.gates.verify_product(args.product_id), ensure_ascii=False, indent=1))
        return 0

    if args.cmd == "recover":
        op_id = _resolve(reg, args.ref)
        print(json.dumps(orch.gates.recovery_plan(op_id, "ручной запрос CLI"), ensure_ascii=False, indent=1))
        return 0

    if args.cmd == "verify":
        order = deps.topological_order()
        assert len(order) == len(reg.ops), "топосортировка покрыла не все операции"
        state = orch.tick()
        h1 = state["state_hash"]
        state2 = orch.tick()
        assert h1 == state2["state_hash"], "тик не идемпотентен"
        print(f"OK: топопорядок {len(order)} операций без циклов; тик идемпотентен (хэш {h1[:16]}…)")
        return 0

    return 2


if __name__ == "__main__":
    sys.exit(main())
