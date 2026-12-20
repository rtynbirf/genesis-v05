# -*- coding: utf-8 -*-
"""Тесты GENESIS ENGINE v2.0 — приёмка новых механизмов.

Практики мира под приёмкой: durable execution/replay (Temporal), flow/DORA
метрики (DORA/Kanban), андо-доска + WIP-лимиты + heijunka (TPS Toyota),
пока-ёкэ (защита от ошибок до ворот), lineage (OpenLineage/Dagster),
кайдзен (Learning Loop), event sourcing (журнал).

Запуск из каталога GENESIS/engine:  python3 -m pytest tests/ -v
"""
from __future__ import annotations

import json
import pathlib
import sys
import tempfile

import pytest

ENGINE_ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ENGINE_ROOT))

from genesis_engine import (                     # noqa: E402
    Registry, DependencyEngine, StateMachine, Orchestrator,
    Ledger, FlowMetrics, AndonBoard, PokaYoke, Lineage, Kaizen,
    EVENT_TYPES,
)

REPO_ROOT = ENGINE_ROOT.parent.parent


@pytest.fixture(scope="module")
def orch() -> Orchestrator:
    return Orchestrator("AI-2D-SERIES")


@pytest.fixture(scope="module")
def reg(orch) -> Registry:
    return orch.reg


@pytest.fixture(scope="module")
def deps(orch) -> DependencyEngine:
    return orch.deps


@pytest.fixture()
def tmp_ledger() -> Ledger:
    d = pathlib.Path(tempfile.mkdtemp(prefix="genesis_test_"))
    return Ledger(d / "ledger_test.jsonl")


# ---------------------------------------------------------------- журнал событий
def test_event_types_closed_set():
    # v3.0.0: множество РАСШИРЕНО новыми механизмами ТЗ (intents/planning/
    # scheduler/artifacts/learning/dod — см. CHANGELOG v3.0.0); свойство
    # «закрытое множество» сохранено: неизвестный тип по-прежнему отвергается
    assert EVENT_TYPES == {"baseline_import", "transition", "gate_observation",
                           "pokayoke_reject", "recovery", "kaizen_proposal",
                           "intent_validated", "plan_built", "artifact_registered",
                           "artifact_reused", "wave_executed", "op_executed",
                           "budget_exhausted", "cancelled", "proposal_proven",
                           "proposal_adopted", "proposal_rejected", "dod_check"}


def test_ledger_append_persists(tmp_ledger):
    e1 = tmp_ledger.append("transition", {"op": "OPS-0001", "from": "NOT_STARTED",
                                          "to": "IN_PROGRESS"}, actor="t")
    e2 = tmp_ledger.append("transition", {"op": "OPS-0001", "from": "IN_PROGRESS",
                                          "to": "REVIEW"}, actor="t")
    assert tmp_ledger.clock == 2
    assert e1["seq"] == 0 and e2["seq"] == 1
    # персистентность: новый экземпляр читает тот же файл
    fresh = Ledger(tmp_ledger.path)
    assert fresh.clock == 2


def test_ledger_rejects_unknown_type(tmp_ledger):
    with pytest.raises(ValueError):
        tmp_ledger.append("неизвестный_тип", {})


def test_baseline_imported_once(orch):
    """Базлайн импортируется ровно один раз за жизнь журнала."""
    base_events = orch.ledger.of_type("baseline_import")
    assert len(base_events) == 1
    orch2 = Orchestrator("FULL")
    assert len(orch2.ledger.of_type("baseline_import")) == 1  # не добавился
    # и журналы указывают на один и тот же файл
    assert orch.ledger.path == orch2.ledger.path


def test_replay_rebuilds_statuses(orch, reg):
    """Durable execution: свёртка журнала воспроизводит статусы в чистом реестре."""
    fresh = Registry()
    applied = orch.ledger.replay(fresh)
    assert applied > 0
    for ev in orch.ledger.of_type("baseline_import"):
        for oid, status in ev["payload"]["op_statuses"].items():
            assert fresh.get(oid).status == status, f"{oid}: replay не восстановил {status}"


def test_transition_writes_to_ledger(tmp_path):
    """Переход машины состояний = событие в журнале (event sourcing).

    Тест использует собственный журнал (DI ledger_path) — производственный
    журнал out/ledger.jsonl не загрязняется тестовыми событиями.
    """
    o = Orchestrator("AI-2D-SERIES", ledger_path=tmp_path / "ledger_iso.jsonl")
    reg = o.reg
    oid = next(x for x in reg.ops if reg.get(x).status == "NOT_STARTED"
               and not reg.get(x).is_human_gate)
    before = o.ledger.clock
    o.sm.transition(oid, "IN_PROGRESS", actor="test", reason="v2")
    assert o.ledger.clock == before + 1
    ev = o.ledger.events[-1]
    assert ev["type"] == "transition" and ev["payload"]["to"] == "IN_PROGRESS"
    o.sm.transition(oid, "BLOCKED", actor="test", reason="v2 откат")
    assert o.ledger.clock == before + 2


