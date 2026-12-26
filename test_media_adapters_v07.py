import hashlib
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from media_adapters_v07 import BinaryArtifactStore, CommandMediaWorker, register_media_workers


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

    def test_concurrent_publication_of_same_digest_is_race_safe(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "clip.bin"
            source.write_bytes(b"same immutable payload" * 4096)
            store = BinaryArtifactStore(root / "store")
            with ThreadPoolExecutor(max_workers=8) as pool:
                descriptors = list(pool.map(
                    lambda _: store.put_file(
                        source, artifact_type="video", producer="parallel-test"
                    ),
                    range(24),
                ))
            self.assertTrue(all(item == descriptors[0] for item in descriptors))
            self.assertTrue(store.verify(descriptors[0]))
            target = store.root / descriptors[0]["uri"]
            sidecar = target.with_suffix(target.suffix + ".json")
            self.assertTrue(sidecar.is_file())
            self.assertEqual(list(target.parent.glob(".artifact-metadata-*")), [])

    def test_corrupt_existing_sidecar_is_never_silently_replaced(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "clip.bin"
            source.write_bytes(b"payload")
            store = BinaryArtifactStore(root / "store")
            descriptor = store.put_file(source, artifact_type="video", producer="test")
            target = store.root / descriptor["uri"]
            sidecar = target.with_suffix(target.suffix + ".json")
            sidecar.write_text('{"tampered": true}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "metadata conflict"):
                store.put_file(source, artifact_type="video", producer="test")
            self.assertEqual(sidecar.read_text(encoding="utf-8"), '{"tampered": true}')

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

    def test_registers_only_configured_capabilities(self):
        class Registry:
            def __init__(self):
                self.items = {}
            def register(self, capability, worker, version="1"):
                self.items[capability] = (worker, version)

        with tempfile.TemporaryDirectory() as tmp:
            registry = Registry()
            registered = register_media_workers(registry, BinaryArtifactStore(Path(tmp) / "store"))
            self.assertEqual(set(registered), {"media.image.generate", "media.qa.structural"})
            self.assertEqual(set(registry.items), {"media.image.generate", "media.qa.structural"})
            self.assertEqual(registry.items["media.image.generate"][1], "z-ai-cli-v2")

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
