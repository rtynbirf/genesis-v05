#!/usr/bin/env python3
"""Static regression tests for deterministic EP001 renderer inputs."""
import ast
import unittest
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "scripts" / "gen_ep001_final.py"


class RendererDeterminismTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tree = ast.parse(SOURCE.read_text(encoding="utf-8"))

    def test_renderer_does_not_use_process_randomized_string_hash(self):
        calls = [
            node for node in ast.walk(self.tree)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "hash"
        ]
        self.assertEqual([], calls, "renderer output must not depend on hash randomization")

    def test_all_rendered_characters_have_unique_stable_phases(self):
        assignment = next(
            node for node in self.tree.body
            if isinstance(node, ast.Assign)
            and any(isinstance(target, ast.Name) and target.id == "CHARACTER_PHASE"
                    for target in node.targets)
        )
        phases = ast.literal_eval(assignment.value)
        self.assertEqual(
            {"tim", "mira", "beep", "pixel", "bublik", "adult"},
            set(phases),
        )
        self.assertEqual(len(phases), len(set(phases.values())))


if __name__ == "__main__":
    unittest.main()