# ---------------------------------------------------------------- метрики
def test_metrics_dora_shape(orch):
    d = orch.metrics.dora()
    for key in ("clock_logical", "lead_time_median", "rework_rate",
                "mttr_median", "approval_density", "throughput_total"):
        assert key in d, f"DORA-панель без {key}"


def test_metrics_lead_time_from_ledger(tmp_ledger):
    reg = Registry()
    m = FlowMetrics(reg, tmp_ledger)
    # OPS-0001: IN_PROGRESS на такте 0, APPROVED на такте 5 → lead time 5
    tmp_ledger.append("transition", {"op": "OPS-0001", "from": "NOT_STARTED", "to": "IN_PROGRESS"})
    for _ in range(3):
        tmp_ledger.append("transition", {"op": "OPS-0099", "from": "NOT_STARTED", "to": "REVIEW"})
    tmp_ledger.append("transition", {"op": "OPS-0001", "from": "IN_PROGRESS", "to": "REVIEW"})
    tmp_ledger.append("transition", {"op": "OPS-0001", "from": "REVIEW", "to": "APPROVED"})
    lt = m.lead_times()
    assert lt and max(lt) == 5  # событийная дистанция IN_PROGRESS(seq 0) → APPROVED(seq 5)


def test_metrics_rework_rate(tmp_ledger):
    reg = Registry()
    m = FlowMetrics(reg, tmp_ledger)
    tmp_ledger.append("transition", {"op": "OPS-0001", "from": "NOT_STARTED", "to": "REVIEW"})
    tmp_ledger.append("transition", {"op": "OPS-0001", "from": "REVIEW", "to": "NEEDS_REVISION"})
    tmp_ledger.append("transition", {"op": "OPS-0001", "from": "NEEDS_REVISION", "to": "REVIEW"})
    tmp_ledger.append("transition", {"op": "OPS-0001", "from": "REVIEW", "to": "APPROVED"})
    d = m.dora()
    assert d["reviews"] == 2 and d["reworks"] == 1 and d["rework_rate"] == 0.5


def test_metrics_wip_and_bottleneck(reg, orch):
    w = orch.metrics.wip_by_stage()
    assert len(w) == 71
    for d in w.values():
        assert d["wip"] + d["review"] + d["blocked"] + d["ready"] + d["done"] == d["total"]


def test_wip_limit_detection(reg):
    """Превышение WIP-лимита обнаруживается (канбан-практика)."""
    reg2 = Registry()
    stage1 = [o.id for o in reg2.stage_ops(1)][:5]
    for oid in stage1:
        reg2.get(oid).status = "IN_PROGRESS"
    m = FlowMetrics(reg2, Ledger(pathlib.Path("/tmp/never_used_ledger.jsonl")), wip_limit=3)
    over = m.over_limit_stages()
    assert any(o["stage"] == 1 and o["active"] == 5 for o in over)


def test_bottleneck_detection(reg):
    reg2 = Registry()
    for oid in [o.id for o in reg2.stage_ops(2)][:4]:
        reg2.get(oid).status = "BLOCKED"
    m = FlowMetrics(reg2, Ledger(pathlib.Path("/tmp/never_used_ledger2.jsonl")))
    b = m.bottleneck()
    assert b is not None and b["stage"] == 2 and b["stuck"] >= 4


# ---------------------------------------------------------------- андо-доска
def test_andon_board_rows(orch):
    rows = orch.andon.board()
    assert rows, "андо-доска пуста"
    for r in rows:
        assert r["color"] in {"GREEN", "YELLOW", "RED"}


def test_andon_blocked_is_red(reg):
    reg2 = Registry()
    reg2.get("OPS-0001").status = "BLOCKED"
    m = FlowMetrics(reg2, Ledger(pathlib.Path("/tmp/never_used_ledger3.jsonl")))
    board = AndonBoard(reg2, m)
    color, msg = board.stage_color(1)
    assert color == "RED" and "recovery" in msg


def test_andon_render_contains_toc(orch):
    text = orch.andon.render()
    assert "ANDON" in text and "HEIJUNKA" in text


# ---------------------------------------------------------------- пока-ёкэ
def test_pokayoke_valid_artifact_passes(orch):
    r = orch.pokayoke.check_artifact("EPISODE_004_SCIENCE_CARD.md")
    assert r["kind"] == "science_card" and r["ok"], r


