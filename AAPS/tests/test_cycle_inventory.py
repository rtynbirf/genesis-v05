import copy
import json
import unittest
from pathlib import Path
from AAPS.tools.validate_cycle_inventory import validate_inventory

PATH = Path(__file__).resolve().parents[1] / "registry" / "cycle_contract_inventory.v0.1.0.json"

class CycleInventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(PATH.read_text(encoding="utf-8"))

    def test_inventory_is_valid_and_noncanonical(self):
        self.assertEqual(validate_inventory(self.data), [])
        self.assertIs(self.data["canonical"], False)

    def test_all_edges_reference_known_cycles(self):
        ids = {x["id"] for x in self.data["cycles"]}
        self.assertTrue(all(e["from"] in ids and e["to"] in ids for e in self.data["dependency_edges"]))

    def test_edges_cannot_be_executable(self):
        data = copy.deepcopy(self.data)
        data["dependency_edges"][0]["executable"] = True
        self.assertTrue(any("non-executable" in e for e in validate_inventory(data)))

    def test_unknown_contract_cannot_be_promoted(self):
        data = copy.deepcopy(self.data)
        data["dependency_edges"][0]["contract"] = "v1"
        self.assertTrue(any("edge contract must remain UNKNOWN" in e for e in validate_inventory(data)))

    def test_proposal_cannot_be_accepted(self):
        data = copy.deepcopy(self.data)
        data["cycles"][-1]["status"] = "ACCEPTED"
        self.assertTrue(any("proposal cannot claim" in e for e in validate_inventory(data)))

    def test_missing_dossier_is_rejected(self):
        data = copy.deepcopy(self.data)
        data["cycles"][0]["dossier"] = "AAPS/cycles/DOES_NOT_EXIST.md"
        self.assertTrue(any("dossier does not exist" in e for e in validate_inventory(data)))

    def test_path_traversal_dossier_is_rejected(self):
        data = copy.deepcopy(self.data)
        data["cycles"][0]["dossier"] = "../../outside.md"
        self.assertTrue(any("escapes repository root" in e for e in validate_inventory(data)))

    def test_dependency_cycle_is_rejected(self):
        data = copy.deepcopy(self.data)
        data["dependency_edges"].append({
            "from": "C14", "to": "C12", "rationale": "test cycle",
            "evidence_class": "RECONSTRUCTED", "executable": False, "contract": "UNKNOWN"
        })
        self.assertTrue(any("directed cycle" in e for e in validate_inventory(data)))

    def test_duplicate_cycle_id_rejected(self):
        data = copy.deepcopy(self.data)
        data["cycles"].append(copy.deepcopy(data["cycles"][0]))
        self.assertTrue(any("duplicate cycle id" in e for e in validate_inventory(data)))

if __name__ == "__main__":
    unittest.main()
