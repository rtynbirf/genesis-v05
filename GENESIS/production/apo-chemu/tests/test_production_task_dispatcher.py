#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for production_task_dispatcher.py; stdlib only."""
import json
import tempfile
import unittest
from pathlib import Path

from production_task_dispatcher import build_tasks, render_markdown


class DispatcherTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        for name in ("science.md", "safety.md", "script.md"):
            (self.root / name).write_text("evidence\n", encoding="utf-8")
        self.pipeline = self.root / "PRODUCTION_PIPELINE.json"

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, gates):
        self.pipeline.write_text(json.dumps({"version": "test", "products": {
            "ep-001": {"title": "Pilot", "gates": gates}
        }}), encoding="utf-8")

    def test_first_unmet_gate_is_dispatched(self):
        gates = {
            "G0": {"status": "PASS", "evidence": ["science.md"], "note": ""},
            "G1": {"status": "PASS", "evidence": ["safety.md"], "note": ""},
            "G2": {"status": "NOT_STARTED", "evidence": [], "note": "draft"},
        }
        for i in range(3, 8):
            gates[f"G{i}"] = {"status": "NOT_STARTED", "evidence": [], "note": ""}
        self.write(gates)
        report = build_tasks(self.root, self.pipeline, "abc123")
        self.assertEqual(len(report["tasks"]), 1)
        self.assertEqual(report["tasks"][0]["gate_id"], "G2")
        self.assertEqual(report["tasks"][0]["depends_on"], "G1")
        self.assertEqual(report["tasks"][0]["source"]["repository_commit"], "abc123")

    def test_missing_human_signoff_creates_approval_task(self):
        gates = {
            "G0": {"status": "PASS", "evidence": ["science.md"], "note": "human sign-off required", "signoff": None},
            "G1": {"status": "NOT_STARTED", "evidence": [], "note": ""},
        }
        self.write(gates)
        report = build_tasks(self.root, self.pipeline)
        task = report["tasks"][0]
        self.assertEqual(task["task_type"], "HUMAN_APPROVAL")
        self.assertEqual(task["action"], "OBTAIN_REQUIRED_HUMAN_APPROVALS")
        self.assertEqual(task["blocked_by_signoffs"][0]["gate"], "G0")

    def test_pass_without_evidence_is_integrity_error(self):
        gates = {"G0": {"status": "PASS", "evidence": [], "note": ""}}
        self.write(gates)
        report = build_tasks(self.root, self.pipeline)
        self.assertTrue(any("PASS without valid evidence" in x for x in report["integrity_errors"]))

    def test_path_traversal_is_rejected(self):
        gates = {"G0": {"status": "PASS", "evidence": ["../outside.md"], "note": ""}}
        self.write(gates)
        report = build_tasks(self.root, self.pipeline)
        self.assertTrue(report["integrity_errors"])

    def test_all_gates_pass_produces_no_task(self):
        gates = {f"G{i}": {"status": "PASS", "evidence": ["science.md"], "note": ""} for i in range(8)}
        self.write(gates)
        report = build_tasks(self.root, self.pipeline)
        self.assertEqual(report["tasks"], [])

    def test_markdown_is_human_readable(self):
        gates = {"G0": {"status": "NOT_STARTED", "evidence": [], "note": "prepare"}}
        self.write(gates)
        report = build_tasks(self.root, self.pipeline)
        rendered = render_markdown(report)
        self.assertIn("Production task dispatch", rendered)
        self.assertIn("G0", rendered)


if __name__ == "__main__":
    unittest.main()
