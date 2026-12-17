import copy
import json
import unittest
from pathlib import Path

from AAPS.tools.validate_registry import validate_registry


SNAPSHOT = Path(__file__).resolve().parents[1] / "registry" / "reconstruction.snapshot.json"


class RegistrySnapshotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(SNAPSHOT.read_text(encoding="utf-8"))

    def test_committed_snapshot_is_valid_and_explicitly_noncanonical(self):
        self.assertEqual(validate_registry(self.data), [])
        self.assertIs(self.data["canonical"], False)
        self.assertEqual(self.data["status"], "PARTIAL")

    def test_duplicate_cycle_ids_are_rejected(self):
        data = copy.deepcopy(self.data)
        data["cycles"].append(copy.deepcopy(data["cycles"][0]))
        self.assertTrue(any("duplicate cycle id" in e for e in validate_registry(data)))

    def test_unknown_fields_must_be_explicit(self):
        data = copy.deepcopy(self.data)
        data["cycles"][0]["priority"] = ""
        self.assertTrue(any("priority" in e for e in validate_registry(data)))

    def test_proposal_cannot_claim_accepted_status(self):
        data = copy.deepcopy(self.data)
        data["cycles"][-1]["status"] = "ACCEPTED"
        self.assertTrue(any("PROPOSED evidence" in e for e in validate_registry(data)))

    def test_reconstructed_entry_cannot_claim_accepted_status(self):
        data = copy.deepcopy(self.data)
        data["cycles"][0]["status"] = "ACCEPTED"
        self.assertTrue(any("accepted status requires" in e for e in validate_registry(data)))

    def test_proposed_status_requires_proposed_evidence(self):
        data = copy.deepcopy(self.data)
        data["cycles"][-1]["confidence"] = "RECONSTRUCTED"
        self.assertTrue(any("proposed status requires" in e for e in validate_registry(data)))

    def test_malformed_confidence_type_is_rejected(self):
        data = copy.deepcopy(self.data)
        data["cycles"][0]["confidence"] = []
        self.assertTrue(any("confidence" in e for e in validate_registry(data)))

    def test_reported_registration_cannot_be_silently_promoted(self):
        data = copy.deepcopy(self.data)
        data["cycles"][-2]["status"] = "ACCEPTED"
        self.assertTrue(any("registration evidence" in e for e in validate_registry(data)))

    def test_canonical_flag_cannot_be_true(self):
        data = copy.deepcopy(self.data)
        data["canonical"] = True
        self.assertTrue(any("canonical must be false" in e for e in validate_registry(data)))

    def test_malformed_status_type_is_reported_without_crashing(self):
        data = copy.deepcopy(self.data)
        data["cycles"][0]["status"] = []
        self.assertTrue(any("status" in e for e in validate_registry(data)))

    def test_missing_provenance_is_rejected(self):
        data = copy.deepcopy(self.data)
        data["source"]["blob_sha"] = ""
        self.assertTrue(any("source.blob_sha" in e for e in validate_registry(data)))


if __name__ == "__main__":
    unittest.main()