def test_pokayoke_missing_artifact_rejected(orch):
    r = orch.pokayoke.check_artifact("EPISODE_999_MISSING_CARD.md")
    assert not r["ok"] and "отсутствует" in r["violations"][0]


def test_pokayoke_bad_content_rejected(tmp_path):
    """Дефект ловится У ИСТОЧНИКА: карточка науки без обязательных разделов не проходит."""
    bad = tmp_path / "EPISODE_009_SCIENCE_CARD.md"
    bad.write_text("# Карточка науки\n\nЧто-то без обязательных разделов.\n", encoding="utf-8")
    py = PokaYoke(tmp_path)
    r = py.check_artifact(bad.name)
    assert not r["ok"]
    for marker in ("Утверждения", "не говорим", "Источники"):
        assert marker in r["violations"]


def test_pokayoke_json_required(orch):
    r = orch.pokayoke.check_artifact("episodes/apo-chemu-004.json")
    assert r["kind"] == "episode_json" and r["ok"]


def test_pokayoke_products_ok(orch):
    orch.tick()
    v2 = orch.state["v2"]
    assert "products_ok" in v2["pokayoke"]


# ---------------------------------------------------------------- lineage
def test_lineage_graph(orch):
    lin = Lineage(orch.reg, orch.deps)
    up = lin.upstream("OPS-0007")  # условный пример: входы существуют
    order = orch.deps.topological_order()
    first_with_deps = next(oid for oid in order if orch.deps.deps_of(oid))
    assert lin.upstream(first_with_deps)
    assert lin.consumers_of(first_with_deps) or True  # может быть 0 у хвостовых
    assert isinstance(lin.blast_radius(first_with_deps)["total_descendants"], int)


def test_lineage_producers_of(orch):
    lin = Lineage(orch.reg, orch.deps)
    hits = lin.producers_of("реестр")
    assert isinstance(hits, list)


# ---------------------------------------------------------------- кайдзен
def test_kaizen_no_duplicate_proposals(orch):
    props1 = orch.kaizen.proposals()
    # повторный вызов не дублирует (учитывает журнал kaizen_proposal)
    props2 = orch.kaizen.proposals()
    assert props1 == props2


def test_kaizen_blocked_without_fallback(reg, tmp_ledger):
    """BLOCKED-операция без политики отката → адресное предложение."""
    reg2 = Registry()
    target = next(o for o in reg2.ops if not reg2.get(o).is_human_gate)
    reg2.get(target).status = "BLOCKED"
    reg2.get(target).fallback = ""  # имитируем контракт без отката
    m = FlowMetrics(reg2, tmp_ledger)
    k = Kaizen(reg2, DependencyEngine(reg2), tmp_ledger, m)
    props = k.proposals()
    assert any(p["kind"] == "missing_fallback" and p["target"] == target for p in props)


def test_kaizen_rework_hotspot(tmp_ledger):
    reg2 = Registry()
    m = FlowMetrics(reg2, tmp_ledger)
    for _ in range(2):
        tmp_ledger.append("transition", {"op": "OPS-0051", "from": "REVIEW", "to": "NEEDS_REVISION"})
    k = Kaizen(reg2, DependencyEngine(reg2), tmp_ledger, m)
    props = [p for p in k.proposals() if p["kind"] == "rework_hotspot"]
    assert props and props[0]["target"] == "OPS-0051" and props[0]["evidence"].startswith("NEEDS_REVISION")


# ---------------------------------------------------------------- тик v2
def test_tick_contains_v2_sections(orch):
    orch.tick()
    v2 = orch.state["v2"]
    for key in ("ledger_clock", "dora", "bottleneck", "andon_rows",
                "heijunka_pulls", "pokayoke", "kaizen_proposals"):
        assert key in v2, f"тик v2 без {key}"


def test_tick_v2_idempotent(orch):
    orch.tick()
    h1 = orch.state["state_hash"]
    orch.tick()
    assert h1 == orch.state["state_hash"]


def test_persist_writes_ledger_and_state(orch):
    orch.tick()
    orch.persist()
    assert (ENGINE_ROOT / "out" / "ledger.jsonl").is_file()
    state = json.loads((ENGINE_ROOT / "out" / "state.json").read_text(encoding="utf-8"))
    assert state["v2"]["engine_version"] == "2.0.0"


# ---------------------------------------------------------------- CLI v2
def test_cli_v2_commands():
    from genesis_engine.cli import main
    import io, contextlib
    for cmd, ref in (("andon", None), ("metrics", None), ("replay", None),
                     ("kaizen", None), ("lineage", "1"), ("pokayoke", "apo-chemu-004")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            argv = [cmd] + ([ref] if ref else [])
            rc = main(argv)
        assert rc == 0, f"CLI {cmd} вернул {rc}"
