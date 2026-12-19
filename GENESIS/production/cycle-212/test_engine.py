#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""stdlib-only tests for the GENESIS 212-step production engine."""
import importlib.util
import tempfile
import unittest
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("cycle_engine", HERE / "engine.py")
ENGINE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = ENGINE
SPEC.loader.exec_module(ENGINE)


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.source = Path(self.tmp.name) / "source.txt"
        self.state = Path(self.tmp.name) / "state.json"
        self.source.write_text("\n".join(f"{i}. Test step {i}" for i in range(1, 213)),
                               encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_exactly_212_steps(self):
        steps = ENGINE.parse_source(self.source)
        self.assertEqual(len(steps), 212)
        self.assertEqual([x.step_id for x in steps], list(range(1, 213)))
        self.assertEqual(ENGINE.validate_registry(steps), [])

    def test_missing_source_id_fails_closed(self):
        self.source.write_text("\n".join(f"{i}. Test step {i}" for i in range(1, 212)),
                               encoding="utf-8")
        with self.assertRaises(ValueError):
            ENGINE.parse_source(self.source)

    def test_parallelism_inside_stage_and_stage_gate(self):
        steps = ENGINE.parse_source(self.source)
        self.assertEqual(steps[0].dependencies, [])
        self.assertEqual(steps[1].dependencies, [])
        self.assertEqual(steps[30].dependencies, [30])
        self.assertEqual(steps[31].dependencies, [])

    def test_plan_never_marks_work_done(self):
        steps = ENGINE.parse_source(self.source)
        state = ENGINE.load_state(self.state)
        result = ENGINE.plan(steps, state)
        self.assertEqual(result["done"], 0)
        self.assertEqual(result["ready"], 30)

    def test_evidence_is_required(self):
        with self.assertRaises(FileNotFoundError):
            ENGINE.record_evidence(1, Path(self.tmp.name) / "missing.json",
                                   self.state, self.source)


if __name__ == "__main__":
    unittest.main()
