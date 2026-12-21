#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Final Artifact Gate and reproducible run manifest tests (GENESIS v0.7.1).

Guarantees under test:
1. An independent QA report may only unlock a release when it attests the
   exact artifact (content sha256) that is published as the master file.
2. Every terminal run state (BLOCKED / FAILED / REJECTED / RELEASE_CANDIDATE)
   leaves a machine-readable run manifest with a stable manifest_sha256.
3. Repeating the same run with identical intent, process ontology, worker
   versions and providers yields an identical deterministic core and an equal
   manifest_sha256, while run-scoped provenance stays distinct.
"""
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


class FinalArtifactGateTests(unittest.TestCase):
    def build_config(self, root: Path, *, audio=True, qa_on="video") -> dict:
        ffprobe_payload = {
            "streams": [{"codec_type": "video", "width": 1280, "height": 720}]
                       + ([{"codec_type": "audio"}] if audio else []),
            "format": {"duration": "8.0"},
        }
        ffprobe = executable(
            root / "ffprobe",
            "import json; print(" + repr(json.dumps(ffprobe_payload)) + ")",
        )
        processes = [
            {"process_id": "image", "requires": ["prompt"],
             "produces": ["image"], "capability": "media.image.generate"},
            {"process_id": "render", "requires": ["image"],
             "produces": ["video"], "capability": "media.video.render"},
            {"process_id": "qa", "requires": [qa_on],
             "produces": ["media_qa"], "capability": "media.qa.structural"},
        ]
        return {
            "intent": {
                "intent_id": "gate-fixture",
                "objective": "Publish only the file the QA evidence attests",
                "required_outputs": ["video", "media_qa"],
                "constraints": {"initial_artifacts": ["prompt"], "max_parallel": 3},
                "acceptance_criteria": {
                    "media_qa": {"type": "object",
                                 "required_keys": ["status", "artifact_id"]}
                },
            },
            "processes": processes,
            "initial_artifacts": {
                "prompt": {"prompt": "fixture", "filename": "frame.png",
                           "size": "1280x720"}
            },
            "providers": {
                "image_command": [
                    sys.executable, "-c",
                    "from pathlib import Path; import sys; "
                    "Path(sys.argv[1]).write_bytes(b'frame')",
                    "{output}",
                ],
                "video_command": [
                    sys.executable, "-c",
                    "from pathlib import Path; import sys; "
                    "Path(sys.argv[1]).write_bytes(Path(sys.argv[2]).read_bytes()"
                    "+b'-video')",
                    "{output}", "{input}",
                ],
                "ffprobe": ffprobe,
                "require_video": True,
                "require_audio": True,
                "min_duration": 1.0,
            },
            "paths": {},
        }

    def run_config(self, config: dict, root: Path) -> dict:
        config["paths"] = {
            "binary_store": str(root / "binary"),
            "runtime_state": str(root / "runtime"),
            "journal": str(root / "events.jsonl"),
            "release_dir": str(root / "release"),
        }
        return run_pipeline(config)

    def test_qa_evidence_must_attest_the_published_master(self):
        # QA passes, but attests the IMAGE while the release master is the VIDEO:
        # the Final Artifact Gate must reject the run anyway.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = self.run_config(self.build_config(root, qa_on="image"), root)
            self.assertEqual(result["status"], "REJECTED")
            self.assertEqual(result["stage"], "independent_qa")
            self.assertFalse((root / "release" / "release.json").exists())
            self.assertFalse((root / "release" / "final.mp4").exists())
            manifest = json.loads(
                (root / "release" / "run_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["verdict"], "REJECTED")
            self.assertEqual(manifest["stage"], "independent_qa")
            self.assertNotEqual(
                manifest["deterministic"]["independent_qa"]["artifact_id"],
                manifest["deterministic"]["video"]["artifact_id"])

    def test_every_terminal_state_writes_a_run_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            blocked = self.build_config(root)
            blocked["providers"].pop("video_command")
            result = self.run_config(blocked, root)
            self.assertEqual(result["status"], "BLOCKED")
            manifest = json.loads(
                (root / "release" / "run_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["verdict"], "BLOCKED")
            self.assertEqual(manifest["stage"], "planning")
            self.assertTrue(manifest["manifest_sha256"])

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = self.run_config(self.build_config(root, audio=False), root)
            self.assertEqual(result["status"], "REJECTED")
            manifest = json.loads(
                (root / "release" / "run_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["verdict"], "REJECTED")
            self.assertEqual(
                manifest["deterministic"]["independent_qa"]["status"], "FAIL")

    def test_successful_run_manifest_binds_release_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = self.run_config(self.build_config(root), root)
            self.assertEqual(result["status"], "RELEASE_CANDIDATE")
            manifest = json.loads(
                Path(result["run_manifest_path"]).read_text(encoding="utf-8"))
            self.assertEqual(manifest["schema"], "GENESIS-RUN-MANIFEST-1")
            self.assertEqual(manifest["verdict"], "RELEASE_CANDIDATE")
            core = manifest["deterministic"]
            # The manifest records the exact QA attestation and the exact master.
            self.assertEqual(core["independent_qa"]["status"], "PASS")
            self.assertEqual(core["independent_qa"]["artifact_id"],
                             core["video"]["artifact_id"])
            release = json.loads(
                Path(result["release_path"]).read_text(encoding="utf-8"))
            self.assertEqual(release["video"]["sha256"], core["video"]["sha256"])
            # Journal evidence is machine-checkable, not a narrative claim.
            self.assertGreater(manifest["provenance"]["journal"]["events"], 0)

    def test_repeated_run_reproduces_manifest_digest(self):
        with tempfile.TemporaryDirectory() as tmp:
            fixtures = Path(tmp) / "fixtures"
            fixtures.mkdir()
            config = self.build_config(fixtures)
            run_a_root = Path(tmp) / "run-a"
            run_b_root = Path(tmp) / "run-b"
            run_a_root.mkdir()
            run_b_root.mkdir()
            first = self.run_config(config, run_a_root)
            second = self.run_config(config, run_b_root)
            self.assertEqual(first["status"], "RELEASE_CANDIDATE")
            self.assertEqual(second["status"], "RELEASE_CANDIDATE")
            manifest_a = json.loads(
                Path(first["run_manifest_path"]).read_text(encoding="utf-8"))
            manifest_b = json.loads(
                Path(second["run_manifest_path"]).read_text(encoding="utf-8"))
            self.assertEqual(manifest_a["manifest_sha256"],
                             manifest_b["manifest_sha256"])
            self.assertEqual(manifest_a["deterministic"], manifest_b["deterministic"])
            # Provenance stays run-scoped: different runs, same content chain.
            self.assertNotEqual(manifest_a["provenance"]["run_id"],
                                manifest_b["provenance"]["run_id"])
            self.assertNotEqual(manifest_a["provenance"]["journal"]["sha256"],
                                manifest_b["provenance"]["journal"]["sha256"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
