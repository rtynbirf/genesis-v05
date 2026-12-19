import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from artifact_registry import ArtifactRegistry


class ArtifactRegistryTests(unittest.TestCase):
    def test_register_and_verify_real_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            artifact = root / "scene.bin"
            artifact.write_bytes(b"GENESIS scene v1")
            registry = ArtifactRegistry(root / "artifacts.jsonl")
            record = registry.register("scene-v1", artifact, "scene", "EVT-1")
            self.assertEqual(record["state"], "CREATED")
            self.assertTrue(registry.verify("scene-v1")["valid"])

    def test_changed_bytes_fail_verification(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            artifact = root / "scene.bin"
            artifact.write_bytes(b"original")
            registry = ArtifactRegistry(root / "artifacts.jsonl")
            registry.register("scene-v1", artifact, "scene")
            artifact.write_bytes(b"tampered")
            result = registry.verify("scene-v1")
            self.assertFalse(result["valid"])
            self.assertEqual(result["verification_state"], "FAIL")

    def test_missing_artifact_is_not_silently_registered(self):
        with tempfile.TemporaryDirectory() as directory:
            registry = ArtifactRegistry(Path(directory) / "artifacts.jsonl")
            with self.assertRaises(FileNotFoundError):
                registry.register("missing", Path(directory) / "absent", "scene")\n\n    def test_multiple_records_are_valid_jsonl(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            first, second = root / "one.bin", root / "two.bin"
            first.write_bytes(b"one")
            second.write_bytes(b"two")
            registry = ArtifactRegistry(root / "artifacts.jsonl")
            registry.register("one", first, "scene")
            registry.register("two", second, "render")
            rows = registry.records()
            self.assertEqual([row["artifact_id"] for row in rows], ["one", "two"])
            self.assertEqual(len((root / "artifacts.jsonl").read_text().splitlines()), 2)


if __name__ == "__main__":
    unittest.main()
