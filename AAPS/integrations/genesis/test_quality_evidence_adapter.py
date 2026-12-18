import unittest
import hashlib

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
        self.assertEqual(r["source"]["content_sha256"], hashlib.sha256("[PASS] V01 required files — 25/25\n[PASS] V02 science cards".encode("utf-8")).hexdigest())

    def test_fail_dominates_pass(self):
        self.assertEqual(self.parse("[PASS] V01\n[FAIL] V02")["summary"]["verdict"], "FAIL")

    def test_warn_does_not_become_pass(self):
        self.assertEqual(self.parse("[PASS] V01\n[WARN] V02")["summary"]["verdict"], "WARN")

    def test_markdown_qc_table(self):
        r = self.parse("| # | Check | Verdict |\n| 1 | Master duration | **PASS** |\n| 2 | Loudness | PASS |")
        self.assertEqual(r["summary"]["verdict"], "PASS")
        self.assertEqual(r["summary"]["parsed_check_count"], 2)
        self.assertTrue(all(c["format"] == "markdown_table" for c in r["checks"]))

    def test_visual_qc_russian_verdict_column(self):
        fixture = (
            "| № | Пункт / тайминг | Что видно | Вердикт |\n"
            "|---|---|---|---|\n"
            "| 5 | 40.0 с | Взрослый виден | **PASS** |\n"
            "| 6 | 47.0 с | Шов устранён | **PASS** |"
        )
        r = self.parse(fixture)
        self.assertEqual(r["summary"]["verdict"], "PASS")
        self.assertEqual(r["summary"]["parsed_check_count"], 2)
        self.assertEqual([x["verdict"] for x in r["checks"]], ["PASS", "PASS"])

    def test_audio_qc_russian_verdict_column(self):
        fixture = (
            "| # | Пункт | Метод | Измерено | Вердикт |\n"
            "|---|---|---|---|---|\n"
            "| 1a | Мастер | ffprobe | 260.0 с | PASS |\n"
            "| 2a | Громкость | ffmpeg | -16.38 LUFS | PASS |"
        )
        r = self.parse(fixture)
        self.assertEqual(r["summary"]["parsed_check_count"], 2)
        self.assertEqual(r["summary"]["verdict"], "PASS")

    def test_pass_word_outside_verdict_column_is_ignored(self):
        fixture = (
            "Историческая заметка: прежний статус PASS не является приёмкой.\n"
            "| # | Описание | Примечание |\n"
            "|---|---|---|\n"
            "| 1 | PASS указан в старом отчёте | не проверено |"
        )
        r = self.parse(fixture)
        self.assertEqual(r["summary"]["verdict"], "UNKNOWN")
        self.assertEqual(r["summary"]["parsed_check_count"], 0)

    def test_markdown_fail_and_warn_are_not_hidden(self):
        fixture = (
            "| Check | Verdict |\n"
            "|---|---|\n"
            "| Visual continuity | PASS |\n"
            "| Rights evidence | FAIL |\n"
            "| Metadata freshness | WARN |"
        )
        r = self.parse(fixture)
        self.assertEqual(r["summary"]["verdict"], "FAIL")
        self.assertEqual([x["verdict"] for x in r["checks"]], ["PASS", "FAIL", "WARN"])

    def test_validator_summary_totals(self):
        r = self.parse("[PASS] V01 files\n[PASS] V02 science\nИТОГО: PASS=2 FAIL=0 WARN=0")
        self.assertEqual(r["summary"]["declared_totals"], {"PASS": 2, "FAIL": 0, "WARN": 0})
        self.assertEqual(r["summary"]["verdict"], "PASS")

    def test_totals_mismatch_fails_closed(self):
        r = self.parse("[PASS] V01 files\nИТОГО: PASS=12 FAIL=0 WARN=0")
        self.assertEqual(r["summary"]["verdict"], "UNKNOWN")
        self.assertEqual(r["summary"]["evidence_status"], "declared_totals_do_not_match_parsed_checks")
        r_fail = self.parse("[FAIL] V01 files\\nИТОГО: PASS=12 FAIL=0 WARN=0")
        self.assertEqual(r_fail["summary"]["verdict"], "UNKNOWN")

    def test_real_genesis_visual_report_shape(self):
        fixture = (
            "| № | Пункт / тайминг | Что видно | Вердикт |\\n"
            "|---|---|---|---|\\n"
            "| 1 | Мастер @ 21.0 | Полный кадр без обрезки | **PASS** |\\n"
            "| 2 | Вспышки | Не обнаружены | **PASS** |\\n"
            "**ИТОГ: 2 PASS / 0 FAIL**"
        )
        r = self.parse(fixture)
        self.assertEqual(r["summary"]["verdict"], "PASS")
        self.assertEqual(r["summary"]["parsed_check_count"], 2)
        self.assertEqual(r["summary"]["declared_totals"], {"PASS": 2, "FAIL": 0, "WARN": 0})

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
