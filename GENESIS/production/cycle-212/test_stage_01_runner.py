#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Contract tests for the GENESIS stage-01 batch orchestrator."""
from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("stage_01_runner.py")
SPEC = importlib.util.spec_from_file_location("genesis_stage_01_runner_test", MODULE_PATH)
runner = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(runner)


class Stage01RunnerTests(unittest.TestCase):
    def test_exactly_thirty_item_adapters_are_registered(self):
        self.assertEqual(list(runner.ITEMS), list(range(1, 31)))
        self.assertEqual(len({name for name, _ in runner.ITEMS.values()}), 30)

    def test_every_registered_module_exports_its_contract(self):
        items_dir = MODULE_PATH.parent
        for item_id in range(1, 31):
            module, function, module_path = runner._load_module(item_id, items_dir)
            self.assertEqual(module.ITEM_ID, f"GEN-PROD-{item_id:03d}")
            self.assertTrue(module_path.is_file())
            self.assertTrue(callable(function))

    def test_source_titles_are_bound_to_exact_ids(self):
        titles = runner.load_source_titles(runner.DEFAULT_SOURCE)
        self.assertEqual(sorted(titles), list(range(1, 31)))
        self.assertTrue(all(title.strip() for title in titles.values()))

    def test_topological_order_is_stable_and_respects_edges(self):
        graph = {1: [], 2: [1], 3: [1], 4: [2, 3]}
        order = runner.topological_order(graph)
        self.assertEqual(order, [1, 2, 3, 4])

    def test_topological_order_rejects_cycles(self):
        with self.assertRaisesRegex(ValueError, "Циклические"):
            runner.topological_order({1: [2], 2: [1]})

    def test_topological_order_rejects_unknown_dependencies(self):
        with self.assertRaisesRegex(ValueError, "не входит"):
            runner.topological_order({1: [9]})

    def test_topological_order_rejects_duplicate_edges(self):
        with self.assertRaisesRegex(ValueError, "повторная"):
            runner.topological_order({1: [], 2: [1, 1]})


    def test_executes_real_item_and_writes_hashed_artifact(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            inputs = root / "inputs"
            outputs = root / "outputs"
            inputs.mkdir()
            (inputs / "001.json").write_text(json.dumps({
                "brief": {
                    "project_id": "GENESIS-STAGE01-001",
                    "work_type": "EDUCATIONAL_VIDEO",
                    "production_medium": "ANIMATION_2D",
                    "distribution": ["YOUTUBE"],
                    "duration_minutes": 5
                },
                "depends_on": []
            }), encoding="utf-8")
            report = runner.execute_stage(
                runner.DEFAULT_SOURCE, inputs, outputs, MODULE_PATH.parent, [1]
            )
            self.assertEqual(report["execution_order"], [1])
            artifact_path = outputs / "GEN-PROD-001.json"
            artifact = json.loads(artifact_path.read_text(encoding="utf-8"))
            self.assertEqual(artifact["execution_status"], "EXECUTED_NOT_ACCEPTED")
            self.assertEqual(artifact["result"]["status"], "READY_FOR_APPROVAL")
            self.assertEqual(len(artifact["result_sha256"]), 64)
            self.assertEqual(report["accepted_count"], 0)


if __name__ == "__main__":
    unittest.main()
