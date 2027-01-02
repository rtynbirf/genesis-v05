#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import hashlib
import json
import py_compile
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from media_adapters_v07 import BinaryArtifactStore
from real_video_runtime_v08 import (
    ProductionRejected, RealVideoEngineWorker, FinalMasterQAWorker,
    RealVideoPackageWorker, build_real_video_manifest, run_real_video_production,
)

PASS = {
    "status": "PASS",
    "checks": {
        "duration": {"ok": True, "duration_s": 12.4, "target_s": 12.0},
        "frames": {"sampled": 3, "ok_blank": True, "ok_flash": True, "blank_pct": 0.0},
        "audio_stream": True,
        "loudness": {"ok": True, "input_i": -17.8, "input_tp": -6.2},
    },
}


def make_fixture(root: Path, report: dict):
    script = root / "scripts" / "fake_engine.py"
    script.parent.mkdir(parents=True)
    script.write_text(
        "import hashlib, json, pathlib, sys\n"
        "cfg=json.loads(pathlib.Path(sys.argv[1]).read_text())\n"
        "stage=sys.argv[sys.argv.index('--stage')+1]\n"
        "with open('stages.txt','a') as f: f.write(stage+'\\n')\n"
        "ep=cfg['episode_dir']\n"
        "rel=pathlib.Path('assets/release')/ep\n"
        "(rel/'qc').mkdir(parents=True, exist_ok=True)\n"
        "episode_no=cfg.get('episode_no',2)\n"
        "master_name=cfg.get('master_filename',f'ep{episode_no:03d}_master_16x9_v1.mp4')\n"
        "master=rel/master_name\n"
        "master.write_bytes(b'fake-mp4')\n"
        "report=json.loads(" + repr(json.dumps(report)) + ")\n"
        "report['master_sha256']=report.pop('forced_master_sha256',hashlib.sha256(master.read_bytes()).hexdigest())\n"
        "report['master_size_bytes']=master.stat().st_size\n"
        "(rel/'qc'/(master.stem+'_verify.json')).write_text(json.dumps(report))\n",
        encoding="utf-8",
    )
    config = root / "episodes" / "episode.json"
    config.parent.mkdir(parents=True)
    config.write_text(json.dumps({"episode_dir": "episode-001"}), encoding="utf-8")
    return script, config


