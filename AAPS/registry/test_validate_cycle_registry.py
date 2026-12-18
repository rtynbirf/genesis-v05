import copy, json, tempfile, unittest
from pathlib import Path
from validate_cycle_registry import git_blob_sha, validate

class RegistryValidatorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.source = self.root / "source.md"
        self.source.write_text("# reconstructed source\n", encoding="utf-8")
        self.registry = {
            "schema":"aaps.master-cycle-registry-reconstruction",
            "schema_version":"0.1.0",
            "authority":"non_canonical_reconstruction",
            "canonical_registry_found":False,
            "execution_authority":False,
            "source":{"path":"source.md","blob_sha":git_blob_sha(self.source.read_bytes()),
                      "evidence_class":"HISTORICAL_RECONSTRUCTION"},
            "cycles":[
                {"id":"C12","status":"ACCEPTED_LOCKED","responsibility":"Composition","evidence":"source §1","implementation":"UNKNOWN"},
                {"id":"C14","status":"ACCEPTED","responsibility":"Animatic","evidence":"source §2","implementation":"UNKNOWN"}],
            "dependency_contours":[{"from":"C12","to":["C14"],"relation":"constraint",
                "evidence_class":"HISTORICAL_RECONSTRUCTION","executable":False}],
            "non_inferences":["not canonical"],
            "reconciliation_requirements":["locate original"]
        }

    def tearDown(self):
        self.tmp.cleanup()

    def test_valid_reconstruction(self):
        self.assertEqual(validate(self.registry, self.root), [])

    def test_rejects_source_tampering(self):
        self.source.write_text("# changed source\n", encoding="utf-8")
        self.assertTrue(any("blob SHA mismatch" in e for e in validate(self.registry, self.root)))

    def test_rejects_duplicate_cycle_ids(self):
        d=copy.deepcopy(self.registry); d["cycles"].append(copy.deepcopy(d["cycles"][0]))
        self.assertTrue(any("duplicate cycle id" in e for e in validate(d, self.root)))

    def test_rejects_unknown_dependency_endpoint(self):
        d=copy.deepcopy(self.registry); d["dependency_contours"][0]["to"]=["C99"]
        self.assertTrue(any("unknown target" in e for e in validate(d, self.root)))

    def test_rejects_executable_reconstructed_edge(self):
        d=copy.deepcopy(self.registry); d["dependency_contours"][0]["executable"]=True
        self.assertTrue(any("must not be executable" in e for e in validate(d, self.root)))

    def test_rejects_canonical_promotion_without_evidence(self):
        d=copy.deepcopy(self.registry); d["canonical_registry_found"]=True
        self.assertTrue(any("must remain false" in e for e in validate(d, self.root)))

if __name__ == "__main__":
    unittest.main()
