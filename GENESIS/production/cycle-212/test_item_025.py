import importlib.util
import sys
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("item_025_versioning.py")
SPEC = importlib.util.spec_from_file_location("item025", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


def version(version_id, semver, parent=None, change="initial", **overrides):
    data = {
        "version_id": version_id, "version": semver, "parent_version_id": parent,
        "change_type": change, "summary": f"Version {semver}",
        "content_sha256": "a" * 64, "created_by": "artist-01",
        "created_at": "2026-12-20T12:00:00Z", "status": "draft",
        "evidence": ["change-record:v1"],
    }
    data.update(overrides)
    return data


def brief(**overrides):
    data = {
        "project_id": "GENESIS-PILOT-001",
        "versioning_reviewed": True,
        "artifacts": [
            {"artifact_id": "ASSET-001", "artifact_type": "character-model", "name": "Mira model",
             "versions": [
                 version("V-001", "1.0.0"),
                 version("V-002", "1.0.1", "V-001", "patch"),
                 version("V-003", "1.1.0", "V-002", "minor"),
             ]}
        ],
    }
    data.update(overrides)
    return data


class VersioningTests(unittest.TestCase):
    def test_complete_register_compiles(self):
        result = MODULE.compile_version_register(brief())
        self.assertEqual(result["status"], "READY_FOR_APPROVAL")
        self.assertEqual(result["artifact_count"], 1)
        self.assertEqual(result["version_count"], 3)

    def test_empty_artifacts_blocks(self):
        self.assertEqual(MODULE.compile_version_register(brief(artifacts=[]))["status"], "NEEDS_INPUT")

    def test_unreviewed_register_blocks(self):
        self.assertEqual(MODULE.compile_version_register(brief(versioning_reviewed=False))["status"], "NEEDS_INPUT")

    def test_duplicate_artifact_id_rejected(self):
        data = brief()
        data["artifacts"].append(dict(data["artifacts"][0]))
        with self.assertRaises(ValueError):
            MODULE.compile_version_register(data)

    def test_duplicate_version_id_rejected(self):
        data = brief()
        data["artifacts"][0]["versions"].append(version("V-001", "1.2.0", "V-003", "minor"))
        with self.assertRaises(ValueError):
            MODULE.compile_version_register(data)

    def test_duplicate_semver_rejected(self):
        data = brief()
        data["artifacts"][0]["versions"].append(version("V-004", "1.1.0", "V-003", "patch"))
        with self.assertRaises(ValueError):
            MODULE.compile_version_register(data)

    def test_invalid_semver_rejected(self):
        data = brief()
        data["artifacts"][0]["versions"][0]["version"] = "v1"
        with self.assertRaises(ValueError):
            MODULE.compile_version_register(data)

    def test_invalid_hash_rejected(self):
        data = brief()
        data["artifacts"][0]["versions"][0]["content_sha256"] = "not-a-hash"
        with self.assertRaises(ValueError):
            MODULE.compile_version_register(data)

    def test_unknown_parent_rejected(self):
        data = brief()
        data["artifacts"][0]["versions"][1]["parent_version_id"] = "MISSING"
        with self.assertRaises(ValueError):
            MODULE.compile_version_register(data)

    def test_invalid_patch_bump_rejected(self):
        data = brief()
        data["artifacts"][0]["versions"][1]["version"] = "1.0.2"
        with self.assertRaises(ValueError):
            MODULE.compile_version_register(data)

    def test_initial_version_must_be_root(self):
        data = brief()
        data["artifacts"][0]["versions"][0]["change_type"] = "patch"
        with self.assertRaises(ValueError):
            MODULE.compile_version_register(data)

    def test_multiple_roots_rejected(self):
        data = brief()
        data["artifacts"][0]["versions"].append(version("V-004", "2.0.0"))
        with self.assertRaises(ValueError):
            MODULE.compile_version_register(data)

    def test_cycle_rejected(self):
        data = brief()
        data["artifacts"][0]["versions"][0]["parent_version_id"] = "V-003"
        data["artifacts"][0]["versions"][0]["change_type"] = "major"
        data["artifacts"][0]["versions"][0]["version"] = "2.0.0"
        with self.assertRaises(ValueError):
            MODULE.compile_version_register(data)

    def test_approved_version_requires_approval_fields(self):
        data = brief()
        data["artifacts"][0]["versions"][1]["status"] = "approved"
        with self.assertRaises(ValueError):
            MODULE.compile_version_register(data)

    def test_approved_version_with_evidence_and_attestation(self):
        data = brief()
        v = data["artifacts"][0]["versions"][1]
        v.update(status="approved", approved_by="producer-01", approved_at="2026-12-20T13:00:00Z")
        result = MODULE.compile_version_register(data)
        self.assertEqual(result["approved_version_count"], 1)

    def test_missing_evidence_blocks(self):
        data = brief()
        data["artifacts"][0]["versions"][0]["evidence"] = []
        self.assertEqual(MODULE.compile_version_register(data)["status"], "NEEDS_INPUT")

    def test_order_independent_hash(self):
        data = brief()
        first = MODULE.compile_version_register(data)
        data["artifacts"][0]["versions"].reverse()
        second = MODULE.compile_version_register(data)
        self.assertEqual(first["version_register_sha256"], second["version_register_sha256"])

    def test_approval_locks_register(self):
        data = brief(decision={"status":"APPROVED","approved_by":"producer-01",
                               "approved_at":"2026-12-20T14:00:00Z"})
        self.assertEqual(MODULE.compile_version_register(data)["status"], "LOCKED")


if __name__ == "__main__":
    unittest.main()
