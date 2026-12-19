#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Контракт кодов выхода: незавершённость != нарушение целостности."""
import importlib.util
import pathlib
import unittest

VALIDATOR = pathlib.Path(__file__).resolve().parents[1] / "validate_pipeline.py"
SPEC = importlib.util.spec_from_file_location("validate_pipeline", VALIDATOR)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class ExitCodeContractTests(unittest.TestCase):
    def test_clean_in_progress_is_nonfatal(self):
        self.assertEqual(MODULE.classify_exit_code(False, False), 1)

    def test_integrity_errors_are_fatal_even_if_gates_are_in_progress(self):
        self.assertEqual(MODULE.classify_exit_code(True, False), 3)

    def test_integrity_errors_are_fatal_even_if_all_gates_claim_pass(self):
        self.assertEqual(MODULE.classify_exit_code(True, True), 3)

    def test_release_ready_requires_no_integrity_errors(self):
        self.assertEqual(MODULE.classify_exit_code(False, True), 0)

    def test_result_is_an_integer_exit_code(self):
        self.assertIs(type(MODULE.classify_exit_code(False, True)), int)
        self.assertIs(type(MODULE.classify_exit_code(True, False)), int)


if __name__ == "__main__":
    unittest.main()
