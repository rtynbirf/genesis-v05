import hashlib
import subprocess
import traceback
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from media_adapters_v07 import BinaryArtifactStore, CommandMediaWorker, register_media_workers, verify_media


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

    def test_command_worker_omits_raw_provider_output_on_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            worker = CommandMediaWorker(
                [
                    "python3", "-c",
                    "import sys; sys.stdout.write('private-stdout-sentinel'); "
                    "sys.stderr.write('private-stderr-sentinel'); sys.exit(7)",
                    "{output}",
                ],
                BinaryArtifactStore(Path(tmp) / "store"),
                output_name="asset", artifact_type="image", producer="fake-provider",
            )
            with self.assertRaises(RuntimeError) as caught:
                worker({})
            message = str(caught.exception)
            self.assertNotIn("private-stdout-sentinel", message)
            self.assertNotIn("private-stderr-sentinel", message)
            self.assertIn("stdout_bytes=", message)
            self.assertIn("stderr_bytes=", message)

    def test_command_worker_timeout_omits_command_and_captured_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            worker = CommandMediaWorker(
                ["python3", "-c", "pass", "{output}"],
                BinaryArtifactStore(Path(tmp) / "store"),
                output_name="asset", artifact_type="image", producer="fake-provider",
            )
            timeout = subprocess.TimeoutExpired(
                cmd=["python3", "--prompt", "private-prompt-sentinel"],
                timeout=1, output="private-stdout-sentinel",
                stderr="private-stderr-sentinel",
            )
            with patch("media_adapters_v07.subprocess.run", side_effect=timeout):
                with self.assertRaises(RuntimeError) as caught:
                    worker({})
            message = str(caught.exception)
            for secret in (
                "private-prompt-sentinel", "private-stdout-sentinel",
                "private-stderr-sentinel",
            ):
                self.assertNotIn(secret, message)

    def test_ffprobe_failure_omits_raw_stderr(self):
        with tempfile.TemporaryDirectory() as tmp:
            media = Path(tmp) / "clip.mp4"
            media.write_bytes(b"not-a-real-video")
            completed = type("Completed", (), {
                "returncode": 1, "stdout": "", "stderr": "private-ffprobe-sentinel"
            })()
            with patch("media_adapters_v07.subprocess.run", return_value=completed):
                with self.assertRaises(RuntimeError) as caught:
                    verify_media(media)
            self.assertNotIn("private-ffprobe-sentinel", str(caught.exception))
            self.assertIn("stderr_bytes=", str(caught.exception))

    def test_ffprobe_invalid_json_omits_raw_stdout_from_traceback(self):
        with tempfile.TemporaryDirectory() as tmp:
            media = Path(tmp) / "clip.mp4"
            media.write_bytes(b"not-a-real-video")
            completed = type("Completed", (), {
                "returncode": 0,
                "stdout": "{private-json-sentinel",
                "stderr": "",
            })()
            with patch("media_adapters_v07.subprocess.run", return_value=completed):
                with self.assertRaises(ValueError) as caught:
                    verify_media(media)
            rendered = "".join(traceback.format_exception(caught.exception))
            self.assertNotIn("private-json-sentinel", rendered)
            self.assertTrue(caught.exception.__suppress_context__)

    def test_ffprobe_timeout_omits_captured_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            media = Path(tmp) / "clip.mp4"
            media.write_bytes(b"not-a-real-video")
            timeout = subprocess.TimeoutExpired(
                cmd=["ffprobe", "--private", "private-arg-sentinel"],
                timeout=60, output="private-stdout-sentinel",
                stderr="private-stderr-sentinel",
            )
            with patch("media_adapters_v07.subprocess.run", side_effect=timeout):
                with self.assertRaises(RuntimeError) as caught:
                    verify_media(media)
            message = str(caught.exception)
            for secret in ("private-arg-sentinel", "private-stdout-sentinel", "private-stderr-sentinel"):
                self.assertNotIn(secret, message)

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
