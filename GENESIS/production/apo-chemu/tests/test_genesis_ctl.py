# -*- coding: utf-8 -*-
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import genesis_ctl  # noqa: E402


def gate(status):
    return {"status": status}


BASE = {
    "project_status": "PAUSED",
    "operational_freeze": {"status": "ACTIVE"},
    "products": {
        "a": {"production_status": "BLOCKED", "gates": {f"G{i}": gate("PASS") for i in range(8)}},
        "b": {"production_status": "BLOCKED",
              "gates": {**{f"G{i}": gate("PASS") for i in range(4)}, **{f"G{i}": gate("NOT_STARTED") for i in range(4, 8)}}},
    },
    "progress_snapshot": {"total_gates": 16, "passed": 12, "blocked": 0, "not_started": 4, "gate_coverage_pct": 75.0},
}


class GenesisCtlTests(unittest.TestCase):
    def test_counts_come_from_gate_statuses(self):
        calc = genesis_ctl.compute(BASE)
        self.assertEqual((calc["total_gates"], calc["passed"], calc["not_started"]), (16, 12, 4))
        self.assertEqual(calc["gate_coverage_pct"], 75.0)

    def test_consistent_state_has_no_problems(self):
        self.assertEqual(genesis_ctl.problems(BASE), [])

    def test_stale_snapshot_is_detected(self):
        stale = copy.deepcopy(BASE)
        stale["products"]["c"] = {"production_status": "BLOCKED",
                                  "gates": {f"G{i}": gate("NOT_STARTED") for i in range(8)}}
        self.assertTrue(any("total_gates" in x for x in genesis_ctl.problems(stale)))

    def test_active_with_active_freeze_is_a_problem(self):
        bad = copy.deepcopy(BASE)
        bad["project_status"] = "ACTIVE"
        self.assertTrue(any("пауза снята не до конца" in x for x in genesis_ctl.problems(bad)))

    def test_unblocked_episode_during_pause_is_a_problem(self):
        bad = copy.deepcopy(BASE)
        bad["products"]["a"]["production_status"] = "IN_PROGRESS"
        self.assertTrue(any("не BLOCKED" in x for x in genesis_ctl.problems(bad)))

    def test_repository_accounting_is_consistent(self):
        self.assertEqual(genesis_ctl.problems(genesis_ctl.load()), [])


if __name__ == "__main__":
    unittest.main()
