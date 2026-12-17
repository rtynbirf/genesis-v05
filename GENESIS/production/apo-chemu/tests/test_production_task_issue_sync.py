#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for idempotent GitHub task issue synchronization."""
import unittest

from production_task_issue_sync import marker_for, plan_sync, render_issue


class IssueSyncTests(unittest.TestCase):
    def setUp(self):
        self.task = {
            "task_id": "PT-0123456789AB",
            "product_id": "pilot-001",
            "product_title": "Pilot 001",
            "gate_id": "G4",
            "gate_name": "Звук",
            "gate_status": "NOT_STARTED",
            "task_type": "PRODUCTION_GATE",
            "action": "PREPARE_GATE_INPUTS",
            "owner_role": "sound_designer",
            "depends_on": "G3",
            "acceptance_criteria": ["mix is synchronized"],
            "expected_outputs": ["final_mix.wav"],
            "source_evidence": [],
            "constraints": ["Do not change gate state."],
        }

    def test_marker_validation(self):
        self.assertEqual(marker_for(self.task["task_id"]), "<!-- production-task-id:PT-0123456789AB -->")
        with self.assertRaises(ValueError):
            marker_for("PT-invalid")

    def test_rendered_issue_contains_provenance_and_gate(self):
        title, body = render_issue(self.task, "abc123")
        self.assertIn("PT-0123456789AB", title)
        self.assertIn("G4", body)
        self.assertIn("abc123", body)
        self.assertIn("not a gate approval", body)

    def test_sync_creates_once_then_updates_same_issue(self):
        first = plan_sync([self.task], [], "sha-1")
        self.assertEqual(first[0]["action"], "create")
        issues = [{"number": 41, "body": first[0]["body"]}]
        second = plan_sync([self.task], issues, "sha-2")
        self.assertEqual(second[0]["action"], "update")
        self.assertEqual(second[0]["issue_number"], 41)
        self.assertIn("sha-2", second[0]["body"])

    def test_unrelated_issue_is_not_touched(self):
        actions = plan_sync([self.task], [{"number": 9, "body": "ordinary issue"}], "sha")
        self.assertEqual(actions[0]["action"], "create")


if __name__ == "__main__":
    unittest.main()