class RealVideoRuntimeTests(unittest.TestCase):
    def test_runs_existing_engine_stages_and_publishes_master_and_verify_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script, config = make_fixture(root, PASS)
            store = BinaryArtifactStore(root / "binary")
            worker = RealVideoEngineWorker(script, root, store)
            result = worker({"config_path": str(config)})
            self.assertEqual((root / "stages.txt").read_text().splitlines(),
                             ["art", "assemble", "verify"])
            self.assertEqual(result["video"]["artifact_type"], "video/master")
            self.assertTrue(store.verify(result["video"]))
            self.assertTrue(store.verify(result["production_verify"]))
            self.assertEqual(result["video"]["sha256"], hashlib.sha256(b"fake-mp4").hexdigest())

    def test_master_filename_is_derived_from_episode_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script, config = make_fixture(root, PASS)
            episode = json.loads(config.read_text())
            episode["episode_no"] = 3
            config.write_text(json.dumps(episode))
            store = BinaryArtifactStore(root / "binary")
            result = RealVideoEngineWorker(script, root, store)({"config_path": str(config)})
            self.assertEqual(result["video"]["sha256"], hashlib.sha256(b"fake-mp4").hexdigest())
            self.assertTrue((root / "assets/release/episode-001/ep003_master_16x9_v1.mp4").is_file())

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

    def test_verify_report_must_bind_exact_master_sha256(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bad = json.loads(json.dumps(PASS))
            bad["forced_master_sha256"] = "0" * 64
            script, config = make_fixture(root, bad)
            store = BinaryArtifactStore(root / "binary")
            with self.assertRaisesRegex(ProductionRejected, "SHA-256"):
                RealVideoEngineWorker(script, root, store)({"config_path": str(config)})

    def test_final_master_qa_checks_exact_artifact_hash_and_probe_result(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = BinaryArtifactStore(root / "binary")
            master_path = root / "master.mp4"
            master_path.write_bytes(b"verified-master")
            video = store.put_file(master_path, artifact_type="video/master", producer="test")
            report_path = root / "verify.json"
            report_path.write_text(json.dumps({
                "status": "PASS",
                "master_sha256": video["sha256"],
                "master_size_bytes": video["size_bytes"],
            }), encoding="utf-8")
            evidence = store.put_file(report_path, artifact_type="production/verify-report", producer="test")
            worker = FinalMasterQAWorker(store)
            with patch("real_video_runtime_v08.verify_media", return_value={"status": "PASS", "failures": []}):
                result = worker({"video": video, "production_verify": evidence})
            self.assertEqual(result["media_qa"]["status"], "PASS")
            self.assertEqual(result["media_qa"]["artifact_id"], video["artifact_id"])

    def test_final_master_qa_rejects_mismatched_engine_digest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = BinaryArtifactStore(root / "binary")
            master_path = root / "master.mp4"
            master_path.write_bytes(b"verified-master")
            video = store.put_file(master_path, artifact_type="video/master", producer="test")
            report_path = root / "verify.json"
            report_path.write_text(json.dumps({
                "status": "PASS", "master_sha256": "0" * 64,
                "master_size_bytes": video["size_bytes"],
            }), encoding="utf-8")
            evidence = store.put_file(report_path, artifact_type="production/verify-report", producer="test")
            with patch("real_video_runtime_v08.verify_media", return_value={"status": "PASS", "failures": []}):
                result = FinalMasterQAWorker(store)({"video": video, "production_verify": evidence})
            self.assertEqual(result["media_qa"]["status"], "FAIL")

    def test_engine_stage_failure_and_timeout_omit_raw_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script, config = make_fixture(root, PASS)
            worker = RealVideoEngineWorker(script, root, BinaryArtifactStore(root / "binary"))
            failed = type("Completed", (), {
                "returncode": 7,
                "stdout": "private-engine-stdout-sentinel",
                "stderr": "private-engine-stderr-sentinel",
            })()
            with patch("real_video_runtime_v08.subprocess.run", return_value=failed):
                with self.assertRaises(RuntimeError) as caught:
                    worker._run_stage(config, "art")
            message = str(caught.exception)
            self.assertNotIn("private-engine-stdout-sentinel", message)
            self.assertNotIn("private-engine-stderr-sentinel", message)
            self.assertIn("stdout_bytes=", message)
            self.assertIn("stderr_bytes=", message)

            timeout = subprocess.TimeoutExpired(
                cmd=["python", "--config", "private-config-sentinel"],
                timeout=1, output="private-engine-stdout-sentinel",
                stderr="private-engine-stderr-sentinel",
            )
            with patch("real_video_runtime_v08.subprocess.run", side_effect=timeout):
                with self.assertRaises(RuntimeError) as caught:
                    worker._run_stage(config, "assemble")
            message = str(caught.exception)
            for secret in (
                "private-config-sentinel", "private-engine-stdout-sentinel",
                "private-engine-stderr-sentinel",
            ):
                self.assertNotIn(secret, message)

    def test_package_worker_requires_independent_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script, config = make_fixture(root, PASS)
            worker = RealVideoPackageWorker(script, root, config)
            with self.assertRaisesRegex(ProductionRejected, "must be PASS"):
                worker({"video": {}, "media_qa": {"status": "FAIL"}})

    def test_package_worker_writes_independent_qa_sidecar_and_preserves_master(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script, config = make_fixture(root, PASS)
            master = root / "assets/release/episode-001/ep002_master_16x9_v1.mp4"
            master.parent.mkdir(parents=True, exist_ok=True)
            master.write_bytes(b"final-master")
            digest = hashlib.sha256(master.read_bytes()).hexdigest()
            video = {"artifact_id": "video-1", "sha256": digest}
            qa = {
                "status": "PASS", "artifact_id": "video-1",
                "sha256": digest, "size_bytes": master.stat().st_size,
            }
            worker = RealVideoPackageWorker(script, root, config)
            completed = type("Completed", (), {
                "returncode": 0,
                "stderr": "private-package-stderr-sentinel",
                "stdout": "private-package-stdout-sentinel",
            })()
            with patch("real_video_runtime_v08.subprocess.run", return_value=completed) as run:
                result = worker({"video": video, "media_qa": qa})
            self.assertEqual(result["package_report"]["status"], "PASS")
            self.assertEqual(
                result["package_report"]["stdout_bytes"],
                len("private-package-stdout-sentinel".encode("utf-8")),
            )
            self.assertEqual(
                result["package_report"]["stderr_bytes"],
                len("private-package-stderr-sentinel".encode("utf-8")),
            )
            self.assertNotIn("stdout", result["package_report"])
            self.assertNotIn("stderr", result["package_report"])
            self.assertNotIn("private-package-stdout-sentinel", str(result))
            self.assertNotIn("private-package-stderr-sentinel", str(result))
            self.assertEqual(hashlib.sha256(master.read_bytes()).hexdigest(), digest)
            sidecar = master.parent / "qc/runtime_final_master_qa.json"
            self.assertEqual(json.loads(sidecar.read_text())["sha256"], digest)
            self.assertEqual(run.call_args.args[0][-4:], ["--stage", "package", "--mode", "master"])

    def test_package_failure_and_timeout_omit_raw_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script, config = make_fixture(root, PASS)
            master = root / "assets/release/episode-001/ep002_master_16x9_v1.mp4"
            master.parent.mkdir(parents=True, exist_ok=True)
            master.write_bytes(b"final-master")
            digest = hashlib.sha256(master.read_bytes()).hexdigest()
            video = {"artifact_id": "video-1", "sha256": digest}
            qa = {
                "status": "PASS", "artifact_id": "video-1",
                "sha256": digest, "size_bytes": master.stat().st_size,
            }
            worker = RealVideoPackageWorker(script, root, config)
            failed = type("Completed", (), {
                "returncode": 9,
                "stdout": "private-package-stdout-sentinel",
                "stderr": "private-package-stderr-sentinel",
            })()
            with patch("real_video_runtime_v08.subprocess.run", return_value=failed):
                with self.assertRaises(RuntimeError) as caught:
                    worker({"video": video, "media_qa": qa})
            message = str(caught.exception)
            self.assertNotIn("private-package-stdout-sentinel", message)
            self.assertNotIn("private-package-stderr-sentinel", message)
            self.assertIn("stdout_bytes=", message)
            self.assertIn("stderr_bytes=", message)

            timeout = subprocess.TimeoutExpired(
                cmd=["python", "--config", "private-config-sentinel"],
                timeout=1, output="private-package-stdout-sentinel",
                stderr="private-package-stderr-sentinel",
            )
            with patch("real_video_runtime_v08.subprocess.run", side_effect=timeout):
                with self.assertRaises(RuntimeError) as caught:
                    worker({"video": video, "media_qa": qa})
            message = str(caught.exception)
            for secret in (
                "private-config-sentinel", "private-package-stdout-sentinel",
                "private-package-stderr-sentinel",
            ):
                self.assertNotIn(secret, message)

    def test_manifest_declares_render_qa_and_package_as_one_dag(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            config = root / "episodes" / "episode.json"
            config.parent.mkdir()
            config.write_text(json.dumps({"episode_dir": "episode-001", "episode_no": 1}), encoding="utf-8")
            script = root / "scripts" / "real_video_engine.py"
            script.parent.mkdir(parents=True)
            script.write_text("# engine fixture", encoding="utf-8")
            manifest = build_real_video_manifest(
                intent_id="one-episode", objective="Create a verified cartoon",
                project_root=root, config_path=config, script_path=script,
                state_dir=root / "state", release_dir=root / "release",
            )
            self.assertEqual(
                [p["process_id"] for p in manifest["processes"]],
                ["render_episode_master", "independent_final_master_qa", "package_verified_episode"],
            )
            self.assertEqual(
                set(manifest["intent"]["required_approvals"]),
                {"approved_screenplay", "production_authorization"},
            )
            self.assertEqual(
                manifest["intent"]["acceptance_criteria"]["media_qa"]["field_equals"]["status"],
                "PASS",
            )
            self.assertEqual(
                manifest["providers"]["production_engine"]["script_sha256"],
                hashlib.sha256(script.read_bytes()).hexdigest(),
            )
            self.assertEqual(
                manifest["providers"]["production_engine"]["episode_config_sha256"],
                hashlib.sha256(config.read_bytes()).hexdigest(),
            )

    def test_engine_verdict_rejects_missing_frame_samples_and_loudness(self):
        no_frames = json.loads(json.dumps(PASS))
        no_frames["checks"]["frames"]["sampled"] = 0
        passed, failures = RealVideoEngineWorker._verify_pass(no_frames)
        self.assertFalse(passed)
        self.assertIn("no frames were sampled", failures)
        no_loudness = json.loads(json.dumps(PASS))
        no_loudness["checks"]["loudness"]["ok"] = False
        passed, failures = RealVideoEngineWorker._verify_pass(no_loudness)
        self.assertFalse(passed)
        self.assertIn("loudness check did not PASS", failures)

    def test_missing_approvals_write_blocked_run_manifest_without_rendering(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script, config = make_fixture(root, PASS)
            result = run_real_video_production(
                intent_id="approval-gated-run",
                objective="Create one verified cartoon",
                script_path=script,
                project_root=root,
                config_path=config,
                state_dir=root / "state",
                release_dir=root / "release",
                approval_evidence=(),
            )
            self.assertEqual(result["status"], "BLOCKED")
            manifest_path = Path(result["run_manifest_path"])
            self.assertTrue(manifest_path.is_file())
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(manifest["verdict"], "BLOCKED")
            self.assertEqual(
                set(manifest["deterministic"]["required_approvals"]),
                {"approved_screenplay", "production_authorization"},
            )
            self.assertFalse((root / "stages.txt").exists())

    def test_engine_script_compiles_under_ci_python(self):
        engine = Path(__file__).parent / "GENESIS/production/apo-chemu/scripts/real_video_engine.py"
        with tempfile.TemporaryDirectory() as tmp:
            py_compile.compile(str(engine), cfile=str(Path(tmp) / "engine.pyc"), doraise=True)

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
            bare["checks"]["frames"] = {"sampled": 3, "ok_blank": True, "ok_flash": True}
            script, config = make_fixture(root, bare)
            store = BinaryArtifactStore(root / "binary")
            worker = RealVideoEngineWorker(script, root, store)
            with self.assertRaisesRegex(ProductionRejected, "measured evidence"):
                worker({"config_path": str(config)})
            self.assertFalse(list((root / "binary").rglob("*.mp4")))

    def test_non_finite_and_out_of_range_master_measurements_never_pass(self):
        cases = [
            ("duration", "duration_s", float("nan"),
             "duration check carries no measured evidence"),
            ("duration", "target_s", float("inf"),
             "duration check carries no measured evidence"),
            ("duration", "duration_s", -1.0,
             "duration measurements must be positive"),
            ("frames", "blank_pct", 101.0,
             "blank-frame percentage is outside 0..100"),
            ("loudness", "input_i", float("-inf"),
             "loudness check carries incomplete or non-finite measured evidence"),
            ("loudness", "input_tp", float("nan"),
             "loudness check carries incomplete or non-finite measured evidence"),
            ("loudness", "input_tp", None,
             "loudness check carries incomplete or non-finite measured evidence"),
            ("duration", "duration_s", 10**400,
             "duration check carries no measured evidence"),
        ]
        for section, key, value, expected_failure in cases:
            with self.subTest(section=section, key=key, value=value):
                report = {
                    "status": "PASS",
                    "checks": {
                        "duration": dict(PASS["checks"]["duration"]),
                        "frames": dict(PASS["checks"]["frames"]),
                        "audio_stream": PASS["checks"]["audio_stream"],
                        "loudness": dict(PASS["checks"]["loudness"]),
                    },
                }
                report["checks"][section][key] = value
                accepted, failures = RealVideoEngineWorker._verify_pass(report)
                self.assertFalse(accepted)
                self.assertIn(expected_failure, failures)

    def test_oversized_integer_measurements_are_rejected_without_overflow(self):
        """Arbitrary-precision JSON integers must fail closed, not escape as OverflowError."""
        report = {
            "status": "PASS",
            "checks": {
                "duration": dict(PASS["checks"]["duration"]),
                "frames": dict(PASS["checks"]["frames"]),
                "audio_stream": PASS["checks"]["audio_stream"],
                "loudness": dict(PASS["checks"]["loudness"]),
            },
        }
        report["checks"]["duration"]["duration_s"] = 10 ** 10000
        accepted, failures = RealVideoEngineWorker._verify_pass(report)
        self.assertFalse(accepted)
        self.assertIn("duration check carries no measured evidence", failures)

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


    def test_episode_config_mutation_between_engine_stages_aborts_before_next_stage(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script, config = make_fixture(root, PASS)
            source = script.read_text(encoding="utf-8")
            source = source.replace(
                "stage=sys.argv[sys.argv.index('--stage')+1]\n",
                "stage=sys.argv[sys.argv.index('--stage')+1]\n"
                "if stage == 'art': pathlib.Path(sys.argv[1]).write_text(json.dumps({'episode_dir':'tampered'}))\n",
            )
            script.write_text(source, encoding="utf-8")
            worker = RealVideoEngineWorker(
                script, root, BinaryArtifactStore(root / "binary")
            )
            with self.assertRaisesRegex(ProductionRejected, "episode config changed"):
                worker({"config_path": str(config)})
            self.assertEqual((root / "stages.txt").read_text().splitlines(), ["art"])
            self.assertEqual(list((root / "binary").rglob("*")), [])

    def test_engine_script_mutation_during_stage_aborts_before_publication(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script, config = make_fixture(root, PASS)
            source = script.read_text(encoding="utf-8")
            source = source.replace(
                "stage=sys.argv[sys.argv.index('--stage')+1]\n",
                "stage=sys.argv[sys.argv.index('--stage')+1]\n"
                "if stage == 'art': pathlib.Path(__file__).write_text(pathlib.Path(__file__).read_text() + '\\n# mutated')\n",
            )
            script.write_text(source, encoding="utf-8")
            worker = RealVideoEngineWorker(
                script, root, BinaryArtifactStore(root / "binary")
            )
            with self.assertRaisesRegex(ProductionRejected, "engine script changed"):
                worker({"config_path": str(config)})
            self.assertEqual(list((root / "binary").rglob("*")), [])

    def test_engine_rejects_source_deletion_between_stages(self):
        for source_name in ("engine", "config"):
            with self.subTest(source=source_name), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                script, config = make_fixture(root, PASS)
                source = script.read_text(encoding="utf-8")
                deletion = (
                    "pathlib.Path(__file__).unlink()"
                    if source_name == "engine"
                    else "pathlib.Path(sys.argv[1]).unlink()"
                )
                source = source.replace(
                    "stage=sys.argv[sys.argv.index('--stage')+1]\n",
                    "stage=sys.argv[sys.argv.index('--stage')+1]\n"
                    + f"if stage == 'art': {deletion}\n",
                )
                script.write_text(source, encoding="utf-8")
                worker = RealVideoEngineWorker(
                    script, root, BinaryArtifactStore(root / "binary")
                )
                expected = (
                    "engine script became unavailable"
                    if source_name == "engine"
                    else "episode config became unavailable"
                )
                with self.assertRaisesRegex(ProductionRejected, expected):
                    worker({"config_path": str(config)})
                self.assertEqual(list((root / "binary").rglob("*")), [])

    def test_package_worker_rejects_deleted_sources_since_construction(self):
        for source_name in ("engine", "config"):
            with self.subTest(source=source_name), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                script, config = make_fixture(root, PASS)
                master = root / "assets/release/episode-001/ep002_master_16x9_v1.mp4"
                master.parent.mkdir(parents=True)
                master.write_bytes(b"verified-master")
                digest = hashlib.sha256(master.read_bytes()).hexdigest()
                video = {"artifact_id": "video-1", "sha256": digest}
                qa = {
                    "status": "PASS", "artifact_id": "video-1",
                    "sha256": digest, "size_bytes": master.stat().st_size,
                }
                worker = RealVideoPackageWorker(script, root, config)
                (script if source_name == "engine" else config).unlink()
                expected = (
                    "engine script became unavailable"
                    if source_name == "engine"
                    else "episode config became unavailable"
                )
                with self.assertRaisesRegex(ProductionRejected, expected):
                    worker({"video": video, "media_qa": qa})
                self.assertFalse((master.parent / "qc/runtime_final_master_qa.json").exists())

    def test_package_worker_rejects_source_changes_since_construction(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script, config = make_fixture(root, PASS)
            store = BinaryArtifactStore(root / "binary")
            master = root / "assets/release/episode-001/ep002_master_16x9_v1.mp4"
            master.parent.mkdir(parents=True)
            master.write_bytes(b"verified-master")
            video = store.put_file(master, artifact_type="video/master", producer="test")
            qa = {
                "status": "PASS",
                "sha256": video["sha256"],
                "artifact_id": video["artifact_id"],
                "size_bytes": video["size_bytes"],
            }
            worker = RealVideoPackageWorker(script, root, config)
            config.write_text(json.dumps({"episode_dir": "changed"}), encoding="utf-8")
            with self.assertRaisesRegex(ProductionRejected, "episode config changed"):
                worker({"video": video, "media_qa": qa})
            self.assertFalse((master.parent / "qc/runtime_final_master_qa.json").exists())

if __name__ == "__main__":
    unittest.main(verbosity=2)
