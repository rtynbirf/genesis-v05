#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.9 — distributed queue, lease, visual QA and release gate tests."""
from __future__ import annotations

import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

from distributed_v09 import DistributedStore, DistributedWorker
from engine_v0_2 import digest
from operator_space_v06 import GoalSpec
from planner_v06 import DAGPlanner, ProcessCatalog, ProcessSpec
from runtime_v06 import WorkerRegistry

REPO = Path(__file__).resolve().parent
FFMPEG_AVAILABLE = shutil.which("ffmpeg") is not None
EVENT_LOG = None  # set by helpers


def plan_for(nodes: list[ProcessSpec], outputs: tuple[str, ...],
             goal_id: str, *, acceptance: dict | None = None) -> dict:
    catalog = ProcessCatalog()
    for node in nodes:
        catalog.upsert(node, "test fixture")
    goal = GoalSpec(goal_id, outputs)
    plan = DAGPlanner(catalog).plan(goal, {node.capability for node in nodes})
    plan["acceptance_criteria"] = dict(acceptance or {})
    return plan


def run_subprocess_workers(store_root: Path, count: int, *, timeout: float = 90.0,
                           media: bool = False) -> list[dict]:
    env = dict(os.environ)
    if media:
        env["GENESIS_FIXTURE_FFMPEG"] = "1"
    processes = []
    for index in range(count):
        processes.append(subprocess.Popen(
            [
                sys.executable, str(REPO / "distributed_v09.py"),
                "--store", str(store_root),
                "--owner", f"w{index}",
                "--module", "distributed_fixtures_v09",
                "--ttl", "10",
                "--timeout", str(int(timeout)),
            ],
            cwd=str(REPO), env=env,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        ))
    results = []
    for process in processes:
        stdout, stderr = process.communicate(timeout=timeout + 30)
        if process.returncode != 0:
            raise AssertionError(f"worker failed: {stderr[-1000:]}")
        results.append(json.loads(stdout))
    return results


def events_of(store: DistributedStore, name: str) -> list[dict]:
    return [e for e in store.journal() if e["event"] == name]


