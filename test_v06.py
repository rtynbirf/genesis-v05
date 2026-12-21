#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Focused regression tests for GENESIS adaptive operation space v0.6."""
import unittest

from engine_v0_2 import Rule
from operator_space_v06 import AdaptiveOperatorSpace, GoalSpec

CASE = {
    "identity": "PID1", "origin": ["test"], "history": [],
    "data": {"observations": ["a", "b"]}, "capabilities": [],
}


class TestAdaptiveOperatorSpace(unittest.TestCase):
    def setUp(self):
        self.space = AdaptiveOperatorSpace(
            GoalSpec("cartoon-draft", ("storyboard",)), [CASE]
        )

    def test_goal_relevant_rule_is_accepted(self):
        result = self.space.propose_rules(
            (Rule("set", "storyboard", {"shots": 5}),), "produce storyboard"
        )
        self.assertTrue(result["accepted"])
        self.assertEqual(self.space.snapshot()["current_evaluation"]["score"], 1.0)

    def test_irrelevant_rule_is_rejected(self):
        result = self.space.propose_rules(
            (Rule("set", "unused", True),), "test non-goal output"
        )
        self.assertFalse(result["accepted"])
        self.assertEqual(len(self.space.rule_versions), 1)

    def test_unexecutable_candidate_is_rejected(self):
        result = self.space.propose_rules(
            (Rule("derive", "count", "missing_list"),), "invalid precondition"
        )
        self.assertFalse(result["accepted"])
        self.assertFalse(result["after"]["executable"])

    def test_goal_can_be_revised_and_plan_rebuilt(self):
        first = self.space.propose_rules(
            (Rule("set", "storyboard", {"shots": 5}),), "initial output"
        )
        self.assertTrue(first["accepted"])
        changed = self.space.revise_goal(
            GoalSpec("rendered-video", ("video_master",)),
            "the active requested result has changed",
        )
        self.assertTrue(changed["accepted"])
        replanned = self.space.replan(
            [
                (Rule("set", "storyboard", {"shots": 5}),),
                (Rule("set", "video_master", "master.mp4"),),
            ],
            "rebuild operations for the revised goal",
        )
        self.assertTrue(replanned["accepted"])
        self.assertEqual(self.space.goal.goal_id, "rendered-video")
        self.assertEqual(len(self.space.goal_versions), 2)
        self.assertEqual(len(self.space.rule_versions), 3)

    def test_forbidden_output_can_make_candidate_worse(self):
        self.space.revise_goal(
            GoalSpec("safe-cartoon", ("storyboard",), forbidden_outputs=("unsafe",)),
            "add an explicit output exclusion to this goal",
        )
        result = self.space.propose_rules(
            (
                Rule("set", "storyboard", {"shots": 5}),
                Rule("set", "unsafe", True),
            ),
            "candidate violates the current goal",
        )
        self.assertFalse(result["accepted"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
