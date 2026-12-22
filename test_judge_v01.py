#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent persisted-release verification and tamper rejection tests."""
import json
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from genesis_pipeline_v07 import run_pipeline
from judge_v01 import verify_release


def executable(path: Path, source: str) -> str:
    path.write_text("#!" + sys.executable + "\n" + source + "\n", encoding="utf-8")
    path.chmod(0o755)
    return str(path)


class IndependentReleaseJudgeTests(unittest.TestCase):
    def make_release(self, root: Path) -> tuple[Path, Path]:
        probe_data = {
            "streams": [{"codec_type": "video", "width": 640, "height": 360}],
            "format": {"duration": "3.0"},
        }
        ffprobe = executable(
            root / "ffprobe",
            "import json; print(" + repr(json.dumps(probe_data)) + ")",
        )
        config = {
            "intent": {
                "intent_id": "judge-fixture",
                "objective": "Produce a verified test master",
                "required_outputs": ["video", "media_qa"],
                "constraints": {"initial_artifacts": ["prompt"]},
                "acceptance_criteria": {
                    "media_qa": {
                        "type": "object",
                        "required_keys": ["status", "artifact_id"],
                        "field_equals": {"status": "PASS"},
                    }
                },
            },
            "processes": [
                {"process_id": "render", "requires": ["prompt"],
                 "produces": ["video"], "capability": "media.video.render"},
                {"process_id": "qa", "requires": ["video"],
                 "produces": ["media_qa"], "capability": "media.qa.structural"},
            ],
            "initial_artifacts": {"prompt": {"prompt": "fixture"}},
            "providers": {
                "video_command": [
                    sys.executable, "-c",
                    "from pathlib import Path; import sys; "
                    "Path(sys.argv[1]).write_bytes(b'verified-master')",
                    "{output}",
                ],
                "ffprobe": ffprobe,
                "require_video": True,
                "min_duration": 1.0,
            },
            "paths": {
                "binary_store": str(root / "binary"),
                "runtime_state": str(root / "runtime"),
                "journal": str(root / "events.jsonl"),
                "release_dir": str(root / "release"),
            },
        }
        result = run_pipeline(config)
        self.assertEqual(result["status"], "RELEASE_CANDIDATE", result)
        self.assertEqual(result["judge_report"]["verdict"], "PASS")
        return root / "release", root / "events.jsonl"

    def test_pipeline_runs_independent_judge_before_accepting_release(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            release_dir, journal = self.make_release(root)
            report = verify_release(release_dir, journal_path=journal)
            self.assertEqual(report["verdict"], "PASS")
            self.assertTrue(all(
                check["verdict"] == "PASS" for check in report["checks"].values()
            ))
            persisted = json.loads((release_dir / "judge_report.json").read_text())
            self.assertEqual(persisted["verdict"], "PASS")

    def test_master_tampering_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            release_dir, journal = self.make_release(root)
            master = release_dir / "final.mp4"
            master.write_bytes(b"tampered-master")
            report = verify_release(release_dir, journal_path=journal)
            self.assertEqual(report["verdict"], "FAIL")
            self.assertIn("master_sha256", report["failed_checks"])

    def test_release_record_tampering_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            release_dir, journal = self.make_release(root)
            path = release_dir / "release.json"
            release = json.loads(path.read_text())
            release["independent_qa"]["status"] = "FAIL"
            path.write_text(json.dumps(release), encoding="utf-8")
            report = verify_release(release_dir, journal_path=journal)
            self.assertEqual(report["verdict"], "FAIL")
            self.assertIn("qa_verdict", report["failed_checks"])
            self.assertIn("provenance_release", report["failed_checks"])

    def test_manifest_digest_tampering_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            release_dir, journal = self.make_release(root)
            path = release_dir / "run_manifest.json"
            manifest = json.loads(path.read_text())
            manifest["deterministic"]["intent"]["objective"] = "rewritten"
            path.write_text(json.dumps(manifest), encoding="utf-8")
            report = verify_release(release_dir, journal_path=journal)
            self.assertEqual(report["verdict"], "FAIL")
            self.assertIn("manifest_digest", report["failed_checks"])

    def test_failed_judge_withdraws_release_and_master(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            probe_data = {
                "streams": [{"codec_type": "video", "width": 640, "height": 360}],
                "format": {"duration": "3.0"},
            }
            ffprobe = executable(
                root / "ffprobe",
                "import json; print(" + repr(json.dumps(probe_data)) + ")",
            )
            config = {
                "intent": {
                    "intent_id": "judge-fail-closed",
                    "objective": "Reject when the independent judge rejects",
                    "required_outputs": ["video", "media_qa"],
                    "constraints": {"initial_artifacts": ["prompt"]},
                    "acceptance_criteria": {
                        "media_qa": {"type": "object",
                                     "required_keys": ["status", "artifact_id"],
                                     "field_equals": {"status": "PASS"}}
                    },
                },
                "processes": [
                    {"process_id": "render", "requires": ["prompt"],
                     "produces": ["video"], "capability": "media.video.render"},
                    {"process_id": "qa", "requires": ["video"],
                     "produces": ["media_qa"], "capability": "media.qa.structural"},
                ],
                "initial_artifacts": {"prompt": {"prompt": "fixture"}},
                "providers": {
                    "video_command": [
                        sys.executable, "-c",
                        "from pathlib import Path; import sys; "
                        "Path(sys.argv[1]).write_bytes(b'master')",
                        "{output}",
                    ],
                    "ffprobe": ffprobe,
                    "require_video": True,
                    "min_duration": 1.0,
                },
                "paths": {
                    "binary_store": str(root / "binary"),
                    "runtime_state": str(root / "runtime"),
                    "journal": str(root / "events.jsonl"),
                    "release_dir": str(root / "release"),
                },
            }
            rejected = {
                "schema": "GENESIS-INDEPENDENT-JUDGE-1",
                "verdict": "FAIL",
                "checks": {},
                "failed_checks": ["forced_test_rejection"],
                "errors": [],
            }
            with patch("genesis_pipeline_v07.verify_release", return_value=rejected):
                result = run_pipeline(config)
            self.assertEqual(result["status"], "REJECTED")
            self.assertEqual(result["stage"], "independent_judge")
            self.assertFalse((root / "release" / "release.json").exists())
            self.assertFalse((root / "release" / "final.mp4").exists())
            manifest = json.loads(
                (root / "release" / "run_manifest.json").read_text(encoding="utf-8")
            )
            self.assertEqual(manifest["verdict"], "REJECTED")
            self.assertEqual(manifest["stage"], "independent_judge")

    def test_journal_tampering_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            release_dir, journal = self.make_release(root)
            with journal.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps({
                    "run_id": "foreign-run", "event": "RUN_FINISHED",
                    "status": "ACCEPTED",
                }) + "\n")
            report = verify_release(release_dir, journal_path=journal)
            self.assertEqual(report["verdict"], "FAIL")
            self.assertIn("journal_digest", report["failed_checks"])
            self.assertIn("journal_run", report["failed_checks"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
