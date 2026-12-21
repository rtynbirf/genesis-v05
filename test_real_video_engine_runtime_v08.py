#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for the GENESIS v0.8 real-video-engine runtime bridge."""
import json
import tempfile
import unittest
from pathlib import Path

from media_adapters_v07 import BinaryArtifactStore
from real_video_engine_runtime_v08 import RealVideoEngineWorker, register_real_video_engine_workers


class Registry:
    def __init__(self):
        self.items = {}

    def register(self, capability, worker, version="1"):
        self.items[capability] = (worker, version)


class RealVideoEngineRuntimeTests(unittest.TestCase):
    def fixture(self, root: Path, report=None):
        apo = root / "apo-chemu"
        scripts = apo / "scripts"
        scripts.mkdir(parents=True)
        output = apo / "assets/release/episode-test/qc"
        output.mkdir(parents=True)
        report_path = output / "ep002_master_16x9_v1_verify.json"
        payload = report if report is not None else {"checks": {"duration": {"ok": True}, "audio_stream": True}}
        engine = scripts / "real_video_engine.py"
        engine.write_text(
            "import json, pathlib, sys\n"
            f"p = pathlib.Path({str(report_path)!r})\n"
            "p.parent.mkdir(parents=True, exist_ok=True)\n"
            f"p.write_text(json.dumps({payload!r}), encoding='utf-8')\n",
            encoding="utf-8",
        )
        return engine, report_path

    def test_verify_stage_publishes_verified_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            engine, report = self.fixture(root)
            store = BinaryArtifactStore(root / "binary")
            worker = RealVideoEngineWorker(engine, store, stage="verify", timeout_seconds=30)
            result = worker({"config": {"episode_dir": "episode-test"}})
            descriptor = result["outputs"]["verification_report"]
            self.assertTrue(store.verify(descriptor))
            self.assertEqual(result["stage"], "verify")
            self.assertIn("audio_stream", json.loads(store.resolve(descriptor).read_text())["checks"])

    def test_verify_stage_fails_closed_on_failed_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            engine, _ = self.fixture(root, {"checks": {"duration": {"ok": False}}})
            worker = RealVideoEngineWorker(engine, BinaryArtifactStore(root / "binary"),
                                           stage="verify", timeout_seconds=30)
            with self.assertRaisesRegex(RuntimeError, "VERIFY failed"):
                worker({"config": {"episode_dir": "episode-test"}})

    def test_verify_stage_fails_closed_on_nested_frame_verdict(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            engine, _ = self.fixture(
                root, {"checks": {"frames": {"ok_blank": True, "ok_flash": False}}}
            )
            worker = RealVideoEngineWorker(
                engine, BinaryArtifactStore(root / "binary"),
                stage="verify", timeout_seconds=30,
            )
            with self.assertRaisesRegex(RuntimeError, "frames.ok_flash"):
                worker({"config": {"episode_dir": "episode-test"}})

    def test_verify_stage_fails_closed_when_report_has_no_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            engine, _ = self.fixture(root, {"checks": {}})
            worker = RealVideoEngineWorker(
                engine, BinaryArtifactStore(root / "binary"),
                stage="verify", timeout_seconds=30,
            )
            with self.assertRaisesRegex(RuntimeError, "no check evidence"):
                worker({"config": {"episode_dir": "episode-test"}})

    def test_verify_stage_fails_closed_on_check_without_verdict(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            engine, _ = self.fixture(root, {"checks": {"frames": {"sampled": 40}}})
            worker = RealVideoEngineWorker(
                engine, BinaryArtifactStore(root / "binary"),
                stage="verify", timeout_seconds=30,
            )
            with self.assertRaisesRegex(RuntimeError, "without explicit verdicts"):
                worker({"config": {"episode_dir": "episode-test"}})

    def test_rejects_unsafe_episode_identifier_before_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            engine, _ = self.fixture(root)
            worker = RealVideoEngineWorker(engine, BinaryArtifactStore(root / "binary"),
                                           stage="verify")
            with self.assertRaisesRegex(ValueError, "safe episode"):
                worker({"config": {"episode_dir": "../outside"}})

    def test_registration_exposes_stage_and_mode_capabilities(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            engine, _ = self.fixture(root)
            registry = Registry()
            registered = register_real_video_engine_workers(
                registry, BinaryArtifactStore(root / "binary"), engine,
                modes=("master", "animatic"), timeout_seconds=30,
            )
            self.assertIn("production.real_video_engine.verify.master", registered)
            self.assertIn("production.real_video_engine.assemble.animatic", registered)
            self.assertNotIn("production.real_video_engine.package.animatic", registered)
            self.assertEqual(set(registered), set(registry.items))


if __name__ == "__main__":
    unittest.main(verbosity=2)
