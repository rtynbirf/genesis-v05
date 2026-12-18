#!/usr/bin/env python3
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SOURCE = Path(__file__).with_name("production_watch.py")
SPEC = importlib.util.spec_from_file_location("production_watch", SOURCE)
WATCH = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(WATCH)


class WatcherContractTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "evidence.md").write_text("proof", encoding="utf-8")
        self.cfg = {"version": "test", "products": {"ep": {
            "title": "test", "gates": {
                f"G{i}": {"status": "NOT_STARTED", "evidence": []}
                for i in range(8)
            }
        }}}
        self.write_cfg()

    def tearDown(self):
        self.tmp.cleanup()

    def write_cfg(self):
        (self.root / "PRODUCTION_PIPELINE.json").write_text(
            json.dumps(self.cfg), encoding="utf-8"
        )

    def errors(self):
        self.write_cfg()
        return WATCH.build(self.root)["integrity_errors"]

    def test_clean_in_progress_pipeline_is_not_an_integrity_error(self):
        self.assertEqual(self.errors(), [])

    def test_malformed_json_is_rejected(self):
        (self.root / "PRODUCTION_PIPELINE.json").write_text("{", encoding="utf-8")
        with self.assertRaises(json.JSONDecodeError):
            WATCH.build(self.root)

    def test_missing_status_is_reported(self):
        del self.cfg["products"]["ep"]["gates"]["G2"]
        self.assertTrue(any("G2" in e and "status" in e for e in self.errors()))

    def test_pass_without_evidence_is_reported(self):
        self.cfg["products"]["ep"]["gates"]["G0"].update(
            status="PASS", date="2026-12-18", who="artist"
        )
        self.assertTrue(any("G0" in e and "requires evidence" in e for e in self.errors()))

    def test_empty_evidence_is_reported_even_for_unclosed_gate(self):
        (self.root / "empty.md").write_text("", encoding="utf-8")
        self.cfg["products"]["ep"]["gates"]["G0"].update(
            status="NOT_STARTED", evidence=["empty.md"]
        )
        self.assertTrue(any("empty" in e for e in self.errors()))

    def test_path_escape_is_reported_even_for_unclosed_gate(self):
        outside = self.root.parent / "outside-evidence.tmp"
        outside.write_text("x", encoding="utf-8")
        try:
            self.cfg["products"]["ep"]["gates"]["G0"].update(
                status="NOT_STARTED", evidence=["../outside-evidence.tmp"]
            )
            self.assertTrue(any("escapes repository root" in e for e in self.errors()))
        finally:
            outside.unlink(missing_ok=True)

    def test_pass_after_skipped_gate_is_reported(self):
        gates = self.cfg["products"]["ep"]["gates"]
        gates["G0"].update(status="NOT_STARTED")
        gates["G1"].update(status="PASS", evidence=["evidence.md"],
                           date="2026-12-18", who="artist")
        self.assertTrue(any("PASS after" in e for e in self.errors()))

    def test_blank_signoff_is_pending_not_fabricated(self):
        gate = self.cfg["products"]["ep"]["gates"]["G0"]
        gate.update(status="PASS", evidence=["evidence.md"],
                    date="2026-12-18", who="artist")
        self.write_cfg()
        report = WATCH.build(self.root)
        self.assertEqual(report["products"][0]["approval_gaps"], ["G0"])
        self.assertIsNone(report["products"][0]["gates"][0]["human_signoff"])

    def test_repository_local_relative_evidence_is_allowed(self):
        repo = self.root / "repo"
        production = repo / "GENESIS" / "production" / "apo-chemu"
        production.mkdir(parents=True)
        scripts = repo / "scripts"
        scripts.mkdir()
        (scripts / "build.py").write_text("script", encoding="utf-8")
        result = WATCH.inspect_evidence(
            production, "../../../scripts/build.py", repo
        )
        self.assertTrue(result["ok"], result["reason"])

    def test_path_outside_repository_boundary_is_rejected(self):
        repo = self.root / "repo"
        production = repo / "GENESIS" / "production" / "apo-chemu"
        production.mkdir(parents=True)
        outside = self.root / "outside.txt"
        outside.write_text("x", encoding="utf-8")
        result = WATCH.inspect_evidence(
            production, "../../../../outside.txt", repo
        )
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], "path escapes repository root")

    def test_build_is_read_only(self):
        self.write_cfg()
        before = {p.name: p.read_bytes() for p in self.root.iterdir() if p.is_file()}
        WATCH.build(self.root)
        after = {p.name: p.read_bytes() for p in self.root.iterdir() if p.is_file()}
        self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
