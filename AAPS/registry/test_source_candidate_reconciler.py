import copy
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from source_candidate_reconciler import main, reconcile, reconcile_sources


def baseline():
    return {
        "registry_id": "AAPS-MCR-REC-002",
        "authority": "non_canonical_reconstruction",
        "cycles": [
            {"id": "C12", "name": "Composition Design Engine", "version": "1.0",
             "status": "ACCEPTED_LOCKED", "responsibility": "Composition blueprint"}
        ],
    }


def candidate():
    return {
        "cycle_id": "C12",
        "source": {
            "repository": "rtynbirf/example",
            "ref": "main",
            "path": "specs/C12.md",
            "blob_sha": "a" * 40,
        },
        "fields": {"name": "Composition Design Engine", "status": "ACCEPTED"},
    }


class SourceCandidateReconcilerTests(unittest.TestCase):
    def test_reports_match_and_conflict_without_promotion(self):
        before = copy.deepcopy(baseline())
        result = reconcile(before, candidate())
        self.assertEqual([x["result"] for x in result["comparisons"]], ["MATCH", "CONFLICT"])
        self.assertEqual(result["summary"]["match"], 1)
        self.assertEqual(result["summary"]["conflict"], 1)
        self.assertFalse(result["promotion"]["automatic"])
        self.assertFalse(result["promotion"]["canonical"])
        self.assertFalse(result["promotion"]["status_changed"])
        self.assertFalse(result["promotion"]["baseline_mutated"])
        self.assertEqual(before, baseline())

    def test_reports_new_field_when_baseline_is_unknown(self):
        c = candidate()
        c["fields"] = {"outputs": ["Composition Blueprint"]}
        result = reconcile(baseline(), c)
        self.assertEqual(result["comparisons"][0]["result"], "NEW_EVIDENCE")

    def test_two_independent_conflicting_sources_are_preserved_without_winner(self):
        left = candidate()
        left["source"].update({"repository": "rtynbirf/source-a", "path": "corrections/a.json"})
        left["fields"] = {"name": "Composition Design Engine"}
        right = candidate()
        right["source"].update({"repository": "rtynbirf/source-b", "path": "corrections/b.json",
                                "blob_sha": "b" * 40})
        right["fields"] = {"name": "Composition Design System"}
        result = reconcile_sources(baseline(), [left, right])
        self.assertEqual(result["candidate_count"], 2)
        self.assertEqual(result["epistemic_status"], "CONFLICTS_PRESERVED")
        conflict = result["cross_source_comparisons"][0]
        self.assertEqual(conflict["result"], "CROSS_SOURCE_CONFLICT")
        self.assertEqual(
            [item["value"] for item in conflict["observations"]],
            ["Composition Design Engine", "Composition Design System"],
        )
        self.assertEqual(
            [item["source"]["repository"] for item in conflict["observations"]],
            ["rtynbirf/source-a", "rtynbirf/source-b"],
        )
        self.assertIsNone(result["decision"]["winner"])
        self.assertFalse(result["decision"]["source_precedence_applied"])
        self.assertFalse(result["decision"]["values_collapsed"])
        self.assertFalse(result["decision"]["automatic_promotion"])

    def test_two_sources_that_agree_are_reported_without_promotion(self):
        left = candidate()
        right = candidate()
        right["source"].update({"repository": "rtynbirf/source-b", "path": "corrections/b.json",
                                "blob_sha": "b" * 40})
        result = reconcile_sources(baseline(), [left, right])
        self.assertEqual(result["epistemic_status"], "NO_CROSS_SOURCE_CONFLICT_OBSERVED")
        self.assertEqual(
            result["cross_source_comparisons"][0]["result"],
            "CROSS_SOURCE_AGREEMENT",
        )
        self.assertIsNone(result["decision"]["winner"])
        self.assertFalse(result["decision"]["automatic_promotion"])

    def test_source_uncertainty_is_preserved_and_absence_remains_unknown(self):
        left = candidate()
        left["uncertainty"] = {
            "status": "LOW",
            "notes": ["source is a synthetic fixture"],
            "unresolved": ["blob not fetched independently"],
        }
        right = candidate()
        right["source"].update({
            "repository": "rtynbirf/source-b",
            "path": "corrections/b.json",
            "blob_sha": "b" * 40,
        })
        result = reconcile_sources(baseline(), [left, right])
        observations = result["cross_source_comparisons"][0]["observations"]
        self.assertEqual(observations[0]["uncertainty"], left["uncertainty"])
        self.assertEqual(observations[1]["uncertainty"]["status"], "UNKNOWN")
        self.assertEqual(
            result["source_reconciliations"][0]["uncertainty"], left["uncertainty"]
        )

    def test_cli_accepts_two_candidate_files_and_emits_conflict_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            registry_path = root / "registry.json"
            left_path = root / "left.json"
            right_path = root / "right.json"
            registry_path.write_text(json.dumps(baseline()), encoding="utf-8")
            left = candidate()
            left["fields"] = {"name": "Composition Design Engine"}
            right = candidate()
            right["source"].update({
                "repository": "rtynbirf/source-b",
                "path": "corrections/b.json",
                "blob_sha": "b" * 40,
            })
            right["fields"] = {"name": "Composition Design System"}
            left_path.write_text(json.dumps(left), encoding="utf-8")
            right_path.write_text(json.dumps(right), encoding="utf-8")
            output = StringIO()
            with patch("sys.argv", [
                "source_candidate_reconciler.py", "--registry", str(registry_path),
                "--candidate", str(left_path), str(right_path),
            ]), redirect_stdout(output):
                self.assertEqual(main(), 0)
            report = json.loads(output.getvalue())
            self.assertEqual(report["epistemic_status"], "CONFLICTS_PRESERVED")
            self.assertIsNone(report["decision"]["winner"])

    def test_cli_preserves_single_candidate_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            registry_path = root / "registry.json"
            candidate_path = root / "candidate.json"
            registry_path.write_text(json.dumps(baseline()), encoding="utf-8")
            candidate_path.write_text(json.dumps(candidate()), encoding="utf-8")
            output = StringIO()
            with patch("sys.argv", [
                "source_candidate_reconciler.py", "--registry", str(registry_path),
                "--candidate", str(candidate_path),
            ]), redirect_stdout(output):
                self.assertEqual(main(), 0)
            report = json.loads(output.getvalue())
            self.assertEqual(
                report["schema"], "aaps.cycle-source-candidate-reconciliation"
            )

    def test_rejects_non_object_uncertainty(self):
        c = candidate()
        c["uncertainty"] = "high"
        with self.assertRaisesRegex(ValueError, "uncertainty must be an object"):
            reconcile(baseline(), c)

    def test_multi_source_rejects_different_target_cycles(self):
        left = candidate()
        right = candidate()
        right["cycle_id"] = "C13"
        right["source"].update({"repository": "rtynbirf/source-b", "path": "corrections/b.json",
                                "blob_sha": "b" * 40})
        with self.assertRaisesRegex(ValueError, "same cycle"):
            reconcile_sources(baseline(), [left, right])

    def test_multi_source_requires_distinct_provenance(self):
        item = candidate()
        with self.assertRaisesRegex(ValueError, "distinct provenance"):
            reconcile_sources(baseline(), [item, copy.deepcopy(item)])

    def test_rejects_bad_blob_sha(self):
        c = candidate()
        c["source"]["blob_sha"] = "not-a-sha"
        with self.assertRaises(ValueError):
            reconcile(baseline(), c)

    def test_rejects_unknown_cycle_field(self):
        c = candidate()
        c["fields"] = {"canonical": True}
        with self.assertRaises(ValueError):
            reconcile(baseline(), c)

    def test_rejects_canonical_baseline(self):
        b = baseline()
        b["authority"] = "canonical"
        with self.assertRaises(ValueError):
            reconcile(b, candidate())

    def test_rejects_missing_source_locator(self):
        c = candidate()
        del c["source"]["path"]
        with self.assertRaises(ValueError):
            reconcile(baseline(), c)


if __name__ == "__main__":
    unittest.main()
