#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Executable integration tests for media_pipeline_v08."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

from media_pipeline_v08 import SCHEMA, run_manifest


class MediaPipelineV08Tests(unittest.TestCase):
    def manifest(self, root):
        ffprobe = root / "ffprobe-fixture"
        payload = {"streams": [
            {"codec_type": "video", "width": 1280, "height": 720},
            {"codec_type": "audio"},
        ], "format": {"duration": "3.0"}}
        ffprobe.write_text(
            "#!" + sys.executable + "\nimport json\nprint("
            + repr(json.dumps(payload)) + ")\n",
            encoding="utf-8",
        )
        ffprobe.chmod(0o755)
        return {
            "schema": SCHEMA,
            "intent": {
                "intent_id": "test-short-film",
                "objective": "produce and verify a video artifact",
                "required_outputs": ["media_qa"],
                "constraints": {"max_parallel": 2},
            },
            "providers": {
                "framegen": {
                    "kind": "image",
                    "version": "fixture-1",
                    "command": [
                        sys.executable, "-c",
                        "from pathlib import Path; import sys; "
                        "Path(sys.argv[1]).write_bytes(b'frame')",
                        "{output}",
                    ],
                    "artifact_type": "image",
                    "output_name": "frame",
                },
                "renderer": {
                    "kind": "video",
                    "version": "fixture-1",
                    "command": [
                        sys.executable, "-c",
                        "from pathlib import Path; import sys; "
                        "Path(sys.argv[1]).write_bytes(Path(sys.argv[2]).read_bytes()+b'-video')",
                        "{output}", "{input}",
                    ],
                    "artifact_type": "video",
                    "output_name": "video",
                },
                "probe": {
                    "kind": "ffprobe", "version": "fixture-1",
                    "executable": str(ffprobe), "require_video": True,
                    "require_audio": True, "min_duration": 2,
                },
            },
            "processes": [
                {"process_id": "make-frame", "requires": [], "produces": ["frame"], "provider": "framegen"},
                {"process_id": "render-video", "requires": ["frame"], "produces": ["video"], "provider": "renderer"},
                {"process_id": "verify-video", "requires": ["video"], "produces": ["media_qa"], "provider": "probe"},
            ],
        }

    def test_manifest_executes_full_intent_to_verified_artifact(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = run_manifest(self.manifest(root), root / "run", retries=0, replans=0)
            self.assertEqual(result["status"], "ACCEPTED")
            self.assertEqual(len(result["attempts"]), 1)
            qa = result["attempts"][0]["run"]["artifacts"]["artifacts"]
            qa_record = next(item for item in qa if item["name"] == "media_qa")
            self.assertEqual(qa_record["value"]["status"], "PASS")
            self.assertEqual(qa_record["value"]["evidence"], "ffprobe")

    def test_unknown_provider_fails_before_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = self.manifest(root)
            manifest["processes"][0]["provider"] = "missing"
            with self.assertRaisesRegex(ValueError, "unknown provider"):
                run_manifest(manifest, root / "run")

    def test_schema_is_mandatory(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "manifest schema"):
                run_manifest({"schema": "wrong"}, Path(tmp) / "run")


if __name__ == "__main__":
    unittest.main()
