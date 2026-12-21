#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS One Run on real media (no fixtures, no stubs).

One complete production run where the providers are real commands:
  - image:   ffmpeg color source -> real PNG
  - video:   real x264 encode of the image with a real AAC audio track
  - QA:      real ffprobe against the encoded master
This is the first end-to-end proof of the Intent -> DAG -> Runtime -> Media ->
Independent QA -> Final Artifact chain on actual binary media, executed by the
same pipeline that production uses. It does not touch the paused А ПОЧЕМУ?
production materials (РШ-027): all files are synthetic test media.
"""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from genesis_pipeline_v07 import run_pipeline

FFMPEG = shutil.which("ffmpeg")
FFPROBE = shutil.which("ffprobe")


@unittest.skipUnless(FFMPEG and FFPROBE, "real ffmpeg/ffprobe are required")
class OneRunRealMediaTests(unittest.TestCase):
    def manifest(self, root: Path) -> dict:
        return {
            "intent": {
                "intent_id": "one-run-real-media",
                "objective": "Encode a real short clip and verify it independently",
                "required_outputs": ["video", "media_qa"],
                "constraints": {"initial_artifacts": ["prompt"], "max_parallel": 2},
                "acceptance_criteria": {
                    "media_qa": {
                        "type": "object",
                        "required_keys": ["status", "artifact_id"],
                        "field_equals": {"status": "PASS"},
                    }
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
                "prompt": {"prompt": "solid color slate", "filename": "frame.png",
                           "size": "320x180"}
            },
            "providers": {
                "image_command": [
                    FFMPEG, "-nostdin", "-v", "error", "-y",
                    "-f", "lavfi", "-i", "color=c=steelblue:s=320x180:d=1",
                    "-frames:v", "1", "-c:v", "png", "-f", "image2", "{output}",
                ],
                "video_command": [
                    FFMPEG, "-nostdin", "-v", "error", "-y",
                    "-loop", "1", "-i", "{input_image}",
                    "-f", "lavfi", "-i", "sine=frequency=440:duration=2",
                    "-t", "2", "-r", "25",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-shortest", "-f", "mp4", "{output}",
                ],
                "ffprobe": FFPROBE,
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

    def probe(self, path: Path) -> dict:
        import subprocess
        proc = subprocess.run(
            [FFPROBE, "-v", "error", "-show_streams", "-show_format",
             "-of", "json", str(path)],
            capture_output=True, text=True, timeout=60, check=True,
        )
        return json.loads(proc.stdout)

    def test_one_run_intent_to_verified_master_on_real_media(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = run_pipeline(self.manifest(root))
            self.assertEqual(result["status"], "RELEASE_CANDIDATE",
                             msg=json.dumps(result, default=str)[:2000])
            video = Path(result["video_path"])
            self.assertTrue(video.is_file())
            # The published master is a real playable H.264/AAC file.
            data = self.probe(video)
            codecs = {s["codec_type"]: s.get("codec_name")
                      for s in data.get("streams", [])}
            self.assertEqual(codecs.get("video"), "h264")
            self.assertEqual(codecs.get("audio"), "aac")
            self.assertGreaterEqual(
                float(data["format"]["duration"]), 1.0)
            # release.json and run_manifest.json agree on the exact content.
            release = json.loads(
                Path(result["release_path"]).read_text(encoding="utf-8"))
            manifest = json.loads(
                Path(result["run_manifest_path"]).read_text(encoding="utf-8"))
            self.assertEqual(release["independent_qa"]["status"], "PASS")
            self.assertEqual(release["video"]["sha256"],
                             manifest["deterministic"]["video"]["sha256"])
            self.assertEqual(manifest["verdict"], "RELEASE_CANDIDATE")
            self.assertEqual(
                manifest["deterministic"]["independent_qa"]["status"], "PASS")
            # QA evidence is bound to the published master by content hash.
            self.assertEqual(
                manifest["deterministic"]["independent_qa"]["artifact_id"],
                manifest["deterministic"]["video"]["artifact_id"])
            self.assertEqual(
                manifest["deterministic"]["task_results"]["qa"]["status"],
                "ACCEPTED")
            # Journal backs the manifest with machine events.
            self.assertGreater(manifest["provenance"]["journal"]["events"], 0)

    def test_failed_real_qa_blocks_release_and_leaves_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            config = self.manifest(root)
            # Demand audio, but render a silent video: real ffprobe must fail it.
            config["providers"]["video_command"] = [
                FFMPEG, "-nostdin", "-v", "error", "-y",
                "-loop", "1", "-i", "{input_image}",
                "-t", "2", "-r", "25",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-f", "mp4", "{output}",
            ]
            result = run_pipeline(config)
            # Merged QA verdict gate: a FAIL verdict is rejected by the runtime
            # acceptance itself, so the run can never reach the release stage.
            self.assertEqual(result["status"], "FAILED")
            self.assertEqual(result["stage"], "runtime")
            self.assertFalse((root / "release" / "release.json").exists())
            self.assertFalse((root / "release" / "final.mp4").exists())
            manifest = json.loads(
                (root / "release" / "run_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["verdict"], "FAILED")
            self.assertEqual(
                manifest["deterministic"]["task_results"]["qa"]["status"], "FAILED")
            # Evidence of the rejection stays in the durable journal.
            journal = (root / "events.jsonl").read_text(encoding="utf-8")
            self.assertIn("field verdict mismatch", journal)
            # No QA report artifact was ever accepted into the registry.
            registered = [item["name"]
                          for item in manifest["deterministic"]["artifact_graph"]]
            self.assertNotIn("media_qa", registered)


if __name__ == "__main__":
    unittest.main(verbosity=2)
