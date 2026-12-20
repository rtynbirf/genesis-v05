import hashlib
import tempfile
import unittest
from pathlib import Path

from media_adapters_v07 import BinaryArtifactStore, CommandMediaWorker


class BinaryArtifactStoreTests(unittest.TestCase):
    def test_content_addressed_publish_and_verify(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "store"
            source = Path(tmp) / "clip.bin"
            source.write_bytes(b"GENESIS-media-payload")
            store = BinaryArtifactStore(root)
            first = store.put_file(source, artifact_type="test", producer="unit-test")
            second = store.put_file(source, artifact_type="test", producer="unit-test")
            self.assertEqual(first, second)
            self.assertTrue(store.verify(first))
            self.assertEqual(first["sha256"], hashlib.sha256(source.read_bytes()).hexdigest())

    def test_rejects_empty_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "empty"
            source.write_bytes(b"")
            with self.assertRaises(ValueError):
                BinaryArtifactStore(Path(tmp) / "store").put_file(
                    source, artifact_type="test", producer="unit-test"
                )

    def test_command_worker_publishes_provider_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = BinaryArtifactStore(Path(tmp) / "store")
            worker = CommandMediaWorker(
                ["python3", "-c", "from pathlib import Path; Path(r'{output}').write_bytes(b'generated')"],
                store, output_name="asset", artifact_type="image", producer="fake-provider",
            )
            result = worker({"prompt": "test", "filename": "frame.png"})
            self.assertIn("asset", result)
            self.assertTrue(store.verify(result["asset"]))
            self.assertEqual(result["asset"]["producer"], "fake-provider")

    def test_command_worker_rejects_missing_output_placeholder(self):
        with tempfile.TemporaryDirectory() as tmp:
            worker = CommandMediaWorker(
                ["python3", "-c", "pass"], BinaryArtifactStore(Path(tmp) / "store"),
                output_name="asset", artifact_type="image", producer="fake-provider",
            )
            with self.assertRaises(ValueError):
                worker({})

    def test_detects_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "clip.bin"
            source.write_bytes(b"original")
            store = BinaryArtifactStore(Path(tmp) / "store")
            descriptor = store.put_file(source, artifact_type="test", producer="unit-test")
            stored = store.root / descriptor["uri"]
            stored.write_bytes(b"tampered")
            self.assertFalse(store.verify(descriptor))


if __name__ == "__main__":
    unittest.main()
