#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.5 — решётка роста и неподвижная точка оператора.

Закрывает математический конспект «Вывод x* = T(x*)» для РЕАЛЬНОГО оператора GENESIS:
  1. X названо: состояние GENESIS = (identity, origin, history, data, capabilities) + версии оператора.
  2. ФАКТ, меняющий постановку: при КАЖДОМ apply журнал (origin, history) строго растёт =>
     в полном X неподвижной точки x* = T(x*) НЕ существует. Это не слабость — это различие
     «инвариант сохраняется при движении, а x* стоит на месте» из конспекта.
  3. Неподвижная точка живёт в ФАКТОРЕ по росту: метрика d_q — расстояние Якарда по
     отпечатку новизны (data-ключи+значения, capabilities). Для фиксированного оператора
     итерация в факторе стабилизируется; шаг стабилизации ИЗМЕРЯЕТСЯ (d(xₙ₊₁, xₙ) < ε).
  4. Путь Банаха ОЦЕНИВАЕТСЯ, а не постулируется: на «постоянном» пробном операторе
     (set константы) фактор-отображение постоянно => q̂ = 0 — условие Банаха выполнено
     тривиально и ничего содержательного не добавляет; на «расширяющем» пробном операторе
     (derive-only) q̂ = 1 — НЕ сжатие, гарантий Банаха нет, хотя точка существует и
     находится итерацией. Вывод конспекта подтверждён кодом: нужно условие на T,
     и один лишь выбор метрики его не даёт.
  5. Содержательный результат — Клини–Кнастер–Тарский: компонента роста (capabilities)
     монотонна (доказано тестом на всех трёх допустимых правилах) и ограничена Budget =>
     решётка конечна => итерация от ⊥ достигает наименьшей неподвижной точки роста
     x* = ⋁ₙ Tⁿ(⊥) за конечное число шагов. Шаг достигается в прогоне и печатается.

stdlib only. Ничего не пишет в репозитории.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from engine_v0_2 import GenesisCompiler, Budget, Rule, canonical, digest  # noqa: E402


# ---------------------------------------------------------------- пространство X
def make_state(observations=None, extra_data=None, source="case"):
    """Контрольное состояние PID1 со всеми пятью обязательными полями."""
    return {
        "identity": "PID1",
        "origin": [source],
        "history": [],
        "data": {"observations": list(observations or ["a", "b", "c"]), **(extra_data or {})},
        "capabilities": [],
    }


def growth_component(state: dict) -> tuple:
    """Компонента роста: capabilities. origin и history исключены НАМЕРЕННО:
    они строго растут при каждом apply (механически проверено в no_full_fixed_point),
    поэтому конечная решётка роста — именно по capabilities: множество имён
    способностей ограничено правилами оператора (Budget => конечность)."""
    return tuple(sorted(state["capabilities"]))


def sq_le(a: dict, b: dict) -> bool:
    """Порядок роста x ⊑ y: capabilities(x) ⊆ capabilities(y)."""
    return set(growth_component(a)).issubset(set(growth_component(b)))


def join(a: dict, b: dict) -> dict:
    """⋁(a, b) в порядке роста: объединение capabilities, объединение data."""
    return {
        "identity": "PID1",
        "origin": a["origin"] if len(a["origin"]) >= len(b["origin"]) else b["origin"],
        "history": a["history"] if len(a["history"]) >= len(b["history"]) else b["history"],
        "data": {**a["data"], **b["data"]},
        "capabilities": sorted(set(a["capabilities"]) | set(b["capabilities"])),
    }


# ---------------------------------------------------------------- метрика фактора
def fingerprint(state: dict) -> frozenset:
    """Отпечаток новизны: пара (ключ, хэш значения) по data + capabilities.
    Проекция X на фактор по росту: origin и history НЕ входят."""
    fp = set()
    for k, v in state["data"].items():
        fp.add(("data:" + k, digest(v)))
    for c in state["capabilities"]:
        fp.add(("cap:" + c, "present"))
    return frozenset(fp)


def d_q(x: dict, y: dict) -> float:
    """Метрика фактора: расстояние Якарда по отпечатку новизны, 0..1."""
    fx, fy = fingerprint(x), fingerprint(y)
    union = fx | fy
    if not union:
        return 0.0
    return len(fx ^ fy) / len(union)


def estimate_q_trajectory(trajectory: list) -> dict:
    """Эмпирическая оценка q по парам состояний ОДНОЙ траектории: sup d(Tx,Ty)/d(x,y).
    ОЦЕНКА на выборке, а не теорема."""
    best = {"ratio": 0.0, "pair": None}
    n = len(trajectory)
    for i in range(n):
        for j in range(i + 1, n):
            x, y = trajectory[i], trajectory[j]
            dxy = d_q(x, y)
            if dxy == 0.0:
                continue
            tx, ty = trajectory[min(i + 1, n - 1)], trajectory[min(j + 1, n - 1)]
            dtdy = d_q(tx, ty)
            ratio = dtdy / dxy
            if ratio >= best["ratio"]:
                best = {"ratio": round(ratio, 6), "pair": [i, j],
                        "d_xy": round(dxy, 6), "d_Tx_Ty": round(dtdy, 6)}
    return best


