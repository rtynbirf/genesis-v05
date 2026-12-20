# -*- coding: utf-8 -*-
"""GENESIS ENGINE — оркестратор: тик производственного цикла.

Механизм 4 (Orchestrator): один тик = поверка ворот по доказательствам →
пересчёт готовности → генерация исполнительных брифов → фиксация состояния.
Детерминирован и идемпотентен: те же входы дают то же состояние.

Механизм 6 (Artifact Registry): манифест SHA-256 всех артефактов тика.
Механизм 10 (Knowledge Engine): живые решения (реестр РШ) подшиваются в состояние.
"""
from __future__ import annotations

import hashlib
import json
import pathlib

from .core import Registry, DependencyEngine, StateMachine, REPO_ROOT, ENGINE_ROOT
from .planner import Planner, FAMILY_TO_WP, WP_ISSUES
from .gates import GateEngine
from .events import Ledger, LEDGER_PATH
from .metrics import FlowMetrics
from .andon import AndonBoard
from .pokayoke import PokaYoke, Lineage
from .kaizen import Kaizen
from .product_gate_bridge import ProductGateBridge

OUT_DIR = ENGINE_ROOT / "out"
DECISIONS_LOG = REPO_ROOT / "GENESIS" / "production" / "apo-chemu" / "DECISIONS_LOG.md"

