#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for GENESIS v0.8 production execution primitives.

Real ffmpeg execution is required: frame generation, animatic rendering, tone
audio, muxing, independent visual QA and release manifests are exercised on
actual media bitstreams, not fixtures. Suites are skipped (not failed) only
when ffmpeg/ffprobe binaries are absent.
"""
import hashlib
import json
import multiprocessing
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from engine_v0_2 import digest
from media_adapters_v07 import BinaryArtifactStore
from production_runtime_v08 import (
    FileLock,
    LeaseManager,
    LockedBinaryArtifactStore,
    ParameterizedCommandWorker,
    ReleaseManifestWorker,
    build_release_manifest,
    ffmpeg_animatic_worker,
    ffmpeg_frame_worker,
    ffmpeg_mux_worker,
    ffmpeg_tone_worker,
    register_production_workers,
    verify_visual,
    VisualMediaQAWorker,
)

FFMPEG = "ffmpeg"
FFPROBE = "ffprobe"


def ffmpeg_available() -> bool:
    try:
        return (
            subprocess.run([FFMPEG, "-version"], capture_output=True, timeout=15).returncode == 0
            and subprocess.run([FFPROBE, "-version"], capture_output=True, timeout=15).returncode == 0
        )
    except (OSError, subprocess.TimeoutExpired):
        return False


FF_OK = ffmpeg_available()


def run_ffmpeg(*args: str) -> None:
    subprocess.run(
        [FFMPEG, "-y", "-nostdin", "-v", "error", *args],
        capture_output=True, timeout=120, check=True,
    )


def ffprobe_meta(path: Path) -> dict:
    completed = subprocess.run(
        [FFPROBE, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
        capture_output=True, text=True, timeout=60, check=True,
    )
    return json.loads(completed.stdout)


def make_motion_video(path: Path, *, size: str = "320x180") -> None:
    """Deterministic real motion: zoompan over one decoded frame (verified clean)."""
    frame = path.with_suffix(".png")
    run_ffmpeg("-f", "lavfi", "-i", f"testsrc2=size={size}:rate=12:duration=1",
               "-frames:v", "1", str(frame))
    run_ffmpeg("-i", str(frame), "-vf",
               "zoompan=z='min(zoom+0.0015,1.25)':d=24:s=320x180:fps=12",
               "-frames:v", "24", "-c:v", "libx264", "-pix_fmt", "yuv420p",
               "-r", "12", str(path))


def make_black_video(path: Path) -> None:
    run_ffmpeg("-f", "lavfi", "-i", "color=c=black:size=320x180:rate=12:duration=2",
               "-c:v", "libx264", "-pix_fmt", "yuv420p", str(path))


def make_frozen_video(path: Path) -> None:
    run_ffmpeg("-f", "lavfi", "-i", "color=c=red:size=320x180:rate=12:duration=2",
               "-c:v", "libx264", "-pix_fmt", "yuv420p", str(path))


class Registry:
    def __init__(self):
        self.items = {}

    def register(self, capability, worker, version="1"):
        self.items[capability] = (worker, version)


class TestFileLock(unittest.TestCase):
    def test_mutual_exclusion_and_bounded_wait(self):
        with tempfile.TemporaryDirectory() as tmp:
            lock_path = Path(tmp) / "locks" / "shared.lock"
            with FileLock(lock_path, timeout_seconds=1.0):
                with self.assertRaises(TimeoutError):
                    FileLock(lock_path, timeout_seconds=0.05).acquire()
            with FileLock(lock_path, timeout_seconds=1.0):
                pass  # released lock is immediately acquirable again

    def test_rejects_negative_timeout(self):
        with self.assertRaises(ValueError):
            FileLock("unused.lock", timeout_seconds=-1)


class TestLockedBinaryArtifactStore(unittest.TestCase):
    def test_concurrent_same_content_publication_across_processes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store_root = root / "store"
            source = root / "payload.bin"
            source.write_bytes(b"GENESIS-v08-shared-store")
            result_queue: multiprocessing.Queue = multiprocessing.get_context("fork").Queue()

            def publisher(store_root: str, source_path: str, queue) -> None:
                try:
                    store = LockedBinaryArtifactStore(store_root)
                    descriptor = store.put_file(
                        source_path, artifact_type="test", producer="fork-publisher",
                    )
                    queue.put(("ok", descriptor["sha256"]))
                except Exception as exc:  # noqa: BLE001 - surfaced into assertions
                    queue.put(("error", f"{type(exc).__name__}: {exc}"))

            workers = [
                multiprocessing.get_context("fork").Process(
                    target=publisher, args=(str(store_root), str(source), result_queue),
                )
                for _ in range(6)
            ]
            for worker in workers:
                worker.start()
            for worker in workers:
                worker.join(timeout=60)
            results = [result_queue.get() for _ in workers]
            self.assertEqual({status for status, _ in results}, {"ok"})
            checksum = hashlib.sha256(source.read_bytes()).hexdigest()
            self.assertEqual({sha for _, sha in results}, {checksum})

            stored = [p for p in store_root.rglob("*") if p.is_file()
                      and "locks" not in p.parts]
            self.assertEqual(len(stored), 2)  # artifact + sidecar only
            self.assertEqual(list(store_root.rglob(".artifact-*")), [])
            store = LockedBinaryArtifactStore(store_root)
            self.assertTrue(store.verify({
                "schema": "GENESIS-BINARY-ARTIFACT-1",
                "artifact_id": checksum,
                "artifact_type": "test",
                "uri": f"{checksum[:2]}/{checksum}.bin",
                "sha256": checksum,
                "size_bytes": source.stat().st_size,
                "media_type": "application/octet-stream",
                "producer": "fork-publisher",
                "inputs": {},
            }))

    def test_tampered_content_still_fails_verification(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "clip.bin"
            source.write_bytes(b"original")
            store = LockedBinaryArtifactStore(root / "store")
            descriptor = store.put_file(source, artifact_type="test", producer="unit-test")
            (store.root / descriptor["uri"]).write_bytes(b"tampered")
            self.assertFalse(store.verify(descriptor))


class TestLeaseManager(unittest.TestCase):
    def test_grant_deny_release_and_regrant(self):
        with tempfile.TemporaryDirectory() as tmp:
            leases = LeaseManager(Path(tmp) / "leases")
            first = leases.acquire("render.task", "executor-a")
            self.assertIsNotNone(first)
            self.assertIsNone(leases.acquire("render.task", "executor-b"))
            self.assertFalse(leases.release("render.task", "wrong-token"))
            self.assertTrue(leases.release("render.task", first["token"]))
            second = leases.acquire("render.task", "executor-b")
            self.assertIsNotNone(second)
            self.assertNotEqual(first["token"], second["token"])

    def test_expired_lease_is_reclaimable(self):
        with tempfile.TemporaryDirectory() as tmp:
            leases = LeaseManager(Path(tmp) / "leases")
            granted = leases.acquire("qa.task", "executor-a", ttl_seconds=0.05)
            self.assertIsNotNone(granted)
            import time as time_module
            time_module.sleep(0.08)
            peeked = leases.peek("qa.task")
            self.assertTrue(peeked["expired"])
            reclaimed = leases.acquire("qa.task", "executor-b")
            self.assertIsNotNone(reclaimed)
            self.assertEqual(reclaimed["owner"], "executor-b")

    def test_renew_extends_lease_for_token_holder_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            leases = LeaseManager(Path(tmp) / "leases")
            granted = leases.acquire("mux.task", "executor-a", ttl_seconds=0.10)
            self.assertIsNone(leases.renew("mux.task", "wrong", 1.0))
            renewed = leases.renew("mux.task", granted["token"], 5.0)
            self.assertIsNotNone(renewed)
            import time as time_module
            time_module.sleep(0.12)
            self.assertFalse(leases.peek("mux.task")["expired"])

    def test_rejects_unsafe_task_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            leases = LeaseManager(Path(tmp) / "leases")
            with self.assertRaises(ValueError):
                leases.acquire("../escape", "executor-a")
            with self.assertRaises(ValueError):
                leases.acquire("bad/id", "executor-a")


@unittest.skipUnless(FF_OK, "ffmpeg/ffprobe binaries are required")
class TestVisualQA(unittest.TestCase):
    def test_motion_video_passes_independent_visual_qa(self):
        with tempfile.TemporaryDirectory() as tmp:
            media = Path(tmp) / "motion.mp4"
            make_motion_video(media)
            report = verify_visual(media)
            self.assertEqual(report["status"], "PASS")
            self.assertEqual(report["black_intervals"], [])
            self.assertEqual(report["freeze_intervals"], [])
            self.assertEqual(report["evidence"], ["ffprobe", "blackdetect", "freezedetect"])

    def test_black_video_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            media = Path(tmp) / "black.mp4"
            make_black_video(media)
            report = verify_visual(media)
            self.assertEqual(report["status"], "FAIL")
            self.assertTrue(any("black_ratio" in failure for failure in report["failures"]))
            self.assertGreater(report["black_ratio"], 0.5)

    def test_frozen_video_fails_closed_and_respects_thresholds(self):
        with tempfile.TemporaryDirectory() as tmp:
            media = Path(tmp) / "frozen.mp4"
            make_frozen_video(media)
            report = verify_visual(media)
            self.assertEqual(report["status"], "FAIL")
            self.assertTrue(any("freeze_ratio" in failure for failure in report["failures"]))
            self.assertTrue(report["freeze_intervals"])
            # With a permissive threshold the same evidence becomes a PASS.
            permissive = verify_visual(media, max_freeze_ratio=1.5, max_black_ratio=1.5)
            self.assertEqual(permissive["status"], "PASS")

    def test_duration_and_missing_video_failures(self):
        with tempfile.TemporaryDirectory() as tmp:
            media = Path(tmp) / "motion.mp4"
            make_motion_video(media)
            short = verify_visual(media, min_duration=5.0)
            self.assertEqual(short["status"], "FAIL")
            self.assertTrue(any("below minimum" in f for f in short["failures"]))
            audio_only = Path(tmp) / "tone.m4a"
            run_ffmpeg("-f", "lavfi", "-i", "sine=frequency=440:duration=1",
                       "-c:a", "aac", str(audio_only))
            report = verify_visual(audio_only)
            self.assertEqual(report["status"], "FAIL")
            self.assertIn("missing video stream", report["failures"])

    def test_corrupt_media_raises_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            junk = Path(tmp) / "junk.mp4"
            junk.write_bytes(b"definitely-not-a-video")
            with self.assertRaises(RuntimeError):
                verify_visual(junk)

    def test_negative_thresholds_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                verify_visual(Path(tmp) / "missing.mp4", max_black_ratio=-1)


@unittest.skipUnless(FF_OK, "ffmpeg/ffprobe binaries are required")
class TestVisualQAWorker(unittest.TestCase):
    def test_worker_resolves_descriptor_and_reports_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = BinaryArtifactStore(root / "store")
            media = root / "motion.mp4"
            make_motion_video(media)
            descriptor = store.put_file(media, artifact_type="video", producer="test-render")
            worker = VisualMediaQAWorker(store)
            report = worker({"master_video": descriptor})["visual_qa"]
            self.assertEqual(report["status"], "PASS")
            self.assertEqual(report["artifact_id"], descriptor["artifact_id"])

    def test_worker_requires_exactly_one_binary_descriptor(self):
        with tempfile.TemporaryDirectory() as tmp:
            worker = VisualMediaQAWorker(BinaryArtifactStore(Path(tmp) / "store"))
            with self.assertRaisesRegex(ValueError, "exactly one"):
                worker({"not_media": {"value": "x"}})
            with self.assertRaisesRegex(ValueError, "exactly one"):
                worker({})


@unittest.skipUnless(FF_OK, "ffmpeg/ffprobe binaries are required")
class TestFFmpegWorkers(unittest.TestCase):
    def test_frame_worker_publishes_real_image(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = BinaryArtifactStore(root / "store")
            worker = ffmpeg_frame_worker(store)
            result = worker({"size": "320x180", "fps": 12, "filename": "frame.png"})
            path = store.resolve(result["image"])
            self.assertEqual(path.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
            meta = ffprobe_meta(path)
            self.assertTrue(any(s["codec_type"] == "video" for s in meta["streams"]))

    def test_tone_worker_publishes_real_audio(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = BinaryArtifactStore(Path(tmp) / "store")
            worker = ffmpeg_tone_worker(store)
            result = worker({"tone_hz": 440, "duration": 1.0, "filename": "score.m4a"})
            meta = ffprobe_meta(store.resolve(result["audio"]))
            audio = [s for s in meta["streams"] if s["codec_type"] == "audio"]
            self.assertEqual(len(audio), 1)
            self.assertGreaterEqual(float(meta["format"]["duration"]), 0.9)

    def test_animatic_worker_renders_motion_from_art_frame_with_lineage(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = BinaryArtifactStore(root / "store")
            frame = ffmpeg_frame_worker(store)({"size": "320x180", "fps": 12,
                                                "filename": "frame.png"})
            worker = ffmpeg_animatic_worker(store)
            result = worker({"image": frame["image"], "frames": 24, "fps": 12,
                             "size": "320x180", "filename": "animatic.mp4"})
            path = store.resolve(result["video"])
            meta = ffprobe_meta(path)
            self.assertTrue(any(s["codec_type"] == "video" for s in meta["streams"]))
            self.assertGreaterEqual(float(meta["format"]["duration"]), 1.5)
            self.assertEqual(result["video"]["inputs"], {"image": frame["image"]["artifact_id"]})
            report = verify_visual(path)
            self.assertEqual(report["status"], "PASS")

    def test_mux_worker_assembles_master_with_audio(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = BinaryArtifactStore(root / "store")
            frame = ffmpeg_frame_worker(store)({"size": "320x180", "fps": 12,
                                                "filename": "frame.png"})
            video = ffmpeg_animatic_worker(store)({"image": frame["image"], "frames": 24,
                                                   "fps": 12, "size": "320x180",
                                                   "filename": "animatic.mp4"})
            audio = ffmpeg_tone_worker(store)({"tone_hz": 440, "duration": 2.0,
                                               "filename": "score.m4a"})
            worker = ffmpeg_mux_worker(store)
            result = worker({"video": video["video"], "audio": audio["audio"],
                             "filename": "master.mp4"})
            path = store.resolve(result["master"])
            meta = ffprobe_meta(path)
            kinds = {s["codec_type"] for s in meta["streams"]}
            self.assertEqual(kinds, {"video", "audio"})
            self.assertGreaterEqual(float(meta["format"]["duration"]), 1.5)
            self.assertEqual(result["master"]["inputs"],
                             {"video": video["video"]["artifact_id"],
                              "audio": audio["audio"]["artifact_id"]})

    def test_rejects_unsafe_parameter_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            worker = ffmpeg_frame_worker(BinaryArtifactStore(Path(tmp) / "store"))
            with self.assertRaisesRegex(ValueError, "unsafe parameter name"):
                worker({"bad name!": "x", "filename": "frame.png"})


class TestReleaseManifest(unittest.TestCase):
    def test_manifest_is_content_verifiable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = BinaryArtifactStore(root / "store")
            first = root / "a.bin"
            first.write_bytes(b"artifact-one")
            second = root / "b.bin"
            second.write_bytes(b"artifact-two")
            descriptor_a = store.put_file(first, artifact_type="image", producer="unit")
            descriptor_b = store.put_file(second, artifact_type="audio", producer="unit")
            manifest = build_release_manifest(
                store, {"image": descriptor_a, "audio": descriptor_b},
                release_name="unit-release",
            )
            self.assertEqual(manifest["schema"], "GENESIS-RELEASE-MANIFEST-1")
            self.assertEqual([e["name"] for e in manifest["entries"]], ["audio", "image"])
            self.assertEqual(
                manifest["total_bytes"],
                descriptor_a["size_bytes"] + descriptor_b["size_bytes"],
            )
            body = {k: v for k, v in manifest.items() if k != "manifest_sha256"}
            self.assertEqual(manifest["manifest_sha256"], digest(body))
            self.assertEqual(manifest["entries"][0]["sha256"], descriptor_b["sha256"])

    def test_tampered_descriptor_blocks_release(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = BinaryArtifactStore(root / "store")
            source = root / "clip.bin"
            source.write_bytes(b"payload")
            descriptor = store.put_file(source, artifact_type="video", producer="unit")
            (store.root / descriptor["uri"]).write_bytes(b"tampered")
            with self.assertRaisesRegex(ValueError, "release blocked"):
                build_release_manifest(store, {"master": descriptor},
                                       release_name="unit-release")

    def test_worker_gates_release_on_qa_reports(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = BinaryArtifactStore(root / "store")
            source = root / "master.mp4"
            source.write_bytes(b"master-payload")
            descriptor = store.put_file(source, artifact_type="master", producer="unit")
            worker = ReleaseManifestWorker(store, release_name="unit-release")
            passing = worker({"master": descriptor,
                              "visual_qa": {"status": "PASS"},
                              "structural_qa": {"status": "PASS"}})
            self.assertEqual(passing["release_manifest"]["schema"],
                             "GENESIS-RELEASE-MANIFEST-1")
            with self.assertRaisesRegex(ValueError, "release blocked by failed QA"):
                worker({"master": descriptor, "visual_qa": {"status": "FAIL"}})
            with self.assertRaisesRegex(ValueError, "at least one binary artifact"):
                worker({"visual_qa": {"status": "PASS"}})
            with self.assertRaisesRegex(ValueError, "not a binary artifact descriptor"):
                build_release_manifest(store, {"master": {"schema": "OTHER"}},
                                       release_name="unit-release")


@unittest.skipUnless(FF_OK, "ffmpeg/ffprobe binaries are required")
class TestEndToEndProduction(unittest.TestCase):
    """INTENT -> DAG -> frame -> animatic -> score -> master -> QA x2 -> release."""

    def test_full_offline_production_run_is_accepted_and_releasable(self):
        from planner_v06 import DAGPlanner, ProcessCatalog, ProcessSpec
        from runtime_v06 import ArtifactRegistry, ExecutionEngine, WorkerRegistry

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = BinaryArtifactStore(root / "binary-store")
            catalog = ProcessCatalog()
            processes = [
                ProcessSpec("art_frame", ("size", "fps"), ("image",), "media.image.frame"),
                ProcessSpec("compose_score", ("tone_hz", "duration"), ("audio",),
                            "media.audio.tone"),
                ProcessSpec("render_animatic", ("image", "frames", "fps", "size"),
                            ("video",), "media.video.animatic"),
                ProcessSpec("assemble_master", ("video", "audio"), ("master",),
                            "media.assemble.mux"),
                ProcessSpec("visual_qa", ("master",), ("visual_qa",), "media.qa.visual"),
                ProcessSpec("structural_qa", ("master",), ("media_qa",),
                            "media.qa.structural"),
                ProcessSpec("release", ("master", "visual_qa", "media_qa"),
                            ("release_manifest",), "media.release.manifest"),
            ]
            for spec in processes:
                catalog.upsert(spec, "v0.8 end-to-end production test")

            workers = WorkerRegistry()
            registered = register_production_workers(workers, store, release_name="e2e-film")
            self.assertEqual(len(registered), 7)

            intent = {
                "intent_id": "E2E-PROD-001",
                "objective": "offline micro-film: frame, animatic, score, master, QA, release",
                "required_outputs": ["release_manifest"],
                "constraints": {
                    "max_parallel": 4,
                    "initial_artifacts": ["size", "fps", "frames", "tone_hz", "duration"],
                },
                "acceptance_criteria": {
                    "image": {"type": "object", "required_keys": ["artifact_id"]},
                    "video": {"type": "object", "required_keys": ["artifact_id"]},
                    "audio": {"type": "object", "required_keys": ["artifact_id"]},
                    "master": {"type": "object", "required_keys": ["artifact_id", "sha256"]},
                    "visual_qa": {"type": "object", "required_keys": ["status"]},
                    "media_qa": {"type": "object", "required_keys": ["status"]},
                    "release_manifest": {"type": "object",
                                         "required_keys": ["manifest_sha256"]},
                },
            }
            planner = DAGPlanner(catalog)
            plan = planner.plan_intent(intent, workers.capabilities)
            self.assertEqual(plan["status"], "READY")
            self.assertEqual(
                sorted(plan["batches"][0]), ["art_frame", "compose_score"],
                "independent art and audio stages must run in parallel",
            )
            self.assertEqual(
                sorted(plan["batches"][-2]), ["structural_qa", "visual_qa"],
                "two independent QA stages must run in parallel",
            )

            engine = ExecutionEngine(
                catalog, workers, ArtifactRegistry(root / "json-registry"),
                root / "execution.jsonl",
            )
            run = engine.execute(plan, initial_artifacts={
                "size": "320x180", "fps": 12, "frames": 24,
                "tone_hz": 440, "duration": 2.0,
            })
            self.assertEqual(run["status"], "ACCEPTED", run["tasks"])
            self.assertTrue(all(
                task["status"] in {"ACCEPTED", "REUSED"} for task in run["tasks"].values()
            ))

            latest = run["artifacts"]["latest"]
            artifacts = {a["name"]: a["value"]
                         for a in run["artifacts"]["artifacts"]}

            master = artifacts["master"]
            self.assertTrue(store.verify(master))
            master_path = store.resolve(master)
            meta = ffprobe_meta(master_path)
            kinds = {s["codec_type"] for s in meta["streams"]}
            self.assertEqual(kinds, {"video", "audio"})
            self.assertGreaterEqual(float(meta["format"]["duration"]), 1.5)

            self.assertEqual(artifacts["visual_qa"]["status"], "PASS")
            self.assertEqual(artifacts["media_qa"]["status"], "PASS")
            self.assertEqual(artifacts["visual_qa"]["artifact_id"], master["artifact_id"])
            self.assertEqual(artifacts["media_qa"]["artifact_id"], master["artifact_id"])

            # Lineage: master <- video + audio; video <- image.
            video = artifacts["video"]
            image = artifacts["image"]
            audio = artifacts["audio"]
            self.assertEqual(master["inputs"],
                             {"video": video["artifact_id"], "audio": audio["artifact_id"]})
            self.assertEqual(video["inputs"], {"image": image["artifact_id"]})

            manifest = artifacts["release_manifest"]
            body = {k: v for k, v in manifest.items() if k != "manifest_sha256"}
            self.assertEqual(manifest["manifest_sha256"], digest(body))
            entries = {e["name"]: e for e in manifest["entries"]}
            self.assertEqual(set(entries), {"master"})
            self.assertEqual(entries["master"]["artifact_id"], master["artifact_id"])
            self.assertEqual(entries["master"]["sha256"], master["sha256"])

            self.assertTrue((root / "execution.jsonl").exists())
            journal = (root / "execution.jsonl").read_text(encoding="utf-8").splitlines()
            events = [json.loads(line)["event"] for line in journal]
            self.assertIn("RUN_STARTED", events)
            self.assertIn("RUN_FINISHED", events)
            self.assertEqual(latest.get("release_manifest"),
                             run["artifacts"]["artifacts"][-1]["artifact_id"])


@unittest.skipUnless(FF_OK, "ffmpeg/ffprobe binaries are required")
class TestRecoveryReplan(unittest.TestCase):
    """Recovery replaces a failed implementation with a different viable one."""

    def test_failed_animatic_implementation_is_replaced_by_ffmpeg_fallback(self):
        from planner_v06 import ProcessCatalog, ProcessSpec
        from runtime_v06 import ArtifactRegistry, ExecutionEngine, WorkerRegistry

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = BinaryArtifactStore(root / "binary-store")
            catalog = ProcessCatalog()
            catalog.upsert(ProcessSpec("art_frame", ("size", "fps"), ("image",),
                                       "media.image.frame"),
                           "recovery test")
            catalog.upsert(ProcessSpec(
                "render_broken", ("image", "frames", "fps", "size"), ("video",),
                "media.animatic.broken", cost=0.5,
            ), "recovery test: cheaper but broken implementation")
            catalog.upsert(ProcessSpec(
                "render_ffmpeg", ("image", "frames", "fps", "size"), ("video",),
                "media.video.animatic", cost=1.0,
            ), "recovery test: working ffmpeg implementation")

            workers = WorkerRegistry()
            register_production_workers(workers, store)
            # Broken implementation lives under its own capability so the
            # planner sees two competing implementations for the same artifact.
            workers.register(
                "media.animatic.broken",
                ParameterizedCommandWorker(
                    [sys.executable, "-c", "import sys; sys.exit(3)", "{output}"],
                    store, output_name="video", artifact_type="video",
                    producer="broken-animatic-v1",
                ),
                version="broken-animatic-v1",
            )

            from operator_space_v06 import GoalSpec
            from planner_v06 import DAGPlanner
            goal = GoalSpec("recovery-demo", ("video",))
            planner = DAGPlanner(catalog)
            engine = ExecutionEngine(
                catalog, workers, ArtifactRegistry(root / "json-registry"),
                root / "execution.jsonl",
            )
            seeds = {"size": "320x180", "fps": 12, "frames": 24}
            result = engine.execute_with_recovery(
                planner, goal, max_replans=1, max_retries=0,
                initial_artifacts=seeds,
            )
            self.assertEqual(result["status"], "ACCEPTED")
            self.assertEqual(len(result["attempts"]), 2)
            first, second = result["attempts"]
            self.assertEqual(first["run"]["status"], "FAILED")
            self.assertEqual(first["excluded_processes"], [])
            self.assertEqual(second["excluded_processes"], ["render_broken"])
            self.assertEqual(second["run"]["status"], "ACCEPTED")

            video = next(a["value"] for a in second["run"]["artifacts"]["artifacts"]
                         if a["name"] == "video")
            self.assertEqual(video["producer"], "ffmpeg-animatic-v1")
            self.assertTrue(store.verify(video))
            self.assertEqual(video["inputs"], {"image": next(
                a["value"]["artifact_id"] for a in second["run"]["artifacts"]["artifacts"]
                if a["name"] == "image"
            )})


if __name__ == "__main__":
    unittest.main(verbosity=2)
