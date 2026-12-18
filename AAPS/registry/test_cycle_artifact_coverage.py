import copy
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "coverage_validator", ROOT / "AAPS/registry/validate_cycle_artifact_coverage.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class CycleArtifactCoverageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = json.loads((ROOT / "AAPS/architecture/cycle_artifact_coverage.v0.1.0.json").read_text())
        cls.registry = json.loads((ROOT / "AAPS/registry/aaps_cycle_registry_reconstruction.v0.1.0.json").read_text())
        cls.sources = [json.loads((ROOT / x["path"]).read_text()) for x in cls.index["inputs"]]

    def test_repository_coverage_reconciles(self):
        self.assertEqual(MODULE.validate(self.index, self.registry, self.sources), [])

    def test_rejects_inflated_evidence_count(self):
        index = copy.deepcopy(self.index)
        next(x for x in index["cycle_coverage"] if x["cycle"] == "C14")["evidence_records"] += 1
        self.assertTrue(any("C14: expected" in e for e in MODULE.validate(index, self.registry, self.sources)))

    def test_rejects_execution_authority(self):
        index = copy.deepcopy(self.index)
        index["authority"]["execution_authority"] = True
        self.assertTrue(any("execution authority" in e for e in MODULE.validate(index, self.registry, self.sources)))

    def test_rejects_unknown_cycle(self):
        index = copy.deepcopy(self.index)
        index["cycle_coverage"][0]["cycle"] = "Z99"
        self.assertTrue(any("unknown reconstructed cycle" in e for e in MODULE.validate(index, self.registry, self.sources)))


if __name__ == "__main__":
    unittest.main()
