import importlib.util
import sys
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("item_026_storage.py")
SPEC = importlib.util.spec_from_file_location("item026", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


def brief(**overrides):
    data = {
        "project_id": "GENESIS-PILOT-001",
        "storage_reviewed": True,
        "team_member_ids": ["producer-01", "asset-01"],
        "version_ids": ["VER-001"],
        "storage_locations": [
            {"storage_id": "STORE-001", "provider": "Example Object Storage",
             "uri": "s3://production-bucket/genesis", "kind": "object_storage",
             "owner_id": "producer-01", "access_scope": "project",
             "encryption_at_rest": True, "backup_state": "verified",
             "evidence": ["storage-policy:v1", "backup-check:2027-01-05"]}
        ],
        "materials": [
            {"material_id": "MAT-001", "name": "Character source model",
             "category": "source", "storage_id": "STORE-001",
             "locator": "characters/mira/source.blend", "version_id": "VER-001",
             "content_sha256": "a" * 64, "classification": "confidential",
             "retention_policy": "Retain through project archive period",
             "evidence": ["asset-register:v1"]}
        ],
    }
    data.update(overrides)
    return data


class StorageManifestTests(unittest.TestCase):
    def test_complete_manifest_compiles(self):
        result = MODULE.compile_storage_manifest(brief())
        self.assertEqual(result["status"], "READY_FOR_APPROVAL")
        self.assertEqual(result["storage_count"], 1)
        self.assertEqual(result["material_count"], 1)

    def test_empty_storage_blocks(self):
        self.assertEqual(MODULE.compile_storage_manifest(brief(storage_locations=[]))["status"], "NEEDS_INPUT")

    def test_empty_materials_blocks(self):
        self.assertEqual(MODULE.compile_storage_manifest(brief(materials=[]))["status"], "NEEDS_INPUT")

    def test_unreviewed_manifest_blocks(self):
        self.assertEqual(MODULE.compile_storage_manifest(brief(storage_reviewed=False))["status"], "NEEDS_INPUT")

    def test_unknown_storage_owner_rejected(self):
        data = brief()
        data["storage_locations"][0]["owner_id"] = "ghost"
        with self.assertRaises(ValueError):
            MODULE.compile_storage_manifest(data)

    def test_duplicate_storage_id_rejected(self):
        data = brief()
        data["storage_locations"].append(dict(data["storage_locations"][0]))
        with self.assertRaises(ValueError):
            MODULE.compile_storage_manifest(data)

    def test_duplicate_material_id_rejected(self):
        data = brief()
        data["materials"].append(dict(data["materials"][0]))
        with self.assertRaises(ValueError):
            MODULE.compile_storage_manifest(data)

    def test_unknown_storage_reference_rejected(self):
        data = brief()
        data["materials"][0]["storage_id"] = "MISSING"
        with self.assertRaises(ValueError):
            MODULE.compile_storage_manifest(data)

    def test_unknown_version_reference_rejected(self):
        data = brief()
        data["materials"][0]["version_id"] = "MISSING"
        with self.assertRaises(ValueError):
            MODULE.compile_storage_manifest(data)

    def test_confidential_material_rejected_from_public_storage(self):
        data = brief()
        data["storage_locations"][0]["access_scope"] = "public"
        with self.assertRaises(ValueError):
            MODULE.compile_storage_manifest(data)

    def test_restricted_material_rejected_from_public_storage(self):
        data = brief()
        data["materials"][0]["classification"] = "restricted"
        data["storage_locations"][0]["access_scope"] = "public"
        with self.assertRaises(ValueError):
            MODULE.compile_storage_manifest(data)

    def test_invalid_storage_uri_scheme_rejected(self):
        data = brief()
        data["storage_locations"][0]["uri"] = "ftp://example.com/store"
        with self.assertRaises(ValueError):
            MODULE.compile_storage_manifest(data)

    def test_uri_credentials_rejected(self):
        data = brief()
        data["storage_locations"][0]["uri"] = "https://user:pass@example.com/store"
        with self.assertRaises(ValueError):
            MODULE.compile_storage_manifest(data)

    def test_locator_traversal_rejected(self):
        data = brief()
        data["materials"][0]["locator"] = "../outside/file.blend"
        with self.assertRaises(ValueError):
            MODULE.compile_storage_manifest(data)

    def test_absolute_locator_rejected(self):
        data = brief()
        data["materials"][0]["locator"] = "/etc/passwd"
        with self.assertRaises(ValueError):
            MODULE.compile_storage_manifest(data)

    def test_invalid_hash_rejected(self):
        data = brief()
        data["materials"][0]["content_sha256"] = "bad"
        with self.assertRaises(ValueError):
            MODULE.compile_storage_manifest(data)

    def test_missing_version_blocks(self):
        data = brief()
        data["materials"][0]["version_id"] = None
        self.assertEqual(MODULE.compile_storage_manifest(data)["status"], "NEEDS_INPUT")

    def test_missing_version_catalog_blocks(self):
        data = brief(version_ids=[])
        data["materials"][0]["version_id"] = None
        result = MODULE.compile_storage_manifest(data)
        self.assertEqual(result["status"], "NEEDS_INPUT")
        self.assertIn("version_ids", result["missing_fields"])

    def test_version_reference_must_resolve_even_when_catalog_empty(self):
        data = brief(version_ids=[])
        with self.assertRaises(ValueError):
            MODULE.compile_storage_manifest(data)

    def test_backup_state_warns_without_false_pass(self):
        data = brief()
        data["storage_locations"][0]["backup_state"] = "configured"
        result = MODULE.compile_storage_manifest(data)
        self.assertEqual(result["status"], "READY_FOR_APPROVAL")
        self.assertTrue(any("backup" in warning.lower() for warning in result["warnings"]))

    def test_approval_locks_complete_manifest(self):
        data = brief(decision={"status":"APPROVED","approved_by":"producer-01",
                               "approved_at":"2027-01-06T12:00:00Z"})
        self.assertEqual(MODULE.compile_storage_manifest(data)["status"], "LOCKED")

    def test_order_independent_hash(self):
        data = brief()
        first = MODULE.compile_storage_manifest(data)
        data["materials"].reverse()
        second = MODULE.compile_storage_manifest(data)
        self.assertEqual(first["storage_manifest_sha256"], second["storage_manifest_sha256"])


if __name__ == "__main__":
    unittest.main()
