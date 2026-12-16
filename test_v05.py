#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Тесты GENESIS v0.5. stdlib unittest. Каждая теорема — механическая проверка.

Запуск: python test_v05.py  (или python -m unittest -v test_v05)
"""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from engine_v0_2 import GenesisCompiler, Budget, Rule, canonical, digest
from lattice import (make_state, sq_le, growth_component, d_q, fingerprint,
                     iterate_fixed_point, growth_lattice_lfp, no_full_fixed_point, banach_estimate)
from meta_operator import MetaOperator, detect_emergent, try_reach_static, Capability, contract_hash, meta_round
from reconcile import reconcile, reconcile_into, verify_reconciliation
from witness_v05 import WitnessV05, verify_ledger_independent, witness_reach_static
from run_operator_genesis import category_rules, main as run_real


EMPTY = {"identity": "PID1", "origin": ["case-A"], "history": [], "data": {}, "capabilities": []}
WITH_OBS = {"identity": "PID1", "origin": ["case-A"], "history": [],
            "data": {"observations": ["x"]}, "capabilities": []}


class TestLattice(unittest.TestCase):
    """Решётка роста, монотонность, Кнастер–Тарский, отсутствие x* в полном X."""

    def test_01_growth_order_is_partial(self):
        a, b = make_state(), make_state(extra_data={"k": 1})
        self.assertTrue(sq_le(a, b))          # b вырос по data, рост совпадает
        self.assertTrue(sq_le(a, a))          # рефлексивность

    def test_02_all_three_ops_are_monotone_on_growth(self):
        """x ⊑ y => T(x) ⊑ T(y) для set / derive / append_capability."""
        ops = {
            "set": (Rule("set", "observations", ["a", "b", "c"]),),
            "derive": (Rule("derive", "observation_count", "observations"),),
            "append_capability": (Rule("append_capability", "capabilities", "count"),),
        }
        for name, rules in ops.items():
            c = GenesisCompiler()
            c.propose(rules, [make_state()], reason=f"monotone:{name}")
            c.load_state(make_state(source="bottom"), "x")
            x_before = json.loads(canonical(c.state))
            c.apply({"source": "e"})
            tx = json.loads(canonical(c.state))
            c.load_state(make_state(extra_data={"seed": 1}, source="bottom"), "y")
            y_before = json.loads(canonical(c.state))
            c.apply({"source": "e"})
            ty = json.loads(canonical(c.state))
            self.assertTrue(sq_le(x_before, y_before), f"{name}: предпосылка x ⊑ y")
            self.assertTrue(sq_le(tx, ty), f"{name}: монотонность нарушена")

    def test_03_full_space_has_no_fixed_point(self):
        r = no_full_fixed_point({"source": "probe"})
        self.assertTrue(r["strictly_growing"])
        self.assertEqual(r["history_len"], [0, 1, 2])  # load_state не пишет в журнал состояния

    def test_04_lfp_reached_and_is_fixed_point(self):
        r = growth_lattice_lfp({"source": "lattice-probe"})
        self.assertIsNotNone(r["lfp_step"])
        self.assertIn("count_observations", r["lfp_capabilities"])
        self.assertLessEqual(r["lfp_step"], 3)

    def test_05_iteration_stabilizes_in_quotient(self):
        r = iterate_fixed_point({"source": "fp-probe"})
        self.assertIsNotNone(r["stabilized_at"], "фактор должен стабилизироваться")
        self.assertTrue(r["ledger_valid"])
        tail_zero = all(s.get("d_q") == 0.0 for s in r["steps"] if s.get("step", 0) > r["stabilized_at"])
        self.assertTrue(tail_zero, "после стабилизации d_q обязан быть 0")

    def test_06_banach_honestly_not_contraction_for_expansive_probe(self):
        """Путь Банаха честно оценён: derive-only оператор сохраняет различия => q̂ >= 1,
        гарантий Банаха нет; фиксированная точка при этом всё равно существует (test_04/05)."""
        from lattice import PROBE_EXPANSIVE
        r = iterate_fixed_point({"source": "q-probe"}, probe=PROBE_EXPANSIVE)
        q = r["banach"]
        self.assertFalse(q["is_contraction"])
        self.assertGreaterEqual(q["q_hat"], 1.0, f"T оказался сжатием: {q}")

    def test_06b_constant_probe_has_zero_q(self):
        """set-константы => фактор-отображение постоянно => q̂ = 0 (Банах тривиален)."""
        r = iterate_fixed_point({"source": "q-probe-const"})
        self.assertEqual(r["banach"]["q_hat"], 0.0)
        self.assertTrue(r["banach"]["is_contraction"])

    def test_07_dq_is_metric_like(self):
        a, b = make_state(), make_state(extra_data={"k": 2})
        self.assertEqual(d_q(a, a), 0.0)
        self.assertEqual(d_q(a, b), d_q(b, a))
        self.assertTrue(0.0 <= d_q(a, b) <= 1.0)

    def test_08_fingerprint_excludes_growth(self):
        """Фактор по росту: одинаковое data+capabilities => d_q = 0, даже если origin различен."""
        x = make_state(source="one")
        y = make_state(source="another")
        y["origin"] = ["another", "longer", "origin"]
        self.assertEqual(d_q(x, y), 0.0)


class TestMetaOperator(unittest.TestCase):
    """M: порождение операторов; Ψ: типизированные и эмерджентные способности."""

    def test_09_pure_composition_is_emergent(self):
        """producer+counter: композит считает там, где счётчик один падает."""
        producer = (Rule("set", "observations", ["a", "b", "c"]),)
        counter = (Rule("derive", "observation_count", "observations"),)
        child = producer + counter
        r = detect_emergent(child, [producer, counter], [EMPTY])
        self.assertEqual(r["emergent_keys"], ["observation_count"])
        self.assertEqual(r["parent_keys"], [["observations"], []])  # счётчик один: пусто

    def test_10_no_emergent_when_parents_cover_child(self):
        r = detect_emergent((Rule("set", "k", 1),), [(Rule("set", "k", 1),)], [EMPTY])
        self.assertFalse(r["emergent"])

    def test_11_meta_round_accepts_and_registers(self):
        c = GenesisCompiler()
        c.load_state(dict(EMPTY), "meta test")
        ok1, _ = c.propose((Rule("set", "observations", ["a", "b"]),), [dict(EMPTY)], "v1")
        ok2, _ = c.propose((Rule("derive", "observation_count", "observations"),), [dict(WITH_OBS)], "v2")
        self.assertTrue(ok1 and ok2)
        r = meta_round(c, {"extra": (Rule("set", "genesis_stage", "composed"),)}, [dict(EMPTY)])
        self.assertTrue(r["delta_O"]["accepted"])
        self.assertIn("observation_count", r["delta_C"]["emergent_keys"])
        self.assertTrue(r["ledger_valid"])
        self.assertTrue(r["capabilities_registered"])

    def test_12_typed_capability_has_contract_hash(self):
        cap1 = Capability("derive:x", "derive", contract_hash(EMPTY, ["k"]), 1, 0, {}).__dict__
        cap2 = Capability("derive:x", "derive", contract_hash(WITH_OBS, ["k"]), 1, 0, {}).__dict__
        self.assertNotEqual(cap1["contract_sha256"], cap2["contract_sha256"],
                            "контракт обязан зависеть от контрольного случая")
        self.assertEqual(len(cap1["contract_sha256"]), 64)

    def test_13_meta_rejects_over_budget_with_event(self):
        c = GenesisCompiler(budget=Budget(max_rules=2))
        c.load_state(dict(EMPTY), "budget test")
        big = tuple(Rule("set", f"k{i}", i) for i in range(5))
        ok, why = c.propose(big, [dict(EMPTY)], "too big")
        self.assertFalse(ok)
        self.assertIn("max_rules", why)
        kinds = [e.kind for e in c.events]
        self.assertIn("OPERATOR_CHANGE_REJECTED", kinds)
        self.assertTrue(c.verify_ledger())

    def test_14_panorama_keeps_whole_categories_when_fit(self):
        c = GenesisCompiler(budget=Budget(max_rules=24))
        c.load_state(dict(EMPTY), "panorama test")
        m = MetaOperator(c)
        cats = {"a": [Rule("set", f"a{i}", i) for i in range(5)],
                "b": [Rule("set", f"b{i}", i) for i in range(5)]}
        dO = m.compose_panorama([], cats, (), [dict(EMPTY)], {"a": 2.0, "b": 1.0})
        self.assertTrue(dO["accepted"])
        self.assertEqual(dO["total_rules"], 10)
        self.assertEqual(dO["dropped"], [])

    def test_15_panorama_drops_whole_category_without_truncation(self):
        c = GenesisCompiler(budget=Budget(max_rules=24))
        c.load_state(dict(EMPTY), "panorama trunc")
        m = MetaOperator(c)
        cats = {"a": [Rule("set", f"a{i}", i) for i in range(15)],
                "b": [Rule("set", f"b{i}", i) for i in range(15)]}
        dO = m.compose_panorama([], cats, (), [dict(EMPTY)], {"a": 1.0, "b": 2.0})
        self.assertEqual(dO["total_rules"], 15)
        self.assertEqual([p["category"] for p in dO["picked"]], ["b"])
        self.assertEqual([d["category"] for d in dO["dropped"]], ["a"])
        self.assertTrue(dO["accepted"])


class TestReconcile(unittest.TestCase):
    """Сведение ветвей без потери происхождения."""

    def _branches(self):
        base = {"identity": "PID1", "origin": ["root"], "history": [],
                "data": {"observations": ["a", "b"]}, "capabilities": []}
        ca = GenesisCompiler()
        ca.load_state(json.loads(canonical(base)), "branch A")
        ca.propose((Rule("set", "stage", "A"),
                    Rule("append_capability", "capabilities", "review-A")), [base], "A")
        ca.apply({"source": "A-worker"})
        cb = GenesisCompiler()
        cb.load_state(json.loads(canonical(base)), "branch B")
        cb.propose((Rule("set", "stage", "B"),
                    Rule("append_capability", "capabilities", "review-B")), [base], "B")
        cb.apply({"source": "B-worker"})
        return ca, cb, base

    def test_16_carrier_prefix_and_provenance_hash(self):
        ca, cb, base = self._branches()
        carrier, account = json.loads(canonical(ca.state)), json.loads(canonical(cb.state))
        r = reconcile_into(ca, carrier, account)
        self.assertTrue(r["ok"])
        merged = json.loads(canonical(ca.state))
        self.assertEqual(merged["history"][:len(carrier["history"])], carrier["history"])
        self.assertEqual(r["provenance"]["branch_account_journal_sha256"], digest(account["history"]))
        self.assertTrue(r["ledger_valid"])

    def test_17_conflicts_recorded_not_resolved(self):
        ca, cb, base = self._branches()
        carrier, account = json.loads(canonical(ca.state)), json.loads(canonical(cb.state))
        r = reconcile(carrier, account)
        conflicts = [x for x in r["R_ij"] if x["kind"] == "data-conflict"]
        self.assertTrue(conflicts, "stage=A против stage=B обязан быть конфликтом")
        self.assertFalse(conflicts[0]["resolved"])
        self.assertEqual(conflicts[0]["carrier_value"], "A")
        self.assertEqual(conflicts[0]["account_value"], "B")

    def test_18_identity_mismatch_refused(self):
        a = dict(EMPTY, identity="OTHER")
        r = reconcile(dict(EMPTY), a)
        self.assertFalse(r["ok"])
        self.assertIn("identity", r["reason"])

    def test_19_witness_confirms_reconciliation(self):
        ca, cb, base = self._branches()
        carrier, account = json.loads(canonical(ca.state)), json.loads(canonical(cb.state))
        r = reconcile_into(ca, carrier, account)
        merged = json.loads(canonical(ca.state))
        prov = dict(r["provenance"]); prov["R_ij"] = r["R_ij"]
        w = WitnessV05().verify_reconciliation(merged, carrier, account, prov)
        self.assertEqual(w["verdict"], "CONFIRMED")
        self.assertTrue(w["checks"]["all_pass"])


class TestWitness(unittest.TestCase):
    """Независимый свидетель: ловит подделку новизны и подмену траектории."""

    def _setup(self):
        child = (Rule("set", "observations", ["a", "b", "c"]),
                 Rule("derive", "observation_count", "observations"))
        parents = [(Rule("set", "observations", ["a", "b", "c"]),),
                   (Rule("derive", "observation_count", "observations"),)]
        return child, parents

    def test_26_witness_interpreter_is_independent_of_meta_operator(self):
        from unittest.mock import patch
        child, parents = self._setup()
        with patch("meta_operator.try_reach_static", side_effect=AssertionError("shared interpreter called")):
            result = WitnessV05().verify_novelty(
                {"emergent_keys": ["observation_count"]}, child, parents, [dict(EMPTY)])
        self.assertEqual(result["verdict"], "CONFIRMED")

    def test_27_witness_interpreter_matches_rule_contract_edges(self):
        rules = (Rule("set", "observations", ["a", "b"]),
                 Rule("derive", "observation_count", "observations"),
                 Rule("append_capability", "capabilities", "count"))
        self.assertEqual(witness_reach_static(rules, dict(EMPTY)),
                         ["observation_count", "observations"])
        self.assertIsNone(witness_reach_static((Rule("derive", "n", "missing"),), dict(EMPTY)))
        self.assertIsNone(witness_reach_static((Rule("set", "identity", "forged"),), dict(EMPTY)))
        self.assertIsNone(witness_reach_static((Rule("append_capability", "wrong", "x"),), dict(EMPTY)))

    def test_20_fake_novelty_refuted(self):
        child, parents = self._setup()
        r = WitnessV05().verify_novelty({"emergent_keys": ["observations"]}, child, parents, [dict(EMPTY)])
        self.assertEqual(r["verdict"], "REFUTED")

    def test_21_true_novelty_confirmed(self):
        child, parents = self._setup()
        r = WitnessV05().verify_novelty({"emergent_keys": ["observation_count"]}, child, parents, [dict(EMPTY)])
        self.assertEqual(r["verdict"], "CONFIRMED")

    def test_22_unreachable_claim_invalid(self):
        child, parents = self._setup()
        r = WitnessV05().verify_novelty({"emergent_keys": ["never_seen"]}, child, parents, [dict(EMPTY)])
        self.assertEqual(r["verdict"], "INVALID")

    def test_23_ledger_tampering_caught(self):
        c = GenesisCompiler()
        c.propose((Rule("set", "k", 1),), [dict(EMPTY)], "t")
        c.apply({"source": "probe"})
        self.assertTrue(verify_ledger_independent(c.events))
        tampered = list(c.events)
        idx = next(i for i, e in enumerate(tampered) if e.kind == "STATE_TRANSFORMED")
        tampered[idx].payload["input"]["source"] = "forged"
        self.assertFalse(verify_ledger_independent(tampered))

    def test_24_fixed_point_trajectory_verified(self):
        run = iterate_fixed_point({"source": "w-fp"})
        w = WitnessV05().verify_fixed_point(run)
        self.assertEqual(w["verdict"], "CONFIRMED")

    def test_25_tampered_trajectory_refuted(self):
        run = iterate_fixed_point({"source": "w-fp2"})
        run["steps"][-1]["d_q"] = 0.5
        w = WitnessV05().verify_fixed_point(run)
        self.assertEqual(w["verdict"], "REFUTED")


class TestRealFleet(unittest.TestCase):
    """Operator Genesis на реальных находках флота (data/genesis-v04.json)."""

    @classmethod
    def setUpClass(cls):
        cls.real = run_real(out=str(Path(__file__).parent / "operator_genesis_run.json"))

    def test_26_all_categories_accepted(self):
        cats = [r for r in self.real["rounds"] if r["round"].startswith("category:")]
        self.assertEqual(len(cats), 4)
        self.assertTrue(all(r["accepted"] for r in cats))

    def test_27_panorama_fits_24_rules(self):
        p = [r for r in self.real["rounds"] if r["round"] == "meta:panorama"][0]
        self.assertTrue(p["accepted"])
        self.assertLessEqual(p["total_rules"], 24)

    def test_28_emergent_on_real_data(self):
        self.assertTrue(self.real["psi"]["emergent"])
        self.assertIn("fleet_scale", self.real["psi"]["emergent_keys"])
        self.assertIn("genesis_panorama_mark", self.real["psi"]["emergent_keys"])

    def test_29_witness_confirms_real_novelty(self):
        self.assertEqual(self.real["witness"]["novelty"]["verdict"], "CONFIRMED")
        self.assertEqual(self.real["witness"]["ledger"]["verdict"], "CONFIRMED")

    def test_30_ledger_valid_and_capabilities(self):
        self.assertTrue(self.real["ledger_valid"])
        for cap in ("review-history", "review-core", "review-bridges", "review-dedup", "review-panorama"):
            self.assertIn(cap, self.real["capabilities"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
