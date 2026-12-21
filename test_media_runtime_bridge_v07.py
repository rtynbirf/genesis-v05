#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""End-to-end tests for binary media handoff and structural QA in GENESIS v0.7."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

from media_adapters_v07 import (
    BinaryArtifactStore,
    CommandMediaWorker,
    StructuralMediaQAWorker,
    register_media_workers,
)


class Registry:
    def __init__(self):
        self.items = {}

    def register(self, capability, worker, version="1"):
        self.items[capability] = (worker, version)


def fake_ffprobe(root: Path, *, video=True, audio=True, duration="12.5"):
    executable = root / "ffprobe"
    streams = []
    if video:
        streams.append({"codec_type": "video", "width": 1920, "height": 1080})
    if audio:
        streams.append({"codec_type": "audio"})
    payload = {"streams": streams, "format": {"duration": duration}}
    executable.write_text(
        "#!" + sys.executable + "\nimport json\nprint("
        + repr(json.dumps(payload)) + ")\n",
        encoding="utf-8",
    )
    executable.chmod(0o755)
    return str(executable)


class MediaRuntimeBridgeTests(unittest.TestCase):
    def test_command_worker_consumes_verified_runtime_artifact_descriptor(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = BinaryArtifactStore(root / "store")
            source = root / "source.png"
            source.write_bytes(b"source-image")
            descriptor = store.put_file(
                source, artifact_type="image", producer="test-source"
            )
            worker = CommandMediaWorker(
                [
                    sys.executable, "-c",
                    "from pathlib import Path; import sys; "
                    "Path(sys.argv[1]).write_bytes(Path(sys.argv[2]).read_bytes()+b'-animated')",
                    "{output}", "{input}",
                ],
                store, output_name="video", artifact_type="video",
                producer="fake-video-provider",
            )
            result = worker({"image": descriptor, "filename": "result.mp4"})
            self.assertIn("video", result)
            output_path = store.resolve(result["video"])
            self.assertEqual(output_path.read_bytes(), b"source-image-animated")
            self.assertEqual(result["video"]["inputs"], {"image": descriptor["artifact_id"]})

    def test_command_worker_rejects_tampered_binary_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = BinaryArtifactStore(root / "store")
            source = root / "source.wav"
            source.write_bytes(b"audio")
            descriptor = store.put_file(
                source, artifact_type="audio", producer="test-source"
            )
            (store.root / descriptor["uri"]).write_bytes(b"tampered")
            worker = CommandMediaWorker(
                [sys.executable, "-c", "pass", "{output}"],
                store, output_name="video", artifact_type="video",
                producer="fake-provider",
            )
            with self.assertRaisesRegex(ValueError, "integrity"):
                worker({"audio": descriptor})

    def test_structural_qa_worker_returns_machine_verifiable_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = BinaryArtifactStore(root / "store")
            source = root / "master.mp4"
            source.write_bytes(b"not-a-real-video-but-probed-by-fixture")
            descriptor = store.put_file(
                source, artifact_type="video", producer="fake-renderer"
            )
            worker = StructuralMediaQAWorker(
                store, ffprobe=fake_ffprobe(root), require_video=True,
                require_audio=True, min_duration=10,
            )
            result = worker({"master_video": descriptor})["media_qa"]
            self.assertEqual(result["status"], "PASS")
            self.assertEqual(result["artifact_id"], descriptor["artifact_id"])
            self.assertEqual(result["video_streams"], 1)
            self.assertEqual(result["audio_streams"], 1)
            self.assertEqual(result["evidence"], "ffprobe")

    def test_structural_qa_fails_closed_when_required_stream_is_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = BinaryArtifactStore(root / "store")
            source = root / "master.mp4"
            source.write_bytes(b"fixture")
            descriptor = store.put_file(
                source, artifact_type="video", producer="fake-renderer"
            )
            worker = StructuralMediaQAWorker(
                store, ffprobe=fake_ffprobe(root, audio=False),
                require_video=True, require_audio=True,
            )
            result = worker({"master_video": descriptor})["media_qa"]
            self.assertEqual(result["status"], "FAIL")
            self.assertIn("missing audio stream", result["failures"])

    def test_qa_requires_exactly_one_binary_artifact(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = BinaryArtifactStore(root / "store")
            worker = StructuralMediaQAWorker(store)
            with self.assertRaisesRegex(ValueError, "exactly one"):
                worker({"not_media": {"value": "x"}})

    def test_registers_structural_qa_and_only_configured_media_providers(self):
        with tempfile.TemporaryDirectory() as tmp:
            registry = Registry()
            registered = register_media_workers(
                registry, BinaryArtifactStore(Path(tmp) / "store"),
                ffprobe="ffprobe",
            )
            self.assertEqual(
                set(registered),
                {"media.image.generate", "media.qa.structural"},
            )
            self.assertEqual(
                registry.items["media.qa.structural"][1],
                "ffprobe-structural-v1",
            )


    def test_runtime_executes_image_to_video_to_independent_qa(self):
        from operator_space_v06 import GoalSpec
        from planner_v06 import DAGPlanner, ProcessCatalog, ProcessSpec
        from runtime_v06 import ArtifactRegistry, ExecutionEngine, WorkerRegistry

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = BinaryArtifactStore(root / "binary-store")
            ffprobe = fake_ffprobe(root)
            catalog = ProcessCatalog()
            catalog.upsert(
                ProcessSpec("image", (), ("image",), "media.image.generate"),
                "end-to-end media test",
            )
            catalog.upsert(
                ProcessSpec("render", ("image",), ("video",), "media.video.render"),
                "end-to-end media test",
            )
            catalog.upsert(
                ProcessSpec("qa", ("video",), ("media_qa",), "media.qa.structural"),
                "end-to-end media test",
            )
            workers = WorkerRegistry()
            workers.register(
                "media.image.generate",
                CommandMediaWorker(
                    [sys.executable, "-c",
                     "from pathlib import Path; import sys; Path(sys.argv[1]).write_bytes(b'image-frame')",
                     "{output}"],
                    store, output_name="image", artifact_type="image",
                    producer="fixture-image-provider",
                ),
                version="fixture-image-v1",
            )
            workers.register(
                "media.video.render",
                CommandMediaWorker(
                    [sys.executable, "-c",
                     "from pathlib import Path; import sys; Path(sys.argv[1]).write_bytes(Path(sys.argv[2]).read_bytes()+b'-video')",
                     "{output}", "{input}"],
                    store, output_name="video", artifact_type="video",
                    producer="fixture-video-provider",
                ),
                version="fixture-video-v1",
            )
            workers.register(
                "media.qa.structural",
                StructuralMediaQAWorker(store, ffprobe=ffprobe, require_audio=True),
                version="fixture-ffprobe-v1",
            )
            goal = GoalSpec("verified-video", ("media_qa",))
            plan = DAGPlanner(catalog).plan(goal, workers.capabilities)
            run = ExecutionEngine(
                catalog, workers, ArtifactRegistry(root / "json-registry"),
                root / "execution.jsonl",
            ).execute(plan)
            self.assertEqual(run["status"], "ACCEPTED")
            self.assertEqual(
                [run["tasks"][name]["status"] for name in ("image", "render", "qa")],
                ["ACCEPTED", "ACCEPTED", "ACCEPTED"],
            )
            report = run["artifacts"]["artifacts"][-1]["value"]
            self.assertEqual(report["status"], "PASS")
            video = next(
                item["value"] for item in run["artifacts"]["artifacts"]
                if item["name"] == "video"
            )
            image = next(
                item["value"] for item in run["artifacts"]["artifacts"]
                if item["name"] == "image"
            )
            self.assertEqual(video["inputs"], {"image": image["artifact_id"]})
            self.assertEqual(report["artifact_id"], video["artifact_id"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
