from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from capability_completion_v01 import git_blob_sha, validate_registry


class CapabilityCompletionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        for folder in ("src", "tests", "integration"):
            (self.root / folder).mkdir()
        (self.root / "src" / "module.py").write_text("VALUE = 1\n", encoding="utf-8")
        (self.root / "tests" / "test_module.py").write_text("assert True\n", encoding="utf-8")
        (self.root / "integration" / "bridge.py").write_text("from src import module\n", encoding="utf-8")
        self.document = self.valid_document()

    def tearDown(self):
        self.temp.cleanup()

    def ref(self, path):
        return {"path": path, "git_blob_sha": git_blob_sha((self.root / path).read_bytes())}

    def valid_document(self):
        commit = "a" * 40
        return {
            "schema": "genesis.capability-registry",
            "version": "0.1.0",
            "baseline": {"repository": "example/repo", "ref": "main", "commit": commit},
            "capabilities": [{
                "id": "sample",
                "name": "Sample capability",
                "depends_on": [],
                "implementation": {"status": "PRESENT", "evidence": [self.ref("src/module.py")]},
                "tests": {"status": "PRESENT", "evidence": [self.ref("tests/test_module.py")]},
                "integration": {"status": "INTEGRATED", "evidence": [self.ref("integration/bridge.py")]},
                "verification": {
                    "status": "PASS", "workflow": "ci", "run_id": 123,
                    "run_head_sha": commit, "conclusion": "success"
                },
                "note": "fixture",
            }]
        }

    def test_valid_capability_is_complete(self):
        errors, report = validate_registry(self.document, self.root)
        self.assertEqual(errors, [])
        self.assertEqual(report["complete_count"], 1)
        self.assertTrue(report["capabilities"][0]["complete"])

    def test_changed_source_is_rejected_as_stale_evidence(self):
        (self.root / "src" / "module.py").write_text("VALUE = 2\n", encoding="utf-8")
        errors, _ = validate_registry(self.document, self.root)
        self.assertTrue(any("stale evidence" in error for error in errors))

    def test_unknown_dependency_is_rejected(self):
        self.document["capabilities"][0]["depends_on"] = ["missing"]
        errors, _ = validate_registry(self.document, self.root)
        self.assertTrue(any("unknown dependency" in error for error in errors))

    def test_dependency_cycle_is_rejected(self):
        other = json.loads(json.dumps(self.document))
        other["capabilities"][0]["depends_on"] = ["second"]
        second = json.loads(json.dumps(other["capabilities"][0]))
        second["id"] = "second"
        second["depends_on"] = ["sample"]
        other["capabilities"].append(second)
        errors, _ = validate_registry(other, self.root)
        self.assertTrue(any("dependency cycle" in error for error in errors))

    def test_pass_requires_exact_baseline_sha(self):
        self.document["capabilities"][0]["verification"]["run_head_sha"] = "b" * 40
        errors, _ = validate_registry(self.document, self.root)
        self.assertTrue(any("must be bound to baseline.commit" in error for error in errors))

    def test_partial_integration_is_not_complete(self):
        self.document["capabilities"][0]["integration"]["status"] = "PARTIAL"
        errors, report = validate_registry(self.document, self.root)
        self.assertEqual(errors, [])
        self.assertEqual(report["complete_count"], 0)
        self.assertIn("integration:PARTIAL", report["capabilities"][0]["blockers"])

    def test_absent_implementation_cannot_claim_source_files(self):
        self.document["capabilities"][0]["implementation"]["status"] = "ABSENT"
        errors, _ = validate_registry(self.document, self.root)
        self.assertTrue(any("ABSENT implementation cannot carry source evidence" in error for error in errors))

    def test_parent_traversal_is_rejected(self):
        self.document["capabilities"][0]["implementation"]["evidence"][0]["path"] = "../outside.py"
        errors, _ = validate_registry(self.document, self.root)
        self.assertTrue(any("unsafe or invalid repository path" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