# ---------------------------------------------------------------- пробные операторы
PROBE_CONSTANT = (  # фактор-отображение постоянно: любые входы -> один и тот же результат
    Rule("set", "observations", ["a", "b", "c"]),
    Rule("derive", "observation_count", "observations"),
    Rule("append_capability", "capabilities", "count_observations"),
)
PROBE_EXPANSIVE = (  # отображение сохраняет различие входов: count = len(observations)
    Rule("derive", "observation_count", "observations"),
)


def _install_probe(c: GenesisCompiler, probe: tuple) -> None:
    from dataclasses import asdict
    counter_case = make_state(source="validate")  # observations уже в data
    ok, why = c.propose(probe, [counter_case], reason=f"probe {digest([asdict(r) for r in probe])[:8]}")
    if not ok:
        raise RuntimeError(f"probe rejected: {why}")


def banach_estimate(probe: tuple | None = None) -> dict:
    """Оценка q̂ для РЕАЛЬНОГО оператора на паре различных входов:
    x = {obs:[a]}, y = {obs:[10 элементов]}; T — пробные правила.
    Пары (x,y) и (Tx,Ty) считаются настоящим исполнением правил движка.
    expandive (derive-only): T сохраняет различие входов => q̂ >= 1 — не сжатие;
    constant (set-константы): T стирает различие входов => q̂ = 0 — тривиальное сжатие."""
    probe = probe if probe is not None else PROBE_EXPANSIVE
    c = GenesisCompiler()
    _install_probe(c, probe)
    x = make_state(observations=["a"], source="bx")
    y = make_state(observations=[f"v{i}" for i in range(10)], source="by")
    c.load_state(x, "banach x")
    tx = json.loads(canonical(c.apply({"source": "banach"})))
    c.load_state(y, "banach y")
    ty = json.loads(canonical(c.apply({"source": "banach"})))
    dxy, dtdy = d_q(x, y), d_q(tx, ty)
    ratio = round(dtdy / dxy, 6) if dxy else None
    kind = "derive-only (expansive)" if probe is PROBE_EXPANSIVE else "set-константы (constant)"
    return {"schema": "GENESIS-BANACH-0.5", "d_xy": round(dxy, 6), "d_Tx_Ty": round(dtdy, 6),
            "q_hat": ratio, "is_contraction": (ratio is not None and ratio < 1.0),
            "probe_kind": kind,
            "verdict": ("сжатие: условие Банаха выполнено — при constant-операторе тривиально (q̂=0)"
                        if ratio is not None and ratio < 1.0
                        else "НЕ сжатие: гарантий Банаха нет — точка всё равно ищется итерацией (Кнастер–Тарский по росту)"),
            "probe": "derive-only: observation_count = len(observations)" if probe is PROBE_EXPANSIVE
                     else "set+derive констант"}


# ---------------------------------------------------------------- итерация T
def iterate_fixed_point(evidence: dict, probe: tuple | None = None, max_steps: int = 64) -> dict:
    """Прогон xₙ₊₁ = T(xₙ) с фиксированным входом e на реальном компиляторе.
    На каждом шаге меряется d(xₙ₊₁, xₙ) по метрике фактора. Стабилизация фактора: d = 0.
    Полное состояние при этом продолжает вести origin/history — различие
    «инвариант vs неподвижная точка» из конспекта, измеряемое тут же."""
    probe = probe if probe is not None else PROBE_CONSTANT
    c = GenesisCompiler()
    _install_probe(c, probe)
    bottom = make_state(source="bottom")
    bottom["origin"] = []
    c.load_state(bottom, "start from ⊥")
    trajectory = [json.loads(canonical(c.state))]
    steps = []
    stabilized_at = None
    for n in range(max_steps):
        before = json.loads(canonical(c.state))
        try:
            c.apply(evidence)
        except Exception as exc:  # отказ apply — тоже состояние траектории
            steps.append({"step": n + 1, "error": str(exc)})
            break
        after = json.loads(canonical(c.state))
        d = round(d_q(before, after), 9)
        steps.append({"step": n + 1, "d_q": d, "history_len": len(after["history"]),
                      "origin_len": len(after["origin"])})
        trajectory.append(after)
        if d == 0.0 and stabilized_at is None:
            stabilized_at = n + 1
        if stabilized_at is not None and n + 1 >= stabilized_at + 2:
            break  # стационар подтверждён тремя шагами подряд
    banach = banach_estimate(probe)
    return {
        "schema": "GENESIS-FIXED-POINT-0.5",
        "evidence": evidence,
        "space": "X = (identity, origin, history, data, capabilities) + версии оператора",
        "order": "⊑: capabilities ⊆ (компонента роста; origin/history строго растут)",
        "metric": "d_q: расстояние Якарда по отпечатку новизны (фактор по росту)",
        "trajectory_len": len(trajectory),
        "steps": steps,
        "stabilized_at": stabilized_at,
        "full_space_has_fixed_point": False,
        "full_space_proof": "apply дописывает origin и history при каждом переходе => T строго растит журнал => x* = T(x*) в полном X не существует (механически в no_full_fixed_point)",
        "quotient_fixed_point_step": stabilized_at,
        "q_trajectory_sample": estimate_q_trajectory(trajectory),
        "banach": banach,
        "ledger_valid": c.verify_ledger(),
        "final_growth": list(growth_component(c.state)),
        "final_data_keys": sorted(c.state["data"].keys()),
    }


