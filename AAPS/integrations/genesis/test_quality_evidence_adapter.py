import unittest

from AAPS.integrations.genesis.quality_evidence_adapter import (
    QualityEvidenceError, parse_quality_report,
)


class QualityEvidenceAdapterTests(unittest.TestCase):
    def parse(self, text):
        return parse_quality_report(
            text, source_system="GENESIS",
            source_path="GENESIS/production/apo-chemu/VALIDATOR_REPORT.txt",
            source_revision="abc123", report_date="2026-12-17",
            domain="technical",
        )

    def test_validator_log_and_provenance(self):
        r = self.parse("[PASS] V01 required files — 25/25\n[PASS] V02 science cards")
        self.assertEqual(r["summary"]["verdict"], "PASS")
        self.assertEqual(r["summary"]["parsed_check_count"], 2)
        self.assertEqual(r["source"]["revision"], "abc123")

    def test_fail_dominates_pass(self):
        self.assertEqual(self.parse("[PASS] V01\n[FAIL] V02")["summary"]["verdict"], "FAIL")

    def test_warn_does_not_become_pass(self):
        self.assertEqual(self.parse("[PASS] V01\n[WARN] V02")["summary"]["verdict"], "WARN")

    def test_markdown_qc_table(self):
        r = self.parse("| # | Check | Verdict |\n| 1 | Master duration | **PASS** |\n| 2 | Loudness | PASS |")
        self.assertEqual(r["summary"]["verdict"], "PASS")
        self.assertEqual(r["summary"]["parsed_check_count"], 2)
        self.assertTrue(all(c["format"] == "markdown_table" for c in r["checks"]))

    def test_validator_summary_totals(self):
        r = self.parse("[PASS] V01 files\n[PASS] V02 science\nИТОГО: PASS=2 FAIL=0 WARN=0")
        self.assertEqual(r["summary"]["declared_totals"], {"PASS": 2, "FAIL": 0, "WARN": 0})
        self.assertEqual(r["summary"]["verdict"], "PASS")

    def test_totals_mismatch_fails_closed(self):
        r = self.parse("[PASS] V01 files\nИТОГО: PASS=12 FAIL=0 WARN=0")
        self.assertEqual(r["summary"]["verdict"], "UNKNOWN")
        self.assertEqual(r["summary"]["evidence_status"], "declared_totals_do_not_match_parsed_checks")

    def test_unknown_format(self):
        self.assertEqual(self.parse("Release readiness: NO")["summary"]["verdict"], "UNKNOWN")

    def test_requires_revision_locator(self):
        with self.assertRaises(QualityEvidenceError):
            parse_quality_report("PASS", source_system="GENESIS", source_path="report.txt", source_revision="")

    def test_preserves_human_acceptance_boundary(self):
        r = self.parse("[PASS] V01 files")
        self.assertTrue(r["policy"]["technical_pass_is_not_human_acceptance"])
        self.assertTrue(r["policy"]["release_readiness_is_not_inferred"])


if __name__ == "__main__":
    unittest.main()
