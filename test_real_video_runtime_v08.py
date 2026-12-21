#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import sys
import tempfile
import unittest
from pathlib import Path

from media_adapters_v07 import BinaryArtifactStore
from real_video_runtime_v08 import ProductionRejected, RealVideoEngineWorker


PASS = {
    "checks": {
        "duration": {"ok": True, "duration_s": 12.4, "target_s": 12.0},
        "frames": {"ok_blank": True, "ok_flash": True, "blank_pct": 0.0, "sampled": 120},
        "audio_stream": True,
        "loudness": {"ok": True, "input_i": -17.8, "input_tp": -6.2},
    }
}


def make_fixture(root: Path, report: dict):
    script = root / "scripts" / "fake_engine.py"
    script.parent.mkdir(parents=True)
    script.write_text(
        "import json, pathlib, sys\n"
        "cfg=json.loads(pathlib.Path(sys.argv[1]).read_text())\n"
        "ep=cfg['episode_dir']\n"
        "rel=pathlib.Path('assets/release')/ep\n"
        "(rel/'qc').mkdir(parents=True, exist_ok=True)\n"
        "(rel/'ep002_master_16x9_v1.mp4').write_bytes(b'fake-mp4')\n"
        "(rel/'qc'/'ep002_master_16x9_v1_verify.json').write_text("
        + repr(json.dumps(report)) + ")\n",
        encoding="utf-8",
    )
    config = root / "episodes" / "episode.json"
    config.parent.mkdir(parents=True)
    config.write_text(json.dumps({"episode_dir": "episode-001"}), encoding="utf-8")
    return script, config


class RealVideoRuntimeTests(unittest.TestCase):
    def test_runs_existing_engine_and_publishes_master_and_verify_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script, config = make_fixture(root, PASS)
            store = BinaryArtifactStore(root / "binary")
            worker = RealVideoEngineWorker(script, root, store)
            result = worker({"config_path": str(config)})
            self.assertEqual(result["production_status"], "PASS")
            self.assertTrue(store.verify(result["master_video"]))
            self.assertTrue(store.verify(result["production_verify"]))
            self.assertEqual(result["master_video"]["artifact_type"], "video/master")

    def test_verify_failure_never_publishes_a_master(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            failed = json.loads(json.dumps(PASS))
            failed["checks"]["frames"]["ok_flash"] = False
            script, config = make_fixture(root, failed)
            store = BinaryArtifactStore(root / "binary")
            worker = RealVideoEngineWorker(script, root, store)
            with self.assertRaises(ProductionRejected):
                worker({"config_path": str(config)})
            self.assertFalse((root / "binary").exists() and list((root / "binary").rglob("*.mp4")))

    def test_loudnorm_parse_fail_never_opens_the_gate(self):
        """The engine's fail-open note (\"loudnorm parse fail\", ok=True) is missing
        evidence: the adapter must reject it, not trust the verdict flag."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            unmeasured = json.loads(json.dumps(PASS))
            unmeasured["checks"]["loudness"] = {"note": "loudnorm parse fail", "ok": True}
            script, config = make_fixture(root, unmeasured)
            store = BinaryArtifactStore(root / "binary")
            worker = RealVideoEngineWorker(script, root, store)
            with self.assertRaisesRegex(ProductionRejected, "loudness"):
                worker({"config_path": str(config)})
            self.assertFalse(list((root / "binary").rglob("*.mp4")))

    def test_verdicts_without_measurements_are_missing_evidence(self):
        """A bare ok=True verdict (no duration_s, no blank_pct) proves nothing."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bare = json.loads(json.dumps(PASS))
            bare["checks"]["duration"] = {"ok": True}
            bare["checks"]["frames"] = {"ok_blank": True, "ok_flash": True}
            script, config = make_fixture(root, bare)
            store = BinaryArtifactStore(root / "binary")
            worker = RealVideoEngineWorker(script, root, store)
            with self.assertRaisesRegex(ProductionRejected, "measured evidence"):
                worker({"config_path": str(config)})
            self.assertFalse(list((root / "binary").rglob("*.mp4")))

    def test_rejects_config_outside_approved_project_root(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as outside:
            root, other = Path(tmp), Path(outside)
            script, _ = make_fixture(root, PASS)
            config = other / "episode.json"
            config.write_text(json.dumps({"episode_dir": "escape"}), encoding="utf-8")
            worker = RealVideoEngineWorker(script, root, BinaryArtifactStore(root / "binary"))
            with self.assertRaisesRegex(ValueError, "inside project_root"):
                worker({"config_path": str(config)})

    def test_rejects_unsafe_episode_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script, config = make_fixture(root, PASS)
            config.write_text(json.dumps({"episode_dir": "../escape"}), encoding="utf-8")
            worker = RealVideoEngineWorker(script, root, BinaryArtifactStore(root / "binary"))
            with self.assertRaisesRegex(ValueError, "safe single"):
                worker({"config_path": str(config)})


if __name__ == "__main__":
    unittest.main(verbosity=2)
