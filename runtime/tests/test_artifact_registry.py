import json
import os
import subprocess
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
                registry.register("missing", Path(directory) / "absent", "scene")

    def test_cli_requires_real_producing_event_and_checks_link(self):
        runtime = Path(__file__).resolve().parents[1]
        cli = runtime / "genesis_runtime_cli.py"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            event_ledger = root / "events.jsonl"
            artifact_ledger = root / "artifacts.jsonl"
            artifact = root / "scene.bin"
            artifact.write_bytes(b"scene bytes")
            common = [sys.executable, str(cli), "--ledger", str(event_ledger),
                      "--artifact-ledger", str(artifact_ledger)]
            missing = subprocess.run(
                common + ["register-artifact", "--id", "scene", "--path", str(artifact),
                          "--kind", "scene", "--event-id", "EVT-MISSING"],
                capture_output=True, text=True)
            self.assertNotEqual(missing.returncode, 0)
            event = {
                "event_id": "EVT-1", "process_id": "P-1", "operator": "EMERGE",
                "occurred_at": "2026-12-19T00:00:00+00:00", "subject": "scene",
                "cause_or_trigger": "test", "context": "integration test",
                "outputs": [str(artifact)], "verification_state": "UNKNOWN"
            }
            appended = subprocess.run(common + ["append"], input=json.dumps(event),
                                      capture_output=True, text=True)
            self.assertEqual(appended.returncode, 0, appended.stderr)
            registered = subprocess.run(
                common + ["register-artifact", "--id", "scene", "--path", str(artifact),
                          "--kind", "scene", "--event-id", "EVT-1"],
                capture_output=True, text=True)
            self.assertEqual(registered.returncode, 0, registered.stderr)
            verified = subprocess.run(common + ["verify-artifact", "--id", "scene"],
                                      capture_output=True, text=True)
            self.assertEqual(verified.returncode, 0, verified.stderr)
            self.assertTrue(json.loads(verified.stdout)["event_link_valid"])\n            self.assertTrue(json.loads(verified.stdout)["event_graph_sha256_valid"])\n            # Keep the event ID but mutate its context: the pinned graph commitment must fail.\n            changed = dict(event, context="changed after artifact registration")\n            event_ledger.write_text(json.dumps(changed) + "\\n", encoding="utf-8")\n            rejected = subprocess.run(common + ["verify-artifact", "--id", "scene"],\n                                      capture_output=True, text=True)\n            self.assertEqual(rejected.returncode, 2)\n            self.assertFalse(json.loads(rejected.stdout)["event_graph_sha256_valid"])

    def test_multiple_records_are_valid_jsonl(self):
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
