import unittest

from AAPS.integrations.genesis.quality_evidence_adapter import (
    QualityEvidenceError,
    parse_quality_report,
)


class QualityEvidenceAdapterTests(unittest.TestCase):
    def parse(self, text):
        return parse_quality_report(
            text,
            source_system="GENESIS",
            source_path="GENESIS/production/apo-chemu/VALIDATOR_REPORT.txt",
            source_revision="abc123",
            report_date="2026-12-17",
            domain="technical",
        )

    def test_parses_explicit_verdicts_and_preserves_provenance(self):
        result = self.parse("[PASS] V01 required files — 25/25\n[PASS] V02 science cards — evidence present")
        self.assertEqual(result["summary"]["verdict"], "PASS")
        self.assertEqual(result["summary"]["parsed_check_count"], 2)
        self.assertEqual(result["source"]["revision"], "abc123")
        self.assertTrue(result["policy"]["technical_pass_is_not_human_acceptance"])

    def test_fail_dominates_pass(self):
        result = self.parse("[PASS] V01 files\n[FAIL] V02 science claims — missing evidence")
        self.assertEqual(result["summary"]["verdict"], "FAIL")

    def test_warn_does_not_become_pass(self):
        result = self.parse("[PASS] V01 files\n[WARN] V02 stale report")
        self.assertEqual(result["summary"]["verdict"], "WARN")

    def test_unknown_format_never_becomes_pass(self):
        result = self.parse("Release readiness: NO")
        self.assertEqual(result["summary"]["verdict"], "UNKNOWN")
        self.assertEqual(result["summary"]["evidence_status"], "unrecognized_report_format")

    def test_requires_revision_locator(self):
        with self.assertRaises(QualityEvidenceError):
            parse_quality_report("PASS", source_system="GENESIS", source_path="report.txt", source_revision="")

    def test_source_report_not_reexecuted(self):
        result = self.parse("[PASS] V01 files")
        self.assertTrue(result["policy"]["source_report_is_not_reexecuted"])
        self.assertTrue(result["policy"]["historical_report_is_not_live_health"])


if __name__ == "__main__":
    unittest.main()
