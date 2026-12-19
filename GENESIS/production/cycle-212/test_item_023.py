import importlib.util
import sys
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("item_023_project_structure.py")
SPEC = importlib.util.spec_from_file_location("item023", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


def brief(**overrides):
    data = {
        "project_id": "GENESIS-PILOT-001",
        "project_slug": "genesis-pilot",
        "root_path": "production/workspace",
        "id_prefix": "GEN",
        "structure_reviewed": True,
        "entities": [
            {"entity_type": "character", "local_id": "CHAR-001", "name": "Mira",
             "evidence": ["character-bible:v1"]},
            {"entity_type": "shot", "local_id": "SH-001", "name": "Opening shot",
             "evidence": ["storyboard:v1"]},
        ],
    }
    data.update(overrides)
    return data


class ProjectStructureTests(unittest.TestCase):
    def test_complete_manifest_compiles(self):
        result = MODULE.compile_project_structure(brief())
        self.assertEqual(result["status"], "READY_FOR_APPROVAL")
        self.assertEqual(result["entity_count"], 2)
        self.assertIn("GEN-CHARACTER-CHAR-001", [e["identifier"] for e in result["entities"]])
        self.assertGreater(len(result["directories"]), 10)

    def test_unreviewed_structure_blocks(self):
        self.assertEqual(MODULE.compile_project_structure(brief(structure_reviewed=False))["status"], "NEEDS_INPUT")

    def test_empty_entities_blocks(self):
        self.assertEqual(MODULE.compile_project_structure(brief(entities=[]))["status"], "NEEDS_INPUT")

    def test_path_traversal_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.compile_project_structure(brief(root_path="../outside"))

    def test_absolute_path_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.compile_project_structure(brief(root_path="/etc/project"))

    def test_backslash_path_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.compile_project_structure(brief(root_path="C:\\project"))

    def test_invalid_slug_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.compile_project_structure(brief(project_slug="Bad Name"))

    def test_invalid_prefix_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.compile_project_structure(brief(id_prefix="x"))

    def test_duplicate_local_id_rejected_across_types(self):
        data = brief()
        data["entities"].append({"entity_type": "asset", "local_id": "CHAR-001",
                                 "name": "Duplicate", "evidence": ["asset-register:v1"]})
        with self.assertRaises(ValueError):
            MODULE.compile_project_structure(data)

    def test_case_insensitive_local_id_collision_rejected(self):
        data = brief()
        data["entities"].append({"entity_type": "asset", "local_id": "char-001",
                                 "name": "Case collision", "evidence": ["asset-register:v1"]})
        with self.assertRaises(ValueError):
            MODULE.compile_project_structure(data)

    def test_malformed_local_id_rejected(self):
        data = brief()
        data["entities"][0]["local_id"] = "../escape"
        with self.assertRaises(ValueError):
            MODULE.compile_project_structure(data)

    def test_repeated_path_separator_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.compile_project_structure(brief(root_path="production//workspace"))

    def test_invalid_entity_type_rejected(self):
        data = brief()
        data["entities"][0]["entity_type"] = "unknown"
        with self.assertRaises(ValueError):
            MODULE.compile_project_structure(data)

    def test_missing_evidence_blocks(self):
        data = brief()
        data["entities"][0]["evidence"] = []
        self.assertEqual(MODULE.compile_project_structure(data)["status"], "NEEDS_INPUT")

    def test_display_name_does_not_change_identifier(self):
        first = MODULE.compile_project_structure(brief())
        changed = brief()
        changed["entities"][0]["name"] = "Renamed Mira"
        second = MODULE.compile_project_structure(changed)
        first_id = next(e["identifier"] for e in first["entities"] if e["local_id"] == "CHAR-001")
        second_id = next(e["identifier"] for e in second["entities"] if e["local_id"] == "CHAR-001")
        self.assertEqual(first_id, second_id)

    def test_order_independent_manifest_hash(self):
        data = brief()
        first = MODULE.compile_project_structure(data)
        data["entities"].reverse()
        second = MODULE.compile_project_structure(data)
        self.assertEqual(first["manifest_sha256"], second["manifest_sha256"])

    def test_approval_locks_complete_manifest(self):
        data = brief(decision={"status": "APPROVED", "approved_by": "producer",
                               "approved_at": "2026-12-20T14:00:00Z"})
        self.assertEqual(MODULE.compile_project_structure(data)["status"], "LOCKED")

    def test_incomplete_manifest_cannot_be_locked(self):
        data = brief(entities=[], decision={"status": "APPROVED", "approved_by": "producer",
                                            "approved_at": "2026-12-20T14:00:00Z"})
        self.assertEqual(MODULE.compile_project_structure(data)["status"], "NEEDS_INPUT")


if __name__ == "__main__":
    unittest.main()
