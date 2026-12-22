#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""End-to-end tests for the manifest-driven GENESIS release orchestrator."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

from genesis_pipeline_v07 import run_pipeline


def executable(path: Path, source: str) -> str:
    path.write_text("#!" + sys.executable + "\n" + source + "\n", encoding="utf-8")
    path.chmod(0o755)
    return str(path)


class GenesisPipelineTests(unittest.TestCase):
    def manifest(self, root: Path, *, audio=True):
        ffprobe_payload = {
            "streams": [{"codec_type": "video", "width": 1280, "height": 720}]
                       + ([{"codec_type": "audio"}] if audio else []),
            "format": {"duration": "8.0"},
        }
        ffprobe = executable(
            root / "ffprobe",
            "import json; print(" + repr(json.dumps(ffprobe_payload)) + ")",
        )
        return {
            "intent": {
                "intent_id": "fixture-film",
                "objective": "Produce a structurally verified short film",
                "required_outputs": ["media_qa"],
                "constraints": {
                    "initial_artifacts": ["prompt"],
                    "max_parallel": 3,
                },
                "acceptance_criteria": {
                    "media_qa": {"type": "object", "required_keys": ["status", "artifact_id"]}
                },
            },
            "processes": [
                {"process_id": "image", "requires": ["prompt"],
                 "produces": ["image"], "capability": "media.image.generate"},
                {"process_id": "render", "requires": ["image"],
                 "produces": ["video"], "capability": "media.video.render"},
                {"process_id": "qa", "requires": ["video"],
                 "produces": ["media_qa"], "capability": "media.qa.structural"},
            ],
            "initial_artifacts": {
                "prompt": {"prompt": "A test animation", "filename": "frame.png", "size": "1280x720"}
            },
            "providers": {
                "image_command": [
                    sys.executable, "-c",
                    "from pathlib import Path; import sys; Path(sys.argv[1]).write_bytes(b'frame')",
                    "{output}",
                ],
                "video_command": [
                    sys.executable, "-c",
                    "from pathlib import Path; import sys; "
                    "Path(sys.argv[1]).write_bytes(Path(sys.argv[2]).read_bytes()+b'-video')",
                    "{output}", "{input}",
                ],
                "ffprobe": ffprobe,
                "require_video": True,
                "require_audio": True,
                "min_duration": 1.0,
            },
            "paths": {
                "binary_store": str(root / "binary"),
                "runtime_state": str(root / "runtime"),
                "journal": str(root / "events.jsonl"),
                "release_dir": str(root / "release"),
            },
        }

    def test_intent_to_release_is_one_reproducible_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = run_pipeline(self.manifest(root))
            self.assertEqual(result["status"], "RELEASE_CANDIDATE", result.get("judge_report"))
            self.assertEqual(result["release"]["independent_qa"]["status"], "PASS")
            self.assertEqual(
                result["release"]["task_statuses"],
                {"image": "ACCEPTED", "qa": "ACCEPTED", "render": "ACCEPTED"},
            )
            video = Path(result["video_path"])
            self.assertTrue(video.is_file())
            self.assertEqual(video.read_bytes(), b"frame-video")
            release = json.loads(Path(result["release_path"]).read_text(encoding="utf-8"))
            self.assertEqual(release["video"]["sha256"], result["release"]["video"]["sha256"])
            events = Path(root / "events.jsonl").read_text(encoding="utf-8")
            self.assertIn("RUN_STARTED", events)
            self.assertIn("RUN_FINISHED", events)

    def test_independent_qa_failure_never_publishes_release(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = run_pipeline(self.manifest(root, audio=False))
            self.assertEqual(result["status"], "REJECTED")
            self.assertEqual(result["stage"], "independent_qa")
            self.assertFalse((root / "release" / "release.json").exists())
            self.assertFalse((root / "release" / "final.mp4").exists())

    def test_missing_provider_capability_blocks_before_runtime(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = self.manifest(root)
            manifest["providers"].pop("video_command")
            result = run_pipeline(manifest)
            self.assertEqual(result["status"], "BLOCKED")
            self.assertEqual(result["stage"], "planning")

    def test_qa_pass_for_different_artifact_never_publishes_release(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = run_pipeline(
                self.manifest(root),
                worker_overrides={
                    "media.qa.structural": (
                        lambda inputs: {"media_qa": {
                            "status": "PASS",
                            "artifact_id": "unrelated-artifact",
                        }},
                        "forged-qa-fixture-v1",
                    )
                },
            )
            self.assertEqual(result["status"], "REJECTED")
            self.assertEqual(result["stage"], "independent_qa")
            self.assertIn("does not attest", result["reason"])
            self.assertEqual(result["qa"]["artifact_id"], "unrelated-artifact")
            self.assertFalse((root / "release" / "release.json").exists())
            self.assertFalse((root / "release" / "final.mp4").exists())
            self.assertTrue((root / "release" / "run_manifest.json").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