class DistributedQueueLeaseTests(unittest.TestCase):
    def test_claim_contention_has_exactly_one_winner(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [ProcessSpec("solo", (), ("x1",), "fixture.a")], ("x1",), "solo",
            ))
            winners = []
            barrier = threading.Barrier(6)
            stores = [DistributedStore(tmp) for _ in range(6)]

            def contender(index: int) -> None:
                barrier.wait()
                task = stores[index].claim(f"c{index}", ttl_seconds=5)
                if task is not None:
                    winners.append((index, task["task_id"]))

            threads = [threading.Thread(target=contender, args=(i,))
                       for i in range(6)]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join()
            self.assertEqual(len(winners), 1)
            self.assertEqual(winners[0][1], "solo")
            claimed = events_of(store, "TASK_CLAIMED")
            self.assertEqual(len(claimed), 1)

    def test_multiprocess_workers_execute_every_task_exactly_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [
                    ProcessSpec("a1", (), ("x1",), "fixture.a"),
                    ProcessSpec("a2", (), ("x2",), "fixture.x2"),
                    ProcessSpec("mix", ("x1", "x2"), ("final",), "fixture.b"),
                ],
                ("final",), "multiprocess",
            ))
            run_subprocess_workers(Path(tmp), count=3)
            state = store.await_terminal(timeout=90)
            self.assertEqual(state["final"], "ACCEPTED", state)
            self.assertEqual(state["done"], 3)
            for task in ("a1", "a2", "mix"):
                completions = [
                    e for e in events_of(store, "TASK_COMPLETED")
                    if e["fields"]["task_id"] == task
                ]
                self.assertEqual(len(completions), 1, task)
            rejected = events_of(store, "TASK_COMPLETION_REJECTED")
            self.assertEqual(rejected, [])
            self.assertEqual(store.verify_integrity(), [])
            final = store.get_value("final")["value"]
            self.assertEqual(final["scenes"], 3)
            owners = {e["fields"]["owner"] for e in events_of(store, "TASK_CLAIMED")}
            self.assertTrue(len(owners) >= 1)

    def test_expired_lease_is_taken_over(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [ProcessSpec("solo", (), ("x1",), "fixture.a")], ("x1",), "lease",
            ))
            ghost = store.claim("ghost", ttl_seconds=0.3)
            self.assertIsNotNone(ghost)
            self.assertFalse(ghost["takeover"])
            import time as time_module
            time_module.sleep(0.6)
            second = store.claim("w2", ttl_seconds=30)
            self.assertIsNotNone(second)
            self.assertEqual(second["task_id"], "solo")
            self.assertTrue(second["takeover"])
            self.assertTrue(store.complete("solo", "w2", {"x1": {"kind": "layout"}}))
            self.assertFalse(store.complete("solo", "ghost", {"x1": {}}))
            self.assertEqual(
                [e for e in events_of(store, "TASK_COMPLETION_REJECTED")][0]
                ["fields"]["owner"], "ghost",
            )
            self.assertEqual(store.run_state()["final"], "ACCEPTED")

    def test_foreign_and_stale_completions_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [ProcessSpec("solo", (), ("x1",), "fixture.a")], ("x1",), "guard",
            ))
            self.assertIsNotNone(store.claim("w1", ttl_seconds=60))
            self.assertFalse(store.complete("solo", "w2", {"x1": {"kind": "x"}}))
            self.assertFalse(store.fail("solo", "w2", "intrusion"))
            self.assertTrue(store.complete("solo", "w1", {"x1": {"kind": "x"}}))
            self.assertEqual(store.run_state()["final"], "ACCEPTED")

    def test_bounded_failure_blocks_dependents_and_is_recorded(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [
                    ProcessSpec("f1", (), ("y",), "fixture.fail"),
                    ProcessSpec("f2", ("y",), ("out",), "fixture.b"),
                ],
                ("out",), "failure",
            ), max_attempts=2)
            from distributed_fixtures_v09 import fixture_worker_fail
            registry = WorkerRegistry()
            registry.register("fixture.fail", fixture_worker_fail, version="1")
            worker = DistributedWorker("local", store, registry)
            state = worker.run_until_terminal(timeout=60)
            self.assertEqual(state["final"], "FAILED", state)
            self.assertEqual(state["failed"], 1)
            self.assertEqual(state["queued"], 1)
            self.assertEqual(len(events_of(store, "TASK_REQUEUED")), 1)
            self.assertEqual(len(events_of(store, "TASK_FAILED_FINAL")), 1)
            manifest = store.build_release_manifest("failure", ["out"])
            self.assertEqual(manifest["status"], "REJECTED")
            self.assertTrue(any(
                "not produced" in item for item in manifest["failures"]
            ))

    def test_release_gate_is_fail_closed_and_verifies_hashes(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.seed_artifacts({"story": "one two three"})
            store.enqueue_plan(plan_for(
                [ProcessSpec("solo", (), ("x1",), "fixture.a")], ("x1",), "gate",
            ))
            task = store.claim("w1", ttl_seconds=60)
            self.assertTrue(store.complete(
                task["task_id"], "w1", {"x1": {"kind": "layout"}},
            ))
            manifest = store.build_release_manifest("gate", ["x1"])
            self.assertEqual(manifest["status"], "RELEASED", manifest)
            self.assertTrue(manifest["outputs"]["x1"]["derivation_ids"])
            body = {k: v for k, v in manifest.items() if k != "manifest_sha256"}
            self.assertEqual(manifest["manifest_sha256"], digest(body))

            # A missing output must block the release.
            missing = store.build_release_manifest("gate", ["x1", "ghost"])
            self.assertEqual(missing["status"], "REJECTED")

            # Tampering must be detected by recomputed record hashes.
            db = sqlite3.connect(str(Path(tmp) / "state.db"))
            try:
                db.execute("UPDATE artifacts SET value='{\"kind\": \"evil\"}'"
                           " WHERE name='x1'")
                db.commit()
            finally:
                db.close()
            tampered = store.build_release_manifest("gate", ["x1"])
            self.assertEqual(tampered["status"], "REJECTED")
            self.assertTrue(any(
                "hash mismatch" in item for item in tampered["failures"]
            ))

    def test_identical_content_preserves_distinct_derivations(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            value = {"frames": [1, 2, 3]}

            def publish(task_id, parent_id):
                conn = sqlite3.connect(str(store.db_path))
                try:
                    conn.execute("BEGIN IMMEDIATE")
                    ids = store._publish_locked(
                        conn, {"same_output": value}, producer="renderer",
                        task_id=task_id, parent_artifacts={"source": parent_id},
                    )
                    conn.commit()
                    return ids["same_output"]
                finally:
                    conn.close()

            first = publish("render-a", "source-rev-a")
            repeated = publish("render-a", "source-rev-a")
            second = publish("render-b", "source-rev-b")

            self.assertEqual(first, repeated)
            self.assertEqual(first, second)  # same bytes => same content identity
            derivations = store.get_derivations("same_output", first)
            self.assertEqual(len(derivations), 2)
            self.assertEqual(
                {item["parent_artifacts"]["source"] for item in derivations},
                {"source-rev-a", "source-rev-b"},
            )
            self.assertEqual(
                {item["task_id"] for item in derivations},
                {"render-a", "render-b"},
            )
            self.assertEqual(store.verify_integrity(), [])

    def test_worker_version_is_bound_to_derivation(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [ProcessSpec("render", (), ("video",), "fixture.render")],
                ("video",), "worker-version",
            ))
            registry = WorkerRegistry()
            registry.register(
                "fixture.render", lambda _: {"video": {"frames": 12}},
                version="renderer-2026.12",
            )
            state = DistributedWorker("worker", store, registry).run_until_terminal(
                timeout=5
            )
            self.assertEqual(state["final"], "ACCEPTED", state)
            derivations = store.get_derivations("video")
            self.assertEqual(
                derivations[0]["execution_fingerprint"],
                "fixture.render@renderer-2026.12",
            )

    def test_derivation_tampering_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            artifact_id = store.seed_artifacts({"source": {"ok": True}})["source"]
            db = sqlite3.connect(str(Path(tmp) / "state.db"))
            try:
                db.execute(
                    "UPDATE derivations SET parent_artifacts=? "
                    "WHERE name='source' AND artifact_id=?",
                    ('{"forged":"revision"}', artifact_id),
                )
                db.commit()
            finally:
                db.close()
            failures = store.verify_integrity()
            self.assertTrue(any("derivation record hash mismatch" in item
                                for item in failures), failures)
            with self.assertRaisesRegex(ValueError, "derivation provenance integrity"):
                store.get_derivations("source", artifact_id)

    def test_legacy_artifacts_receive_derivation_witness_on_open(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            artifact_id = store.seed_artifacts({"legacy": {"value": 7}})["legacy"]
            db = sqlite3.connect(str(Path(tmp) / "state.db"))
            try:
                db.execute("DELETE FROM derivations")
                db.commit()
            finally:
                db.close()

            reopened = DistributedStore(tmp)
            derivations = reopened.get_derivations("legacy", artifact_id)
            self.assertEqual(len(derivations), 1)
            self.assertEqual(derivations[0]["producer"], "external")
            self.assertEqual(reopened.verify_integrity(), [])

    def test_heartbeat_extends_only_own_live_lease(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [ProcessSpec("solo", (), ("x1",), "fixture.a")], ("x1",), "beat",
            ))
            self.assertIsNotNone(store.claim("w1", ttl_seconds=30))
            self.assertTrue(store.heartbeat("solo", "w1", 30))
            self.assertFalse(store.heartbeat("solo", "intruder", 30))
            self.assertFalse(store.heartbeat("missing-task", "w1", 30))


@unittest.skipUnless(FFMPEG_AVAILABLE, "ffmpeg is not installed")
class VisualQAAndMediaPipelineTests(unittest.TestCase):
    def _render(self, tmp: Path, source: str) -> Path:
        target = tmp / f"{source.replace('=', '_').replace(':', '_')}.mp4"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", source,
             "-t", "1", "-pix_fmt", "yuv420p", str(target)],
            check=True, capture_output=True,
        )
        return target

    def test_ppm_parser_reads_handmade_frame(self):
        from visual_qa_v09 import frame_metrics, parse_ppm
        width, height = 4, 2
        pixels = bytes([255, 0, 0] * 4 + [0, 255, 0] * 4)
        header = f"P6\n{width} {height}\n255\n".encode("ascii")
        with tempfile.TemporaryDirectory() as tmp:
            ppm = Path(tmp) / "f.ppm"
            ppm.write_bytes(header + pixels)
            parsed_width, parsed_height, parsed_pixels = parse_ppm(ppm)
        self.assertEqual((parsed_width, parsed_height), (width, height))
        self.assertEqual(parsed_pixels, pixels)
        metrics = frame_metrics(parsed_pixels)
        # 4 red pixels (luma 54.213) + 4 green pixels (luma 182.376)
        self.assertAlmostEqual(metrics["mean_luma"], 118.294, delta=0.01)

    def test_moving_picture_passes_black_and_flat_fail(self):
        from visual_qa_v09 import verify_visual
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            live = verify_visual(self._render(tmp, "testsrc2=size=64x48:rate=8"),
                                 sample_fps=8.0)
            self.assertEqual(live["status"], "PASS", live)
            self.assertGreater(live["metrics"]["motion_max_pixel_diff"], 1.0)

            black = verify_visual(self._render(tmp, "color=black:size=64x48"),
                                  sample_fps=8.0)
            self.assertEqual(black["status"], "FAIL", black)
            self.assertIn("all_black_frames", black["failures"])
            self.assertIn("no_motion_detected", black["failures"])

            flat = verify_visual(self._render(tmp, "color=gray:size=64x48"),
                                 sample_fps=8.0)
            self.assertEqual(flat["status"], "FAIL", flat)
            self.assertIn("all_flat_blank_frames", flat["failures"])

            broken = tmp / "broken.mp4"
            broken.write_bytes(b"this is not a video")
            invalid = verify_visual(broken)
            self.assertEqual(invalid["status"], "FAIL", invalid)
            self.assertTrue(any(
                item.startswith(("structural:", "frame_extraction_failed:"))
                for item in invalid["failures"]
            ))

    def test_end_to_end_distributed_pipeline_with_visual_qa_and_release(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            catalog = ProcessCatalog()
            catalog.upsert(ProcessSpec("render", ("filename",), ("video",),
                                       "media.video.render"), "e2e media")
            catalog.upsert(ProcessSpec("qa", ("video",), ("visual_qa",),
                                       "media.qa.visual"), "e2e media")
            goal = GoalSpec("visual-release", ("visual_qa",))
            plan = DAGPlanner(catalog).plan(
                goal, {"media.video.render", "media.qa.visual"},
                initial_artifacts=("filename",),
            )
            plan["acceptance_criteria"] = {
                "visual_qa": {"type": "object",
                              "required_keys": ["status", "artifact_sha256"]},
            }
            store = DistributedStore(tmp)
            store.seed_artifacts({"filename": "clip.mp4"})
            store.enqueue_plan(plan)
            run_subprocess_workers(tmp, count=2, media=True)
            state = store.await_terminal(timeout=120)
            self.assertEqual(state["final"], "ACCEPTED", state)

            video_record = store.get_value("video")["value"]
            qa_record = store.get_value("visual_qa")["value"]
            self.assertEqual(qa_record["status"], "PASS", qa_record)
            self.assertEqual(qa_record["artifact_sha256"], video_record["sha256"])
            self.assertEqual(qa_record["artifact_id"], video_record["artifact_id"])
            self.assertEqual(len(events_of(store, "TASK_COMPLETED")), 2)

            manifest = store.build_release_manifest("visual-release", ["visual_qa"])
            self.assertEqual(manifest["status"], "RELEASED", manifest)
            self.assertEqual(manifest["qa"], {"visual_qa": "PASS"})
            journal = store.journal()
            self.assertIn("RELEASE_DECISION", {e["event"] for e in journal})


if __name__ == "__main__":
    unittest.main(verbosity=2)
