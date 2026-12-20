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
  andon                 андо-доска TPS: цвета этапов, узкое место, heijunka
  metrics               flow/DORA-метрики по журналу событий
  lineage <ref>         происхождение операции/артефакта: входы, выходы, радиус
  replay                восстановление статусов из журнала событий (durable execution)
  kaizen                предложения непрерывного улучшения процесса
  pokayoke <id>         контентная проверка артефактов изделия до ворот
  intent <file.json>    v3: валидация контракта замысла (ТЗ §4.1)
  plan-intent <file>    v3: минимально-достаточный план по замыслу с объяснением
  dod                   v3: прогон 10 пунктов Definition of Done (ТЗ §7)
"""
from __future__ import annotations

import argparse
import json
import sys

from .core import Registry, DependencyEngine, StateMachine, IllegalTransition
from .planner import Planner, PROFILES
from .gates import GateEngine
from .orchestrator import Orchestrator
from .intents import intent_from_dict, validate, IntentValidationError
from .planning import IntentPlanner
from .dod import run_dod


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
    p_lin = sub.add_parser("lineage"); p_lin.add_argument("ref")
    p_pok = sub.add_parser("pokayoke"); p_pok.add_argument("product_id")
    sub.add_parser("verify")
    sub.add_parser("andon")
    sub.add_parser("metrics")
    sub.add_parser("replay")
    sub.add_parser("kaizen")
    p_intent = sub.add_parser("intent"); p_intent.add_argument("file")
    p_planint = sub.add_parser("plan-intent"); p_planint.add_argument("file")
    sub.add_parser("dod")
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

    if args.cmd == "andon":
        orch.tick()
        print(orch.andon.render())
        return 0

    if args.cmd == "metrics":
        orch.tick()
        print(json.dumps({"dora": orch.metrics.dora(),
                          "bottleneck": orch.metrics.bottleneck(),
                          "wip_over_limit": orch.metrics.over_limit_stages(),
                          "rework_hotspots": orch.metrics.rework_hotspots()},
                         ensure_ascii=False, indent=1))
        return 0

    if args.cmd == "lineage":
        ref = _resolve(reg, args.ref)
        lin = orch.lineage
        print(json.dumps({
            "op": ref,
            "upstream_inputs": lin.upstream(ref),
            "direct_consumers": lin.consumers_of(ref),
            "blast_radius": lin.blast_radius(ref),
            "produces": orch.reg.get(ref).outputs,
        }, ensure_ascii=False, indent=1))
        return 0

    if args.cmd == "replay":
        fresh = Registry()
        applied = orch.ledger.replay(fresh)
        diffs = orch.ledger.diff_against_world(fresh)
        print(f"REPLAY OK: применено {applied} событий из журнала (логические часы {orch.ledger.clock})")
        print(f"Дельта журнал↔реестр: {len(diffs)} операций")
        for d in diffs[:10]:
            print(f"  · {d['op']}: журнал {d['ledger']} ≠ реестр {d['registry']}")
        return 0

    if args.cmd == "kaizen":
        orch.tick()
        props = orch.kaizen.proposals()
        print(f"КАЙДЗЕН: {len(props)} предложений по фактам журнала")
        for p in props:
            print(f"  · [{p['kind']}] {p['target']}: {p['proposal'][:80]} → {p['owner']}")
        return 0

    if args.cmd == "pokayoke":
        pipe = orch.gates._load_pipeline()
        prod = pipe["products"].get(args.product_id)
        if not prod:
            raise SystemExit(f"Изделие {args.product_id} не найдено")
        res = orch.pokayoke.check_product({"product": args.product_id,
                                           "gates": prod["gates"]})
        print(json.dumps(res, ensure_ascii=False, indent=1)[:4000])
        return 0

    if args.cmd == "intent":
        data = json.loads(open(args.file, encoding="utf-8").read())
        try:
            intent = intent_from_dict(data)
        except IntentValidationError as e:
            print(f"REJECTED: {e}")
            return 1
        rep = validate(intent)
        print(json.dumps(rep, ensure_ascii=False, indent=1))
        return 0 if rep["verdict"] == "VALID" else 1

    if args.cmd == "plan-intent":
        data = json.loads(open(args.file, encoding="utf-8").read())
        intent = intent_from_dict(data)
        rep = validate(intent)
        if rep["verdict"] != "VALID":
            print(f"Замысел не исполняем: {rep['verdict']}")
            print(json.dumps(rep, ensure_ascii=False, indent=1))
            return 1
        planner = IntentPlanner(reg, deps, profile=args.profile)
        plan = planner.build(intent)
        print(plan.explain())
        print()
        for wno, wave in enumerate(plan.waves):
            print(f"  волна {wno}: {', '.join(wave)}")
        print()
        print(json.dumps(plan.to_dict(), ensure_ascii=False, indent=1)[:6000])
        return 0

    if args.cmd == "dod":
        rep = run_dod()
        print(f"DEFINITION OF DONE §7 — {rep['passed']}/{rep['total']} PASS")
        for c in rep["checks"]:
            mark = "PASS" if c["verdict"] == "PASS" else "FAIL"
            print(f"  [{mark}] {c['check'][:90]}")
        from .dod import REPORT_PATH
        print(f"Отчёт: {REPORT_PATH}")
        return 0 if rep["all_pass"] else 1

    return 2


if __name__ == "__main__":
    sys.exit(main())
