#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations

import hashlib
import json
import py_compile
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from media_adapters_v07 import BinaryArtifactStore
from planner_v06 import DAGPlanner, ProcessCatalog
from real_video_runtime_worker import (
    FinalMasterQAWorker,
    RealVideoEngineWorker,
    RealVideoPackageWorker,
    register_real_video_workers,
    register_real_video_processes,
    make_real_video_intent,
)


class RealVideoRuntimeWorkerTests(unittest.TestCase):
    def test_engine_script_compiles_under_ci_python(self):
        engine = Path(__file__).parent / "GENESIS/production/apo-chemu/scripts/real_video_engine.py"
        with tempfile.TemporaryDirectory() as tmp:
            py_compile.compile(str(engine), cfile=str(Path(tmp) / "engine.pyc"), doraise=True)

    def test_intent_requires_explicit_screenplay_and_production_approvals(self):
        intent = make_real_video_intent("episode-1", "Produce a verified cartoon master")
        self.assertEqual(
            set(intent["required_approvals"]),
            {"approved_screenplay", "production_authorization"},
        )
        self.assertEqual(
            intent["acceptance_criteria"]["media_qa"]["field_equals"]["status"],
            "PASS",
        )

    def test_engine_worker_runs_real_stages_and_publishes_master_and_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "apo"
            scripts = root / "scripts"
            scripts.mkdir(parents=True)
            engine = scripts / "real_video_engine.py"
            engine.write_text("# engine fixture path", encoding="utf-8")
            config = scripts / "episode.json"
            config.write_text(json.dumps({"episode_dir": "ep002"}), encoding="utf-8")
            store = BinaryArtifactStore(Path(tmp) / "store")
            master = root / "assets/release/ep002/ep002_master_16x9_v1.mp4"
            report_path = root / "assets/release/ep002/qc/ep002_master_16x9_v1_verify.json"
            calls = []

            def fake_run(command, **kwargs):
                stage = command[command.index("--stage") + 1]
                calls.append(stage)
                if stage == "verify":
                    master.parent.mkdir(parents=True, exist_ok=True)
                    master.write_bytes(b"real-master-bytes")
                    report_path.parent.mkdir(parents=True, exist_ok=True)
                    report_path.write_text(json.dumps({
                        "status": "PASS",
                        "video": str(master),
                        "master_sha256": hashlib.sha256(master.read_bytes()).hexdigest(),
                        "master_size_bytes": master.stat().st_size,
                    }), encoding="utf-8")
                return type("Completed", (), {"returncode": 0, "stderr": "", "stdout": ""})()

            worker = RealVideoEngineWorker(
                store, engine_script=engine, episode_config=config,
            )
            with patch("real_video_runtime_worker.subprocess.run", side_effect=fake_run):
                outputs = worker({})
            self.assertEqual(calls, ["art", "assemble", "verify"])
            self.assertEqual(set(outputs), {"master_video", "engine_qa"})
            self.assertTrue(store.verify(outputs["master_video"]))
            self.assertTrue(store.verify(outputs["engine_qa"]))

    def test_final_master_qa_binds_engine_report_to_exact_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = BinaryArtifactStore(Path(tmp) / "store")
            master_source = Path(tmp) / "master.mp4"
            master_source.write_bytes(b"master-bytes")
            master = store.put_file(master_source, artifact_type="video/master", producer="test")
            report_source = Path(tmp) / "qa.json"
            report_source.write_text(json.dumps({
                "status": "PASS",
                "master_sha256": master["sha256"],
                "master_size_bytes": master["size_bytes"],
            }), encoding="utf-8")
            evidence = store.put_file(report_source, artifact_type="qa/report", producer="test")
            worker = FinalMasterQAWorker(store)
            with patch("real_video_runtime_worker.verify_media", return_value={"status": "PASS", "failures": []}):
                result = worker({"master_video": master, "engine_qa": evidence})
            self.assertEqual(result["media_qa"]["status"], "PASS")
            self.assertEqual(result["media_qa"]["master_sha256"], master["sha256"])
            self.assertEqual(result["final_artifact"]["artifact_id"], master["artifact_id"])

    def test_final_master_qa_fails_if_report_hash_does_not_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = BinaryArtifactStore(Path(tmp) / "store")
            master_source = Path(tmp) / "master.mp4"
            master_source.write_bytes(b"master-bytes")
            master = store.put_file(master_source, artifact_type="video/master", producer="test")
            report_source = Path(tmp) / "qa.json"
            report_source.write_text(json.dumps({
                "status": "PASS", "master_sha256": "0" * 64,
                "master_size_bytes": master["size_bytes"],
            }), encoding="utf-8")
            evidence = store.put_file(report_source, artifact_type="qa/report", producer="test")
            with patch("real_video_runtime_worker.verify_media", return_value={"status": "PASS", "failures": []}):
                result = FinalMasterQAWorker(store)({"master_video": master, "engine_qa": evidence})
            self.assertEqual(result["media_qa"]["status"], "FAIL")

    def test_process_ontology_connects_engine_to_qa_and_package(self):
        catalog = ProcessCatalog()
        processes = register_real_video_processes(catalog)
        self.assertEqual(set(processes), {
            "render_real_video_master",
            "independent_final_master_qa",
            "package_verified_video",
        })
        self.assertEqual(
            catalog.processes["independent_final_master_qa"].requires,
            ("master_video", "engine_qa"),
        )
        self.assertIn("final_artifact", catalog.processes["independent_final_master_qa"].produces)

    def test_governed_intent_plans_engine_then_independent_qa(self):
        catalog = ProcessCatalog()
        register_real_video_processes(catalog)
        plan = DAGPlanner(catalog).plan_intent(
            make_real_video_intent("episode-verified", "Create one verified cartoon"),
            {"media.video.real_engine", "media.qa.final_master"},
        )
        self.assertEqual(plan["status"], "READY")
        by_id = {node["process_id"]: node for node in plan["nodes"]}
        self.assertEqual(by_id["independent_final_master_qa"]["depends_on"], ["render_real_video_master"])
        self.assertEqual(
            set(plan["required_approvals"]),
            {"approved_screenplay", "production_authorization"},
        )

    def test_package_worker_fails_closed_without_independent_qa_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            engine = root / "real_video_engine.py"
            config = root / "episode.json"
            engine.write_text("# engine", encoding="utf-8")
            config.write_text(json.dumps({"episode_dir": "ep002"}), encoding="utf-8")
            worker = RealVideoPackageWorker(engine_script=engine, episode_config=config)
            with self.assertRaisesRegex(RuntimeError, "final master QA must be PASS"):
                worker({"media_qa": {"status": "FAIL"}})

    def test_registration_exposes_real_engine_qa_and_package_capabilities(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            engine = root / "real_video_engine.py"
            config = root / "episode.json"
            engine.write_text("# engine", encoding="utf-8")
            config.write_text(json.dumps({"episode_dir": "ep002"}), encoding="utf-8")
            class Registry:
                def __init__(self):
                    self.items = {}
                def register(self, capability, worker, version):
                    self.items[capability] = (worker, version)
            registry = Registry()
            versions = register_real_video_workers(
                registry, BinaryArtifactStore(root / "store"),
                engine_script=engine, episode_config=config,
            )
            self.assertEqual(set(versions), {
                "media.video.real_engine", "media.qa.final_master", "media.video.package",
            })
            self.assertEqual(set(registry.items), set(versions))


if __name__ == "__main__":
    unittest.main()