BRIEF_LIMIT = 12


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class Orchestrator:
    def __init__(self, profile: str = "AI-2D-SERIES", ledger_path=None):
        self.profile = profile
        self.reg = Registry()
        self.deps = DependencyEngine(self.reg)
        self.ledger = Ledger(ledger_path if ledger_path is not None else LEDGER_PATH)
        self.sm = StateMachine(self.reg, ledger=self.ledger)
        self.planner = Planner(self.reg, self.deps, profile)
        self.gates = GateEngine(self.reg, self.deps)
        self.pokayoke = PokaYoke()
        self.lineage = Lineage(self.reg, self.deps)
        self._ensure_baseline()
        self.metrics = FlowMetrics(self.reg, self.ledger)
        self.andon = AndonBoard(self.reg, self.metrics)
        self.kaizen = Kaizen(self.reg, self.deps, self.ledger, self.metrics)
        self.product_gate_bridge = ProductGateBridge(self.reg, self.gates)
        self.journal: list[dict] = []

    # ------------------------------------------------------------ базлайн мира
    def _ensure_baseline(self) -> None:
        """Импорт наблюдаемого мира — один раз при пустом журнале (честный
        базлайн: статус НЕ выдумывается, берётся из реестра-дорожки)."""
        if self.ledger.events:
            return
        statuses = {oid: op.status for oid, op in self.reg.ops.items()
                    if op.status != "NOT_STARTED"}
        self.ledger.append(
            "baseline_import",
            {"op_statuses": statuses, "op_count": len(statuses),
             "source": "full_cycle_registry_1585.json"},
            actor="engine-adoption",
            reason="усыновление движком текущего мира; дальнейшие изменения — только событиями",
        )

    # ------------------------------------------------------------ бриф
    def full_brief(self, op_id: str) -> dict:
        op = self.reg.get(op_id)
        wp = FAMILY_TO_WP.get(op.family, "INT")
        deps = [self.reg.get(d).id for d in self.deps.deps_of(op_id)]
        missing = [d for d in deps if self.reg.get(d).status not in {"APPROVED", "LOCKED"}]
        return {
            "id": op.id,
            "no": op.global_no,
            "hier": op.hier,
            "stage": op.stage,
            "stage_title": op.stage_title,
            "text": op.op_text,
            "family": op.family,
            "mode": op.mode,
            "owner_wp": wp,
            "owner_issue": WP_ISSUES.get(wp, "#178"),
            "agent_role": op.agent_role,
            "human_gate": op.is_human_gate,
            "status_now": op.status,
            "ready": self.deps.is_ready(op_id),
            "trigger": op.trigger,
            "depends_on": deps,
            "missing_deps": missing,
            "steps": op.steps,
            "tools": op.tools,
            "exit_gate": {
                "criterion": op.gate.get("criterion"),
                "evidence": op.evidence,
            },
            "outputs": op.outputs,
            "fallback": op.fallback,
            "catalog_gate": op.gate_ref,
            "profile": self.profile,
        }

    # ------------------------------------------------------------ тик
    def tick(self) -> dict:
        bridge_report = self.product_gate_bridge.inspect_all()
        bridge_bytes = json.dumps(bridge_report, ensure_ascii=False, sort_keys=True).encode("utf-8")
        bridge_sha256 = sha256_bytes(bridge_bytes)
        previous_observations = self.ledger.of_type("gate_observation")
        previous_sha256 = next(
            (event["payload"].get("snapshot_sha256")
             for event in reversed(previous_observations)
             if event["payload"].get("snapshot_sha256")),
            None,
        )
        if previous_sha256 != bridge_sha256:
            self.ledger.append(
                "gate_observation",
                {"snapshot_sha256": bridge_sha256,
                 "products": [{"product": p["product"],
                               "accepted_gate_count": p["accepted_gate_count"],
                               "aligned_gate_count": p["aligned_gate_count"],
                               "ready_for_next_gate": p["ready_for_next_gate"]}
                              for p in bridge_report["products"]]},
                actor="genesis-int",
                reason="наблюдение согласованности продуктовых ворот G0-G7 и операций 1585",
            )
        pipeline_report = self.gates.verify_all()
        queue = self.planner.queue(limit=BRIEF_LIMIT)
        pipe = self.gates._load_pipeline()
        poka = [
            self.pokayoke.check_product({
                "product": pid,
                "title": prod.get("title", ""),
                "gates": prod["gates"],
            })
            for pid, prod in pipe["products"].items()
        ]
        andon_rows = self.andon.board()
        kaizen_proposals = self.kaizen.proposals()
        dora = self.metrics.dora()
        briefs = [self.full_brief(b["id"]) for b in queue["executable"]]
        human_briefs = [self.full_brief(b["id"]) for b in queue["human_gates"]]
        knowledge = self.knowledge_summary()
        state = {
            "schema": "genesis-engine-state",
            "engine_version": "2.1.0",
            "profile": self.profile,
            "rules": self.reg.rules,
            "stats": self.reg.stats(),
            "product_gate_bridge": bridge_report,
            "pipeline_check": {
                "version": pipeline_report["pipeline_version"],
                "products": [
                    {k: v for k, v in p.items() if k != "gates"}
                    for p in pipeline_report["products"]
                ],
            },
            "queue": {
                "executable_total": queue["executable_total"],
                "human_total": queue["human_total"],
                "blocked_total": queue["blocked_total"],
                "next": queue["executable"],
                "human_gates": queue["human_gates"],
            },
            "briefs": briefs,
            "human_gate_briefs": human_briefs,
            "knowledge": knowledge,
            "v2": {
                "engine_version": "2.1.0",
                "ledger_clock": self.ledger.clock,
                "ledger_path": str(self.ledger.path.relative_to(REPO_ROOT)),
                "dora": dora,
                "bottleneck": self.metrics.bottleneck(),
                "wip_over_limit": self.metrics.over_limit_stages(),
                "andon_rows": andon_rows,
                "heijunka_pulls": self.andon.pulls_by_family(),
                "pokayoke": {"products_ok": all(p["ok"] for p in poka),
                             "rejected_total": sum(len(p["rejected"]) for p in poka),
                             "per_product": [{"product": p["product"], "ok": p["ok"],
                                              "rejected": p["rejected"]} for p in poka]},
                "kaizen_proposals": kaizen_proposals,
            },
            "journal": self.journal,
        }
        state["state_hash"] = sha256_bytes(
            json.dumps(state, ensure_ascii=False, sort_keys=True).encode("utf-8")
        )
        self.state = state
        return state

    # ------------------------------------------------------------ знания
    def knowledge_summary(self) -> dict:
        k: dict = {"decisions_log": str(DECISIONS_LOG.relative_to(REPO_ROOT))}
        if DECISIONS_LOG.is_file():
            text = DECISIONS_LOG.read_text(encoding="utf-8")
            k["decision_records"] = sum(1 for ln in text.splitlines() if "| РШ-" in ln or ln.strip().startswith("### РШ-") or "| **РШ-" in ln)
            k["bytes"] = len(text.encode("utf-8"))
        return k

    # ------------------------------------------------------------ артефакты
    def artifact_manifest(self, state: dict) -> dict:
        files = [
            ENGINE_ROOT / "data" / "algorithms_1585.json",
            OUT_DIR / "state.json",
            OUT_DIR / "next_briefs.md",
        ]
        entries = {}
        for f in files:
            if f.is_file():
                entries[str(f.relative_to(REPO_ROOT))] = {
                    "bytes": f.stat().st_size,
                    "sha256": sha256_bytes(f.read_bytes()),
                }
        return {
            "schema": "genesis-artifact-registry",
            "tick_state_hash": state.get("state_hash"),
            "artifacts": entries,
        }

    # ------------------------------------------------------------ запись
    def persist(self) -> pathlib.Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        state = self.state
        state_path = OUT_DIR / "state.json"
        state_path.write_text(
            json.dumps(state, ensure_ascii=False, indent=1, sort_keys=True),
            encoding="utf-8",
        )
        (OUT_DIR / "next_briefs.md").write_text(self.render_briefs_md(), encoding="utf-8")
        manifest = self.artifact_manifest(state)
        # хэш state.json вычисляем уже после записи — самоподпись артефакта
        manifest["artifacts"][str(state_path.relative_to(REPO_ROOT))] = {
            "bytes": state_path.stat().st_size,
            "sha256": sha256_bytes(state_path.read_bytes()),
        }
        (OUT_DIR / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=1, sort_keys=True),
            encoding="utf-8",
        )
        return state_path

    def render_briefs_md(self) -> str:
        s = self.state
        lines = [
            "# GENESIS ENGINE — исполнительные брифы тика",
            "",
            f"Профиль: {s['profile']} · хэш состояния: `{s['state_hash'][:16]}…`",
            f"Журнал событий: логические часы {s['v2']['ledger_clock']}",
            "",
            f"- К исполнению (машина): **{s['queue']['executable_total']}**",
            f"- Человеческие ворота: **{s['queue']['human_total']}**",
            f"- Блокировки: **{s['queue']['blocked_total']}**",
            f"- Пока-ёкэ (контентная проверка артефактов): "
            f"{'OK' if s['v2']['pokayoke']['products_ok'] else 'ОТКАЗ — см. состояние'}",
            "",
            "## Андо-доска (TPS)",
            "",
            "```",
            self.andon.render(),
            "```",
            "",
            "## Следующие к исполнению",
            "",
        ]
        for b in s["briefs"]:
            lines += self._brief_lines(b)
        lines += ["", "## Человеческие ворота (машина не подписывает)", ""]
        for b in s["human_gate_briefs"]:
            lines += self._brief_lines(b)
        return "\n".join(lines) + "\n"

    @staticmethod
    def _brief_lines(b: dict) -> list[str]:
        out = [
            f"### {b['id']} ({b['hier']}, этап {b['stage']}) → {b['owner_wp']} {b['owner_issue']}",
            "",
            b["text"],
            "",
            f"- Статус: {b['status_now']} · READY: {b['ready']} · семья: {b['family']}"
            + (" · **ЧЕЛОВЕЧЕСКИЕ ВОРОТА**" if b["human_gate"] else ""),
            f"- Агент: {b['agent_role']}",
            f"- Зависимости: {', '.join(b['depends_on']) or '—'}"
            + (f" · недостающие: {', '.join(b['missing_deps'])}" if b["missing_deps"] else ""),
        ]
        for st in b["steps"][:6]:
            out.append(f"  - Шаг {st['no']}: {st['action']} [{st.get('tool', '')}]")
        if len(b["steps"]) > 6:
            out.append(f"  - … всего шагов: {len(b['steps'])}")
        out += [f"- Выход: {', '.join(b['outputs']) or '—'}",
                f"- Критерий выхода: {b['exit_gate']['criterion'] or '—'}",
                f"- Откат: {b['fallback'] or '—'}", ""]
        return out
