import json
import tempfile
import unittest
from pathlib import Path

from check_source_fingerprints import git_blob_sha, inspect_map


class SourceFingerprintTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "source.md").write_text("original\n", encoding="utf-8")
        self.map_path = self.root / "map.json"
        self.write_map("source.md", git_blob_sha(b"original\n"))

    def tearDown(self):
        self.tmp.cleanup()

    def write_map(self, path, sha):
        data = {
            "schema": "aaps.genesis-cycle-artifact-reconciliation",
            "authority": {"execution_authority": False},
            "records": [{"path": path, "git_blob_sha": sha}],
        }
        self.map_path.write_text(json.dumps(data), encoding="utf-8")

    def test_unchanged_source_passes(self):
        results, errors = inspect_map(self.map_path, self.root)
        self.assertEqual(results, [("source.md", "UNCHANGED")])
        self.assertEqual(errors, [])

    def test_changed_source_fails_closed(self):
        (self.root / "source.md").write_text("edited\n", encoding="utf-8")
        results, errors = inspect_map(self.map_path, self.root)
        self.assertEqual(results, [("source.md", "CHANGED")])
        self.assertTrue(any("CHANGED:" in error for error in errors))

    def test_missing_source_fails_closed(self):
        self.write_map("missing.md", "0" * 40)
        results, errors = inspect_map(self.map_path, self.root)
        self.assertEqual(results, [("missing.md", "MISSING")])
        self.assertTrue(any("MISSING:" in error for error in errors))

    def test_path_traversal_is_rejected(self):
        self.write_map("../outside.md", "0" * 40)
        results, errors = inspect_map(self.map_path, self.root)
        self.assertEqual(results, [])
        self.assertTrue(any("escapes repository" in error for error in errors))

    def test_execution_authority_is_rejected(self):
        data = json.loads(self.map_path.read_text(encoding="utf-8"))
        data["authority"]["execution_authority"] = True
        self.map_path.write_text(json.dumps(data), encoding="utf-8")
        _, errors = inspect_map(self.map_path, self.root)
        self.assertTrue(any("execution_authority" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
