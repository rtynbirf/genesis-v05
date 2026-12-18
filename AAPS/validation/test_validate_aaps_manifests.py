import tempfile
import unittest
from pathlib import Path

from validate_aaps_manifests import validate_documents


class ManifestValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "source").mkdir()
        (self.root / "source/registry.md").write_text("registry", encoding="utf-8")
        (self.root / "source/pipeline.json").write_text("{}", encoding="utf-8")
        (self.root / "artifact.txt").write_text("artifact", encoding="utf-8")
        self.graph = {
            "schema": "aaps.production-dependency-graph",
            "execution_authority": False,
            "scheduling_enabled": False,
            "source_registry": {"path": "source/registry.md", "blob_sha": self.git_blob(self.root / "source/registry.md")},
            "source_genesis": {"path": "source/pipeline.json", "blob_sha": self.git_blob(self.root / "source/pipeline.json")},
            "nodes": [{"id": "A"}, {"id": "B"}],
            "edges": [{"from": "A", "to": "B", "evidence_classes": ["test"]}],
            "gate_instances": [{"product_id": "p1", "gate_ids": ["G0"], "source_statuses": ["PASS"]}],
        }
        self.artifact_map = {
            "schema": "aaps.artifact-ownership-interface-map",
            "records": [{"artifact_id": "a1", "path": "artifact.txt"}],
        }
        self.pipeline = {"products": {"p1": {"gates": {"G0": {"status": "PASS"}}}}}

    def tearDown(self):
        self.temp.cleanup()

    @staticmethod
    def git_blob(path):
        import hashlib
        data = path.read_bytes()
        return hashlib.sha1(b"blob " + str(len(data)).encode() + bytes([0]) + data).hexdigest()

    def errors(self):
        return validate_documents(self.graph, self.artifact_map, self.root, self.pipeline)

    def test_valid_documents_pass(self):
        self.assertEqual([], self.errors())

    def test_duplicate_node_id_fails(self):
        self.graph["nodes"].append({"id": "A"})
        self.assertTrue(any("duplicate node IDs" in e for e in self.errors()))

    def test_dangling_edge_fails(self):
        self.graph["edges"][0]["to"] = "MISSING"
        self.assertTrue(any("dangling edge" in e for e in self.errors()))

    def test_duplicate_edge_pair_fails(self):
        self.graph["edges"].append(dict(self.graph["edges"][0]))
        self.assertTrue(any("duplicate edge pair" in e for e in self.errors()))

    def test_cycle_fails(self):
        self.graph["edges"].append({"from": "B", "to": "A", "evidence_classes": ["test"]})
        self.assertTrue(any("dependency cycle" in e for e in self.errors()))

    def test_execution_authority_cannot_be_enabled(self):
        self.graph["execution_authority"] = True
        self.assertTrue(any("execution_authority" in e for e in self.errors()))

    def test_missing_artifact_fails(self):
        self.artifact_map["records"][0]["path"] = "absent.bin"
        self.assertTrue(any("no repository match" in e for e in self.errors()))

    def test_path_traversal_fails(self):
        self.artifact_map["records"][0]["path"] = "../outside.bin"
        self.assertTrue(any("unsafe repository-relative path" in e for e in self.errors()))

    def test_wildcard_artifact_path_passes(self):
        self.artifact_map["records"][0]["path"] = "*.txt"
        self.assertEqual([], self.errors())

    def test_gate_status_drift_fails(self):
        self.pipeline["products"]["p1"]["gates"]["G0"]["status"] = "BLOCKED"
        self.assertTrue(any("recorded 'PASS', source 'BLOCKED'" in e for e in self.errors()))

    def test_source_blob_drift_fails(self):
        self.graph["source_registry"]["blob_sha"] = "0" * 40
        self.assertTrue(any("source_registry blob SHA mismatch" in e for e in self.errors()))


if __name__ == "__main__":
    unittest.main()
