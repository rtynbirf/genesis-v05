#!/usr/bin/env python3
"""Regression tests for real DAG dataflow and provenance-based cache invalidation."""
from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

RUNNER_PATH = Path(__file__).with_name("stage_01_runner.py")
SPEC = importlib.util.spec_from_file_location("stage01_runner_provenance_test", RUNNER_PATH)
runner = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(runner)


class Stage01ProvenanceTests(unittest.TestCase):
    def _fixture(self, root: Path, dependent_accepts_upstream: bool = True):
        source = root / "SOURCE_ITEMS.md"
        source.write_text("".join(f"{i}. Item {i}\n" for i in range(1, 31)), encoding="utf-8")
        inputs = root / "inputs"
        outputs = root / "outputs"
        items = root / "items"
        inputs.mkdir()
        items.mkdir()
        (items / "item_001_format_classifier.py").write_text(
            'ITEM_ID = "GEN-PROD-001"\nVERSION = "1"\n'
            'def classify(brief): return {"value": brief["value"]}\n',
            encoding="utf-8",
        )
        signature = "def classify(brief, *, upstream):" if dependent_accepts_upstream else "def classify(brief):"
        body = 'return {"parent": upstream[1]["value"]}' if dependent_accepts_upstream else 'return {"value": brief["value"]}'
        (items / "item_002_purpose_classifier.py").write_text(
            f'ITEM_ID = "GEN-PROD-002"\nVERSION = "1"\n{signature}\n    {body}\n',
            encoding="utf-8",
        )
        (inputs / "001.json").write_text(json.dumps({"brief": {"value": "A"}}), encoding="utf-8")
        (inputs / "002.json").write_text(json.dumps({
            "brief": {"value": "child"}, "depends_on": [1]
        }), encoding="utf-8")
        return source, inputs, outputs, items

    def test_upstream_result_is_passed_and_parent_change_invalidates_child(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, inputs, outputs, items = self._fixture(Path(tmp))
            first = runner.execute_stage(source, inputs, outputs, items, [1, 2])
            self.assertEqual(first["execution_order"], [1, 2])
            child = json.loads((outputs / "GEN-PROD-002.json").read_text(encoding="utf-8"))
            self.assertEqual(child["result"]["parent"], "A")

            (inputs / "001.json").write_text(json.dumps({"brief": {"value": "B"}}), encoding="utf-8")
            second = runner.execute_stage(source, inputs, outputs, items, [1, 2])
            child_status = next(x["status"] for x in second["completed"] if x["item_id"] == 2)
            child = json.loads((outputs / "GEN-PROD-002.json").read_text(encoding="utf-8"))
            self.assertEqual(child_status, "EXECUTED_NOT_ACCEPTED")
            self.assertEqual(child["result"]["parent"], "B")

    def test_declared_dependency_without_dataflow_contract_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, inputs, outputs, items = self._fixture(Path(tmp), dependent_accepts_upstream=False)
            with self.assertRaisesRegex(TypeError, "не принимает upstream"):
                runner.execute_stage(source, inputs, outputs, items, [1, 2])


    def test_stale_external_upstream_input_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, inputs, outputs, items = self._fixture(Path(tmp))
            runner.execute_stage(source, inputs, outputs, items, [1])
            (inputs / "001.json").write_text(
                json.dumps({"brief": {"value": "changed"}}), encoding="utf-8"
            )
            with self.assertRaisesRegex(ValueError, "Устаревший upstream-артефакт 1"):
                runner.execute_stage(source, inputs, outputs, items, [2])

    def test_stale_external_upstream_code_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, inputs, outputs, items = self._fixture(Path(tmp))
            runner.execute_stage(source, inputs, outputs, items, [1])
            path = items / "item_001_format_classifier.py"
            path.write_text(
                'ITEM_ID = "GEN-PROD-001"\\nVERSION = "2"\\n'
                'def classify(brief): return {"value": brief["value"]}\\n',
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "Устаревший upstream-артефакт 1"):
                runner.execute_stage(source, inputs, outputs, items, [2])

    def test_artifact_tampering_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, inputs, outputs, items = self._fixture(Path(tmp))
            runner.execute_stage(source, inputs, outputs, items, [1, 2])
            path = outputs / "GEN-PROD-001.json"
            artifact = json.loads(path.read_text(encoding="utf-8"))
            artifact["result"]["value"] = "tampered"
            path.write_text(json.dumps(artifact), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                runner.execute_stage(source, inputs, outputs, items, [1, 2])


    def test_provenance_metadata_tampering_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, inputs, outputs, items = self._fixture(Path(tmp))
            runner.execute_stage(source, inputs, outputs, items, [1, 2])
            path = outputs / "GEN-PROD-001.json"
            artifact = json.loads(path.read_text(encoding="utf-8"))
            artifact["algorithm_sha256"] = "0" * 64
            path.write_text(json.dumps(artifact), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "fingerprint provenance"):
                runner.execute_stage(source, inputs, outputs, items, [1, 2])


if __name__ == "__main__":
    unittest.main()
