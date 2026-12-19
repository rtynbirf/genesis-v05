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

    def test_committed_authoritative_catalogue_parses_exactly_212(self):
        source = HERE / "SOURCE_ITEMS_001_212.md"
        steps = ENGINE.parse_source(source)
        self.assertEqual(len(steps), 212)
        self.assertEqual(steps[0].title, "Определение типа произведения: полнометражный мультфильм, короткометражка, сериал, эпизод, образовательное видео, рекламный ролик или иной формат.")
        self.assertEqual(steps[-1].title, "Утверждение дизайна персонажей.")

    def test_missing_source_id_fails_closed(self):
        self.source.write_text("\n".join(f"{i}. Test step {i}" for i in range(1, 212)),
                               encoding="utf-8")
        with self.assertRaises(ValueError):
            ENGINE.parse_source(self.source)

    def test_source_defined_stage_ranges(self):
        steps = ENGINE.parse_source(self.source)
        boundaries = {1: (1, 30), 2: (31, 50), 3: (51, 69),
                      4: (70, 98), 5: (99, 125), 6: (126, 149),
                      7: (150, 170), 8: (171, 212)}
        for stage, (first, last) in boundaries.items():
            self.assertEqual(steps[first - 1].stage, stage)
            self.assertEqual(steps[last - 1].stage, stage)
        self.assertEqual(steps[0].dependencies, [])
        self.assertEqual(steps[1].dependencies, [])
        self.assertEqual(steps[29].dependencies, [])
        for start, previous_end in ((31, 30), (51, 50), (70, 69),
                                    (99, 98), (126, 125), (150, 149),
                                    (171, 170)):
            self.assertEqual(steps[start - 1].dependencies, [previous_end])
            self.assertEqual(steps[start].dependencies, [])
        self.assertEqual(steps[210].dependencies, [])
        self.assertEqual(steps[211].dependencies, [])

    def test_plan_never_marks_work_done(self):
        steps = ENGINE.parse_source(self.source)
        state = ENGINE.load_state(self.state)
        result = ENGINE.plan(steps, state)
        self.assertEqual(result["done"], 0)
        self.assertEqual(result["ready"], 205)

    def test_evidence_is_required(self):
        with self.assertRaises(FileNotFoundError):
            ENGINE.record_evidence(1, Path(self.tmp.name) / "missing.json",
                                   self.state, self.source)

    def _write_valid_evidence(self, output_name="output.txt", output_bytes=b"artifact"):
        import hashlib
        import json
        output = Path(self.tmp.name) / output_name
        output.write_bytes(output_bytes)
        evidence = {
            "source_sha256": ENGINE.digest(self.source),
            "validation": {"status": "PASS", "validator": "test"},
            "outputs": [{"path": output_name, "sha256": hashlib.sha256(output_bytes).hexdigest()}],
        }
        path = Path(self.tmp.name) / "evidence.json"
        path.write_text(json.dumps(evidence), encoding="utf-8")
        return path, output

    def test_accept_requires_source_bound_validated_output(self):
        evidence, _ = self._write_valid_evidence()
        result = ENGINE.record_evidence(1, evidence, self.state, self.source)
        self.assertEqual(result["status"], "DONE")
        self.assertEqual(result["evidence"][0]["source_sha256"], ENGINE.digest(self.source))
        self.assertEqual(len(result["evidence"][0]["outputs"]), 1)

    def test_accept_rejects_output_hash_mismatch(self):
        evidence, output = self._write_valid_evidence()
        output.write_bytes(b"tampered")
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            ENGINE.record_evidence(1, evidence, self.state, self.source)

    def test_accept_rejects_path_escape(self):
        import json
        evidence, _ = self._write_valid_evidence()
        data = json.loads(evidence.read_text(encoding="utf-8"))
        data["outputs"][0]["path"] = "../outside.txt"
        evidence.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "выходит за каталог"):
            ENGINE.record_evidence(1, evidence, self.state, self.source)

    def test_human_gate_requires_explicit_attestation(self):
        import json
        lines = self.source.read_text(encoding="utf-8").splitlines()
        lines[0] = "1. Утверждение владельцем результата"
        self.source.write_text("\n".join(lines), encoding="utf-8")
        evidence, _ = self._write_valid_evidence()
        data = json.loads(evidence.read_text(encoding="utf-8"))
        data["source_sha256"] = ENGINE.digest(self.source)
        data["approval"] = {"decision": "APPROVED", "approved_by": "owner",
                            "approved_at": "2026-12-19T17:00:00Z", "scope": "step 1"}
        evidence.write_text(json.dumps(data), encoding="utf-8")
        result = ENGINE.record_evidence(1, evidence, self.state, self.source)
        self.assertIn("approval_attestation", result["evidence"][0])

    def test_duplicate_source_id_fails_closed(self):
        self.source.write_text("1. First\n1. Duplicate\n" +
                               "\n".join(f"{i}. Test step {i}" for i in range(2, 213)),
                               encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Повторный ID"):
            ENGINE.parse_source(self.source)


if __name__ == "__main__":
    unittest.main()
