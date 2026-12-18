import copy
import unittest

from source_candidate_reconciler import reconcile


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
