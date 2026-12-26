#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.5 — Operator Genesis на РЕАЛЬНЫХ находках флота rtynbirf.

Вход: data/genesis-v04.json (85 репо, 13960 коммитов, ядро 48, 16 мостов, 12 дедуп-пар —
прошлыми скриптами посчитано и сверено). Выход: operator_genesis_run.json.

Ход тактов 𝔊:
  e_t          — находки анализатора как свидетельство;
  ΔO (v1..v4)  — категории history/core/bridges/dedup становятся версиями оператора (Budget 24);
  ΔO (v5)      — M в режиме panorama: отбор правил по ценности, композит влезает в лимит
                 (v0.4 тот же композит отвергла: 37>24);
  e_t (M)      — M добавляет 2 своих правила: метка-отпечаток находок + перекрёстный derive;
  ΔC = Ψ       — эмерджентность ИЗМЕРЯЕТСЯ: композит и каждый родитель реально исполняются;
  W            — свидетель v0.5 независимо перепроверяет новизну, журнал, траекторию точки.

stdlib only.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from dataclasses import asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from engine_v0_2 import GenesisCompiler, Budget, Rule, canonical, digest  # noqa: E402
from meta_operator import MetaOperator, detect_emergent  # noqa: E402
from witness_v05 import WitnessV05  # noqa: E402


def category_rules(f: dict) -> dict:
    """Категории находок -> правила категорий (+1 правило-способность на категорию)."""
    h, core = f["history"], f["core"]
    cats = {
        "history": (Rule("set", "history_total_commits", h["total_commits"]),
                    Rule("set", "history_still_shallow", h["still_shallow"]),
                    Rule("set", "passport_commit_delta",
                         f["passport_commit_check"]["delta_histogram"] if f.get("passport_commit_check") else None)),
        "core": (Rule("set", "core_members", core.get("members", [])),
                 Rule("derive", "core_size", "core_members")) if core else (),
        "bridges": tuple(Rule("set", f"bridge:{b['a']}~{b['b']}",
                              {"kind": b["kind"], "shared": b["shared_files"],
                               "content": b["content_files"], "older": b["older_by_first_commit"]})
                         for b in f["bridges"]),
        "dedup": tuple(Rule("set", f"dedup:{d['duplicate_candidate']}<-{d['source_candidate']}",
                            {"shared": d["shared_files"], "bytes": d["shared_bytes"]})
                       for d in f["dedup_plan"]),
    }
    return {k: v + (Rule("append_capability", "capabilities", f"review-{k}"),)
            for k, v in cats.items() if v}


def main(out: str = "operator_genesis_run.json") -> dict:
    findings = json.load(open(Path(__file__).parent / "data" / "genesis-v04.json", encoding="utf-8"))
    budget = Budget(max_rules=24)
    c = GenesisCompiler(budget=budget)
    init = {"identity": "PID1", "origin": ["forge-2026-11-28"], "history": [],
            "data": {}, "capabilities": []}
    c.load_state(init, "fleet control state")

    cats = category_rules(findings)
    rounds, version_of = [], {}
    for name, rules in cats.items():
        ok, why = c.propose(rules, [init], reason=f"category:{name}")
        rounds.append({"round": f"category:{name}", "rules": len(rules), "accepted": ok, "verdict": why})
        if ok:
            version_of[name] = c.operator.version
            c.apply({"source": f"forge:{name}"})

    # ---- такт метаоператора: panorama-композит, влезающий в Budget, + правила самого M
    m = MetaOperator(c)
    evidence_rules = {
        "meta-mark": (Rule("set", "genesis_panorama_mark", digest(findings)),),
    }
    tail_rules = (Rule("derive", "fleet_scale", "core_members"),
                  Rule("append_capability", "capabilities", "review-panorama"))
    # Ценность категории на правило: mark — сам метаоператор; v1=history и v2=core — компактны;
    # v4=dedup — 13 правил с байтами дублирования; v3=bridges — 17 карточек, но 12 из 16 «small-mixed».
    priority = {"meta-mark": 5.0, "v1": 4.0, "v2": 3.5, "v4": 3.0, "v3": 2.0}
    dO = m.compose_panorama(list(range(len(c.versions))), evidence_rules, tail_rules,
                            [init], priority)
    rounds.append({"round": "meta:panorama", "mode": dO["mode"], "picked": dO.get("picked"),
                   "dropped": dO.get("dropped"), "total_rules": dO.get("total_rules"),
                   "tail_rules": dO.get("tail_rules"), "accepted": dO["accepted"],
                   "verdict": dO["verdict"]})
    if dO["accepted"]:
        c.apply({"source": "forge:panorama"})

    # ---- Ψ: эмерджентность композита против каждого родителя по отдельности
    child_rules = c.versions[-1].rules
    parents = [c.versions[i].rules for i in range(len(c.versions) - 1)]
    dC = detect_emergent(child_rules, parents, [init])
    claim = {"emergent_keys": dC["emergent_keys"], "born_from_version": c.operator.version}

    # ---- W: независимая перепроверка
    w = WitnessV05("witness-v05/2026-11-28")
    novelty = w.verify_novelty(claim, child_rules, parents, [init])
    ledger = w.verify_compiler(c)

    try:
        run_commit = os.environ.get("GITHUB_SHA") or subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=Path(__file__).parent, text=True
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        run_commit = "UNKNOWN"

    result = {
        "schema": "GENESIS-OPERATOR-GENESIS-0.5",
        "producer_id": "run_operator_genesis.py",
        "commit": run_commit,
        "operator_versions": [asdict(version) for version in c.versions],
        "event_ledger": [asdict(event) for event in c.events],
        "control_cases": [init],
        "child_rules": [asdict(rule) for rule in child_rules],
        "parent_rules": [[asdict(rule) for rule in parent] for parent in parents],
        "emergence_claim": claim,
        "final_state": c.state,
        "final_state_sha256": digest(c.state),
        "final_operator_hash": c.operator.operator_hash,
        "input": {"findings_schema": findings.get("schema"), "repos": findings["history"]["repos"],
                  "total_commits": findings["history"]["total_commits"],
                  "core_size": findings["core"]["size"], "bridges": len(findings["bridges"]),
                  "dedup_pairs": len(findings["dedup_plan"])},
        "budget": budget.__dict__,
        "rounds": rounds,
        "versions": len(c.versions),
        "events": len(c.events),
        "capabilities": c.state["capabilities"],
        "data_keys": len(c.state["data"]),
        "psi": dC,
        "witness": {"novelty": novelty, "ledger": ledger},
        "ledger_valid": c.verify_ledger(),
        "genesis_panorama_mark": digest(findings),
    }
    Path(out).write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({
        "versions": result["versions"], "events": result["events"],
        "capabilities": result["capabilities"], "data_keys": result["data_keys"],
        "panorama_accepted": dO["accepted"], "total_rules": dO.get("total_rules"),
        "emergent_keys": dC["emergent_keys"],
        "witness_novelty": novelty["verdict"], "witness_ledger": ledger["verdict"],
        "ledger_valid": result["ledger_valid"], "out": out,
    }, ensure_ascii=False))
    return result


if __name__ == "__main__":
    o = sys.argv[1] if len(sys.argv) > 1 else "operator_genesis_run.json"
    main(o)