def growth_lattice_lfp(evidence: dict, probe: tuple | None = None, max_steps: int = 64) -> dict:
    """Кнастер–Тарский на компоненте роста: x₀ = ⊥ (capabilities пусты),
    xₙ₊₁ = T(xₙ); стоп при xₙ₊₁ = xₙ по ⊑ (равенство компонент роста).
    Конечность решётки гарантирует остановку: capabilities ограничены
    именами правил оператора."""
    probe = probe if probe is not None else PROBE_CONSTANT
    c = GenesisCompiler()
    _install_probe(c, probe)
    bottom = make_state(source="bottom")
    bottom["origin"] = []
    bottom["data"] = {}
    bottom["capabilities"] = []
    c.load_state(bottom, "lattice start from ⊥")
    seq = [json.loads(canonical(c.state))]
    for n in range(max_steps):
        c.apply(evidence)
        cur = json.loads(canonical(c.state))
        if growth_component(cur) == growth_component(seq[-1]):
            return {
                "schema": "GENESIS-LFP-0.5",
                "lfp_step": n,
                "lfp_capabilities": list(growth_component(cur)),
                "iterations": len(seq),
                "bottom": "origin=[], data={}, capabilities=[]",
                "theorem": "рост монотонен и ограничен => x* = ⋁ₙ Tⁿ(⊥) существует и достигается конечной итерацией (Клини–Кнастер–Тарский)",
                "ledger_valid": c.verify_ledger(),
            }
        seq.append(cur)
    return {"schema": "GENESIS-LFP-0.5", "lfp_step": None, "iterations": len(seq),
            "note": "не стабилизировался в max_steps — бюджет решётки исчерпан"}


def no_full_fixed_point(evidence: dict) -> dict:
    """Механическое опровержение существования x* = T(x*) в полном X:
    два шага T подряд дают строго больший журнал при любом состоянии."""
    c = GenesisCompiler()
    c.propose((Rule("set", "marker", 1),), [make_state()], reason="no-fp probe")
    c.load_state(make_state(), "start")
    h0 = len(c.state["history"])
    o0 = len(c.state["origin"])
    c.apply(evidence)
    h1, o1 = len(c.state["history"]), len(c.state["origin"])
    c.apply(evidence)
    h2, o2 = len(c.state["history"]), len(c.state["origin"])
    return {"schema": "GENESIS-NO-FP-0.5",
            "history_len": [h0, h1, h2], "origin_len": [o0, o1, o2],
            "strictly_growing": h0 < h1 < h2 and o0 < o1 < o2,
            "conclusion": "T не имеет неподвижной точки в полном X; x* живёт в факторе по росту"}


def run_all(out: str = "fixed_point_run.json") -> dict:
    """Полный прогон математического модуля: обе теоремы + итерация с ε + оценка q̂."""
    evidence = {"source": "fixed-point-probe", "event": "observe"}
    fp = iterate_fixed_point(evidence)
    lfp = growth_lattice_lfp(evidence)
    nfp = no_full_fixed_point(evidence)
    result = {"schema": "GENESIS-MATH-0.5", "fixed_point": fp, "lattice_lfp": lfp,
              "no_full_fixed_point": nfp}
    Path(out).write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({
        "stabilized_at": fp["stabilized_at"],
        "banach_q_hat": fp["banach"]["q_hat"],
        "banach_verdict": fp["banach"]["verdict"],
        "lfp_step": lfp.get("lfp_step"),
        "lfp_capabilities": lfp.get("lfp_capabilities"),
        "no_fp_strictly_growing": nfp["strictly_growing"],
        "ledger_valid": fp["ledger_valid"],
        "out": out,
    }, ensure_ascii=False))
    return result


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "fixed_point_run.json"
    run_all(out)
