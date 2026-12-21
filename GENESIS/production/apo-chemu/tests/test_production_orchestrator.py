#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Offline tests for production_orchestrator.py."""
import json
import tempfile
import unittest
from pathlib import Path

from production_orchestrator import PlanError, validate_plan, pipeline_is_paused, Dispatcher


def plan(tasks):
    return {"schema": "genesis-production-plan", "plan_id": "test", "tasks": tasks}


class OrchestratorTests(unittest.TestCase):
    def test_topological_order_is_deterministic(self):
        value = plan([
            {"id": "c", "command": ["python", "-c", "pass"], "depends_on": ["a", "b"]},
            {"id": "b", "command": ["python", "-c", "pass"]},
            {"id": "a", "command": ["python", "-c", "pass"]},
        ])
        self.assertEqual(validate_plan(value), ["a", "b", "c"])

    def test_cycle_is_rejected(self):
        value = plan([
            {"id": "a", "command": ["true"], "depends_on": ["b"]},
            {"id": "b", "command": ["true"], "depends_on": ["a"]},
        ])
        with self.assertRaises(PlanError):
            validate_plan(value)

    def test_unknown_dependency_is_rejected(self):
        value = plan([{"id": "a", "command": ["true"], "depends_on": ["missing"]}])
        with self.assertRaises(PlanError):
            validate_plan(value)

    def test_paused_pipeline_blocks_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "pipeline.json"
            path.write_text(json.dumps({"project_status": "PAUSED", "products": {}}), encoding="utf-8")
            self.assertEqual(pipeline_is_paused(path), (True, "project_status=PAUSED"))

    def test_executor_records_artifact_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "make.py").write_text("from pathlib import Path; Path('out.txt').write_text('ok')", encoding="utf-8")
            value = plan([{
                "id": "make", "command": ["python", "make.py"], "outputs": ["out.txt"]
            }])
            dispatcher = Dispatcher(value, root, root / "state.json")
            result = dispatcher.run()
            self.assertEqual(result.exit_code, 0)
            artifact = result.state["nodes"]["make"]["artifacts"][0]
            self.assertEqual(artifact["path"], "out.txt")
            self.assertEqual(len(artifact["sha256"]), 64)


if __name__ == "__main__":
    unittest.main()
