#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.9 — distributed queue, lease, visual QA and release gate tests."""
from __future__ import annotations

import hashlib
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

from distributed_v09 import EXECUTION_DESCRIPTOR_SCHEMA, RUN_SCHEMA, DistributedStore, DistributedWorker
from engine_v0_2 import canonical, digest
from operator_space_v06 import GoalSpec
from planner_v06 import DAGPlanner, ProcessCatalog, ProcessSpec
from runtime_v06 import WorkerRegistry

REPO = Path(__file__).resolve().parent
FFMPEG_AVAILABLE = shutil.which("ffmpeg") is not None
EVENT_LOG = None  # set by helpers


def plan_for(nodes: list[ProcessSpec], outputs: tuple[str, ...],
             goal_id: str, *, acceptance: dict | None = None,
             initial_artifacts: tuple[str, ...] = ()) -> dict:
    catalog = ProcessCatalog()
    for node in nodes:
        catalog.upsert(node, "test fixture")
    goal = GoalSpec(goal_id, outputs)
    plan = DAGPlanner(catalog).plan(
        goal,
        {node.capability for node in nodes},
        initial_artifacts=initial_artifacts,
    )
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


def complete_claim(store: DistributedStore, claim: dict, owner: str, outputs: dict) -> bool:
    return store.complete(
        claim["task_id"], owner, outputs,
        claim_generation=claim["claim_generation"],
        claimed_inputs=claim["input_revisions"],
        execution_descriptor={
            "schema": EXECUTION_DESCRIPTOR_SCHEMA,
            "runtime": {
                "module": "distributed_v09",
                "schema": RUN_SCHEMA,
                "python_implementation": sys.implementation.name,
                "python_version": ".".join(str(part) for part in sys.version_info[:3]),
                "source_sha256": hashlib.sha256(
                    Path(__file__).with_name("distributed_v09.py").read_bytes()
                ).hexdigest(),
            },
            "worker": {"capability": claim["capability"], "version": "fixture-1"},
            "task_contract": {
                "process_id": claim["task_id"],
                "requires": claim["requires"],
                "produces": claim["produces"],
                "resources": claim["resources"],
                "acceptance": claim["acceptance"],
            },
            "declared": claim["declared_execution_descriptor"],
        },
    )


def publish_revision(store: DistributedStore, name: str, value: dict, *,
                    producer: str, task_id: str | None,
                    parent_revisions: dict) -> dict:
    descriptor = {
        "schema": EXECUTION_DESCRIPTOR_SCHEMA,
        "runtime": {"module": "test_distributed_v09"},
        "worker": {"capability": "fixture.publish", "version": "1"},
        "declared": {"fixture": True},
    }
    conn = sqlite3.connect(str(store.db_path))
    try:
        conn.execute("BEGIN IMMEDIATE")
        store._publish_locked(
            conn, {name: value}, producer=producer, task_id=task_id,
            parent_revisions=parent_revisions,
            execution_descriptor=descriptor,
        )
        conn.commit()
    finally:
        conn.close()
    return store.latest_revisions()[name]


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
            self.assertTrue(complete_claim(store, second, "w2", {"x1": {"kind": "layout"}}))
            self.assertFalse(complete_claim(store, ghost, "ghost", {"x1": {}}))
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
            claim = store.claim("w1", ttl_seconds=60)
            self.assertIsNotNone(claim)
            self.assertFalse(complete_claim(store, claim, "w2", {"x1": {"kind": "x"}}))
            self.assertFalse(store.fail("solo", "w2", claim["claim_generation"], "intrusion"))
            self.assertTrue(complete_claim(store, claim, "w1", {"x1": {"kind": "x"}}))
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
                "no selected valid revision: out" in item
                for item in manifest["failures"]
            ))

    def test_release_gate_is_fail_closed_and_verifies_hashes(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.seed_artifacts({"story": "one two three"})
            store.enqueue_plan(plan_for(
                [ProcessSpec("solo", (), ("x1",), "fixture.a")], ("x1",), "gate",
            ))
            task = store.claim("w1", ttl_seconds=60)
            self.assertTrue(complete_claim(store, task, "w1", {"x1": {"kind": "layout"}}))
            manifest = store.build_release_manifest("gate", ["x1"])
            self.assertEqual(manifest["status"], "RELEASED", manifest)
            self.assertEqual(
                manifest["outputs"]["x1"]["derivation_id"],
                store.latest_revisions()["x1"]["derivation_id"],
            )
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

    def test_content_identity_and_derivation_identity_are_separate(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            roots = store.seed_artifacts({"root_a": {"v": 1}, "root_b": {"v": 2}})
            revisions = store.latest_revisions()
            value = {"frames": [1, 2, 3]}
            first = publish_revision(
                store, "same_output", value, producer="renderer",
                task_id="render-a", parent_revisions={"root_a": revisions["root_a"]},
            )
            repeated = publish_revision(
                store, "same_output", value, producer="renderer",
                task_id="render-a", parent_revisions={"root_a": revisions["root_a"]},
            )
            second = publish_revision(
                store, "same_output", value, producer="renderer",
                task_id="render-b", parent_revisions={"root_b": revisions["root_b"]},
            )
            self.assertEqual(first["artifact_id"], second["artifact_id"])
            self.assertEqual(first["derivation_id"], repeated["derivation_id"])
            self.assertNotEqual(first["derivation_id"], second["derivation_id"])
            derivations = store.get_derivations("same_output", first["artifact_id"])
            self.assertEqual(len(derivations), 2)
            reopened = DistributedStore(tmp)
            self.assertEqual(len(reopened.get_derivations("same_output", first["artifact_id"])), 2)
            self.assertEqual(store.verify_integrity(), [])

    def test_same_content_new_derivation_rejects_stale_claim(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.seed_artifacts({"root_a": {"v": 1}, "root_b": {"v": 2}})
            roots = store.latest_revisions()
            first = publish_revision(
                store, "source", {"payload": "identical"},
                producer="source-builder", task_id="source-a",
                parent_revisions={"root_a": roots["root_a"]},
            )
            store.enqueue_plan(plan_for(
                [ProcessSpec("consume", ("source",), ("result",), "fixture.a")],
                ("result",), "same-bytes-new-derivation",
                initial_artifacts=("source",),
            ))
            claim = store.claim("worker", ttl_seconds=30)
            self.assertEqual(claim["input_revisions"]["source"], first)
            second = publish_revision(
                store, "source", {"payload": "identical"},
                producer="source-builder", task_id="source-b",
                parent_revisions={"root_b": roots["root_b"]},
            )
            self.assertEqual(first["artifact_id"], second["artifact_id"])
            self.assertNotEqual(first["derivation_id"], second["derivation_id"])
            self.assertFalse(complete_claim(store, claim, "worker", {"result": {"ok": True}}))
            state = store.run_state()
            self.assertEqual(state["queued"], 1)
            events = events_of(store, "TASK_REQUEUED_STALE_INPUTS")
            self.assertEqual(len(events), 1)
            next_claim = store.claim("worker-2", ttl_seconds=30)
            self.assertEqual(next_claim["input_revisions"]["source"], second)

    def test_worker_reads_claimed_revision_even_if_latest_changes_before_read(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.seed_artifacts({"root_a": {"v": "a"}, "root_b": {"v": "b"}})
            roots = store.latest_revisions()
            first = publish_revision(
                store, "source", {"payload": "old"},
                producer="source-builder", task_id="source-v1",
                parent_revisions={"root_a": roots["root_a"]},
            )
            store.enqueue_plan(plan_for(
                [ProcessSpec("consume", ("source",), ("result",), "fixture.consume")],
                ("result",), "pinned-read", initial_artifacts=("source",),
            ))

            class SwitchAfterClaimStore(DistributedStore):
                switched = False

                def claim(self, owner, ttl_seconds=60.0):
                    claim = super().claim(owner, ttl_seconds)
                    if claim is not None and not self.switched:
                        self.switched = True
                        publish_revision(
                            self, "source", {"payload": "new"},
                            producer="source-builder", task_id="source-v2",
                            parent_revisions={"root_b": roots["root_b"]},
                        )
                    return claim

            switched_store = SwitchAfterClaimStore(tmp)
            observed = []
            registry = WorkerRegistry()
            registry.register(
                "fixture.consume",
                lambda inputs: (
                    observed.append(inputs["source"]["payload"])
                    or {"result": {"observed": inputs["source"]["payload"]}}
                ),
                version="consumer-1",
            )
            worker = DistributedWorker("worker", switched_store, registry)
            first_run = worker.run_once()
            self.assertEqual(first_run["result"], "REJECTED")
            self.assertEqual(observed, ["old"])
            second_run = worker.run_once()
            self.assertEqual(second_run["result"], "COMPLETED")
            self.assertEqual(observed, ["old", "new"])
            self.assertEqual(switched_store.get_value("result")["value"], {"observed": "new"})
            self.assertEqual(switched_store.get_value("result")["parent_revisions"]["source"],
                             switched_store.latest_revisions()["source"])
            self.assertEqual(switched_store.verify_integrity(), [])

    def test_read_rejects_tampered_ancestor_content(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.seed_artifacts({"root": {"value": "original"}})
            root_revision = store.latest_revisions()["root"]
            publish_revision(
                store, "child", {"derived": True}, producer="child-builder",
                task_id="child-task", parent_revisions={"root": root_revision},
            )
            with sqlite3.connect(str(Path(tmp) / "state.db")) as db:
                db.execute(
                    "UPDATE artifacts SET value=? WHERE name='root'",
                    ('{"value":"tampered"}',),
                )
                db.commit()
            with self.assertRaisesRegex(ValueError, "artifact content/provenance integrity failure: root"):
                store.get_value("child")

    def test_derivation_record_tampering_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            artifact_id = store.seed_artifacts({"source": {"fact": "verified"}})["source"]
            with sqlite3.connect(str(Path(tmp) / "state.db")) as db:
                db.execute(
                    "UPDATE derivations SET parent_revisions=? "
                    "WHERE name='source' AND artifact_id=?",
                    ('{"forged":{"artifact_id":"x","derivation_id":"y"}}', artifact_id),
                )
                db.commit()
            failures = store.verify_integrity()
            self.assertTrue(any("derivation record hash mismatch" in item
                                for item in failures), failures)
            with self.assertRaisesRegex(ValueError, "derivation provenance integrity"):
                store.get_derivations("source", artifact_id)

    def test_claim_generation_fences_reused_owner_after_lease_takeover(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [ProcessSpec("solo", (), ("out",), "fixture.a")],
                ("out",), "fencing-generation",
            ))
            old_claim = store.claim("reused-owner", ttl_seconds=0.1)
            time_module = __import__("time")
            time_module.sleep(0.2)
            new_claim = store.claim("reused-owner", ttl_seconds=30)
            self.assertGreater(new_claim["claim_generation"], old_claim["claim_generation"])
            self.assertFalse(complete_claim(store, old_claim, "reused-owner", {"out": {"old": True}}))
            self.assertTrue(complete_claim(store, new_claim, "reused-owner", {"out": {"new": True}}))
            self.assertEqual(store.get_value("out")["value"], {"new": True})

    def test_abandon_does_not_consume_failure_budget(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [ProcessSpec("solo", (), ("out",), "fixture.missing")],
                ("out",), "abandon-budget",
            ), max_attempts=1)
            first = store.claim("worker-a", ttl_seconds=30)
            self.assertEqual(first["attempt"], 1)
            self.assertTrue(store.abandon(
                "solo", "worker-a", first["claim_generation"],
                "CAPABILITY_NOT_REGISTERED",
            ))
            with sqlite3.connect(str(store.db_path)) as db:
                status, attempt = db.execute(
                    "SELECT status, attempt FROM tasks WHERE process_id='solo'"
                ).fetchone()
            self.assertEqual((status, attempt), ("QUEUED", 0))
            second = store.claim("worker-b", ttl_seconds=30)
            self.assertIsNotNone(second)
            self.assertEqual(second["attempt"], 1)

    def test_worker_exception_messages_are_not_persisted(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [ProcessSpec("solo", (), ("out",), "fixture.explode")],
                ("out",), "error-redaction",
            ))
            registry = WorkerRegistry()

            def explode(_):
                raise RuntimeError("SECRET_SENTINEL_DO_NOT_PERSIST")

            registry.register("fixture.explode", explode, version="1")
            result = DistributedWorker("worker", store, registry).run_once()
            self.assertEqual(result["result"], "FAILED")
            serialized = json.dumps(store.journal(), sort_keys=True)
            self.assertNotIn("SECRET_SENTINEL_DO_NOT_PERSIST", serialized)
            self.assertEqual(store.run_state()["errors"]["solo"], "RuntimeError")

    def test_execution_descriptor_binds_worker_version_and_declared_parameters(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            plan = plan_for(
                [ProcessSpec("render", (), ("video",), "fixture.render")],
                ("video",), "execution-descriptor",
            )
            plan["nodes"][0]["execution_descriptor"] = {
                "provider": {"id": "fixture-provider", "version": "2026.12"},
                "model": {"id": "fixture-model", "version": "3"},
                "parameters": {"fps": 24, "width": 1920, "height": 1080},
            }
            store.enqueue_plan(plan)
            registry = WorkerRegistry()
            registry.register(
                "fixture.render", lambda _: {"video": {"frames": 24}},
                version="renderer-build-7",
            )
            result = DistributedWorker("worker", store, registry).run_until_terminal(timeout=5)
            self.assertEqual(result["final"], "ACCEPTED", result)
            descriptor = store.get_value("video")["execution_descriptor"]
            self.assertEqual(descriptor["worker"]["version"], "renderer-build-7")
            self.assertEqual(
                descriptor["runtime"]["source_sha256"],
                hashlib.sha256(Path(__file__).with_name("distributed_v09.py").read_bytes()).hexdigest(),
            )
            self.assertEqual(descriptor["declared"]["provider"]["id"], "fixture-provider")
            self.assertEqual(descriptor["declared"]["parameters"]["fps"], 24)
            self.assertEqual(store.verify_integrity(), [])

    def test_task_id_cannot_be_reused_with_changed_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            original = plan_for(
                [ProcessSpec("same-id", (), ("out",), "fixture.v1")],
                ("out",), "contract-v1",
            )
            changed = plan_for(
                [ProcessSpec("same-id", (), ("out",), "fixture.v2")],
                ("out",), "contract-v2",
            )
            store.enqueue_plan(original)
            with self.assertRaisesRegex(ValueError, "task identity collision"):
                store.enqueue_plan(changed)

    def test_scoped_integrity_keeps_invalidated_ancestor_context(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.seed_artifacts({"root": {"version": 1}})
            root = store.latest_revisions()["root"]
            child = publish_revision(
                store, "child", {"value": "child"}, producer="child-builder",
                task_id="child-task", parent_revisions={"root": root},
            )
            grandchild = publish_revision(
                store, "grandchild", {"value": "grandchild"},
                producer="grandchild-builder", task_id="grandchild-task",
                parent_revisions={"child": child},
            )

            # Changing the root invalidates both descendants. Simulate a damaged
            # ledger that lost the grandchild invalidation and reselected it.
            store.seed_artifacts({"root": {"version": 2}})
            with sqlite3.connect(str(store.db_path)) as db:
                db.execute(
                    "DELETE FROM derivation_invalidations WHERE name='grandchild'"
                )
                db.execute(
                    "UPDATE latest SET derivation_id=? WHERE name='grandchild'",
                    (grandchild["derivation_id"],),
                )

            failures = store.verify_integrity(names=["grandchild"])
            self.assertTrue(any(
                "derivation depends on invalidated parent" in item
                for item in failures
            ), failures)

    def test_derivation_change_invalidates_only_affected_descendants(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.seed_artifacts({
                "root_a": {"v": "a"},
                "root_b": {"v": "b"},
                "source": {"v": "source"},
                "other_source": {"v": "other"},
            })
            initial = store.latest_revisions()
            store.enqueue_plan(plan_for([
                ProcessSpec("child_task", ("source",), ("child_out",), "fixture.child"),
                ProcessSpec("grandchild_task", ("child_out",), ("grandchild_out",), "fixture.grandchild"),
                ProcessSpec("unrelated_task", ("other_source",), ("unrelated_out",), "fixture.other"),
            ], ("grandchild_out", "unrelated_out"), "targeted-invalidation",
                initial_artifacts=("source", "other_source")))
            child_alternative = publish_revision(
                store, "child_out", {"v": "child"}, producer="child_task",
                task_id="child_task", parent_revisions={"other_source": initial["other_source"]},
            )
            child_revision = publish_revision(
                store, "child_out", {"v": "child"}, producer="child_task",
                task_id="child_task", parent_revisions={"source": initial["source"]},
            )
            self.assertEqual(child_alternative["artifact_id"], child_revision["artifact_id"])
            self.assertNotEqual(child_alternative["derivation_id"], child_revision["derivation_id"])
            grandchild_revision = publish_revision(
                store, "grandchild_out", {"v": "grandchild"}, producer="grandchild_task",
                task_id="grandchild_task", parent_revisions={"child_out": child_revision},
            )
            unrelated_revision = publish_revision(
                store, "unrelated_out", {"v": "unrelated"}, producer="unrelated_task",
                task_id="unrelated_task", parent_revisions={"other_source": initial["other_source"]},
            )
            db = sqlite3.connect(str(store.db_path))
            try:
                db.execute("UPDATE tasks SET status='DONE', attempt=2 WHERE process_id IN "
                           "('child_task','grandchild_task','unrelated_task')")
                db.commit()
            finally:
                db.close()

            new_source = publish_revision(
                store, "source", {"v": "source"}, producer="source-builder-v2",
                task_id="source-v2", parent_revisions={"root_b": initial["root_b"]},
            )
            selected = store.latest_revisions()
            self.assertNotIn("child_out", selected)
            self.assertNotIn("grandchild_out", selected)
            self.assertEqual(selected["unrelated_out"], unrelated_revision)
            with sqlite3.connect(str(store.db_path)) as db:
                rows = db.execute(
                    "SELECT process_id, status, attempt FROM tasks"
                ).fetchall()
                statuses = {row[0]: (row[1], row[2]) for row in rows}
            self.assertEqual(statuses["child_task"], ("QUEUED", 0))
            self.assertEqual(statuses["grandchild_task"], ("QUEUED", 0))
            self.assertEqual(statuses["unrelated_task"], ("DONE", 2))
            child_derivations = store.get_derivations("child_out")
            self.assertTrue(any(x["derivation_id"] == child_revision["derivation_id"]
                                and x["invalidated"] for x in child_derivations))
            self.assertTrue(any(x["derivation_id"] == child_alternative["derivation_id"]
                                and not x["invalidated"] for x in child_derivations))
            self.assertTrue(any(x["derivation_id"] == grandchild_revision["derivation_id"]
                                for x in store.get_derivations("grandchild_out")))
            self.assertEqual(store.verify_integrity(), [])
            reopened = DistributedStore(tmp)
            reopened_selected = reopened.latest_revisions()
            self.assertNotIn("child_out", reopened_selected)
            self.assertNotIn("grandchild_out", reopened_selected)
            self.assertEqual(reopened_selected["unrelated_out"], unrelated_revision)
            self.assertEqual(len(reopened.get_derivations("unrelated_out")), 1)
            self.assertEqual(reopened.verify_integrity(), [])

    def test_store_v2_migrates_spawned_by_with_one_upgrade_event(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.seed_artifacts({"legacy": {"value": 1}})
            with sqlite3.connect(str(Path(tmp) / "state.db")) as db:
                db.execute("ALTER TABLE tasks DROP COLUMN spawned_by")
                fields = json.loads(db.execute(
                    "SELECT fields FROM events WHERE event='STORE_CREATED' ORDER BY seq LIMIT 1"
                ).fetchone()[0])
                fields["schema"] = "GENESIS-DISTRIBUTED-STORE-2"
                db.execute(
                    "UPDATE events SET fields=? WHERE event='STORE_CREATED'",
                    (json.dumps(fields, sort_keys=True, separators=(",", ":")),),
                )
                db.commit()

            migrated = DistributedStore(tmp)
            with sqlite3.connect(str(Path(tmp) / "state.db")) as db:
                columns = {row[1] for row in db.execute("PRAGMA table_info(tasks)")}
            self.assertIn("spawned_by", columns)
            upgrades = events_of(migrated, "STORE_SCHEMA_UPGRADED")
            self.assertEqual(len(upgrades), 1)
            self.assertEqual(upgrades[0]["fields"]["from_schema"], "GENESIS-DISTRIBUTED-STORE-2")
            self.assertEqual(upgrades[0]["fields"]["to_schema"], "GENESIS-DISTRIBUTED-STORE-3")
            self.assertIn("tasks.spawned_by", upgrades[0]["fields"]["migrations"])
            reopened = DistributedStore(tmp)
            self.assertEqual(len(events_of(reopened, "STORE_SCHEMA_UPGRADED")), 1)

    def test_legacy_derivations_are_backfilled_on_reopen(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.seed_artifacts({"legacy": {"value": 7}})
            with sqlite3.connect(str(Path(tmp) / "state.db")) as db:
                db.execute("DROP TABLE derivation_invalidations")
                db.execute("DROP TABLE derivations")
                db.execute("ALTER TABLE latest DROP COLUMN derivation_id")
                db.execute("ALTER TABLE tasks DROP COLUMN claim_inputs")
                db.execute("ALTER TABLE tasks DROP COLUMN claim_generation")
                db.execute("ALTER TABLE tasks DROP COLUMN execution_descriptor")
                fields = json.loads(db.execute(
                    "SELECT fields FROM events WHERE event='STORE_CREATED' ORDER BY seq LIMIT 1"
                ).fetchone()[0])
                fields["schema"] = "GENESIS-DISTRIBUTED-STORE-1"
                db.execute(
                    "UPDATE events SET fields=? WHERE event='STORE_CREATED'",
                    (json.dumps(fields, sort_keys=True, separators=(",", ":")),),
                )
                db.commit()
            reopened = DistributedStore(tmp)
            selected = reopened.latest_revisions()["legacy"]
            value = reopened.get_value("legacy", revision=selected)
            self.assertEqual(value["value"], {"value": 7})
            self.assertTrue(value["execution_descriptor"]["legacy"])
            self.assertEqual(reopened.run_state()["schema"], RUN_SCHEMA)
            upgrades = events_of(reopened, "STORE_SCHEMA_UPGRADED")
            self.assertEqual(len(upgrades), 1)
            self.assertEqual(upgrades[0]["fields"]["from_schema"], "GENESIS-DISTRIBUTED-STORE-1")
            self.assertEqual(upgrades[0]["fields"]["to_schema"], "GENESIS-DISTRIBUTED-STORE-3")
            self.assertEqual(reopened.verify_integrity(), [])
            reopened_again = DistributedStore(tmp)
            self.assertEqual(len(events_of(reopened_again, "STORE_SCHEMA_UPGRADED")), 1)
            self.assertEqual(len(reopened_again.get_derivations("legacy")), 1)

    def test_heartbeat_extends_only_own_live_lease(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [ProcessSpec("solo", (), ("x1",), "fixture.a")], ("x1",), "beat",
            ))
            claim = store.claim("w1", ttl_seconds=30)
            self.assertIsNotNone(claim)
            self.assertTrue(store.heartbeat("solo", "w1", 30, claim["claim_generation"]))
            self.assertFalse(store.heartbeat("solo", "intruder", 30, claim["claim_generation"]))
            self.assertFalse(store.heartbeat("missing-task", "w1", 30, claim["claim_generation"]))


class ReplacementRecoveryTests(unittest.TestCase):
    """v0.11 — recovery is replacement: a finally-FAILED implementation is
    SUPERSEDED and a different implementation carries on the contract."""

    QA_RULE = {"qa_report": {"field_equals": {"status": "PASS"}}}

    def _system(self):
        """render -> (qa-bad | qa-good) -> package; planner picks qa-bad (cheaper)."""
        nodes = [
            ProcessSpec("render", (), ("master_video",), "test.render"),
            ProcessSpec("qa-bad", ("master_video",), ("qa_report",),
                        "test.qa.bad", cost=1.0),
            ProcessSpec("qa-good", ("master_video",), ("qa_report",),
                        "test.qa.good", cost=2.0),
            ProcessSpec("package", ("master_video", "qa_report"),
                        ("final_movie",), "test.package"),
        ]
        plan = plan_for(nodes, ("final_movie",), "replacement",
                        acceptance=self.QA_RULE)
        catalog = ProcessCatalog()
        for node in nodes:
            catalog.upsert(node, "replacement fixture")
        registry = WorkerRegistry()
        registry.register("test.render",
                          lambda _: {"master_video": {"sha": "v1"}},
                          version="render-1")
        registry.register("test.qa.bad",
                          lambda _: (_ for _ in ()).throw(RuntimeError("bad QA down")),
                          version="qa-bad-1")
        registry.register("test.qa.good",
                          lambda _: {"qa_report": {"status": "PASS"}},
                          version="qa-good-1")
        registry.register("test.package",
                          lambda v: {"final_movie": {"video": v["master_video"],
                                                     "qa": v["qa_report"]}},
                          version="package-1")
        return plan, catalog, registry

    def test_failed_implementation_is_replaced_and_run_completes(self):
        with tempfile.TemporaryDirectory() as tmp:
            plan, catalog, registry = self._system()
            store = DistributedStore(tmp)
            store.enqueue_plan(plan, max_attempts=2)
            worker = DistributedWorker("w1", store, registry)
            state = worker.run_until_terminal(timeout=60)
            self.assertEqual(state["final"], "FAILED", state)
            failed = store.failed_tasks()
            self.assertEqual([t["task_id"] for t in failed], ["qa-bad"])

            replacement = {
                "process_id": "qa-good", "capability": "test.qa.good",
                "requires": ["master_video"], "produces": ["qa_report"],
                "resources": [], "acceptance": self.QA_RULE,
            }
            result = store.spawn_replacement("qa-bad", replacement,
                                             spawned_by="orchestrator-1")
            self.assertEqual(result, {"accepted": True, "task_id": "qa-good",
                                      "spawned_by": "qa-bad",
                                      "authority": "orchestrator-1"})

            state = worker.run_until_terminal(timeout=60)
            self.assertEqual(state["final"], "ACCEPTED", state)
            self.assertEqual(state["superseded"], 1)
            self.assertEqual(state["done"], 3)
            self.assertEqual(store.get_value("qa_report")["producer"], "qa-good")
            self.assertEqual(store.get_value("qa_report")["value"]["status"], "PASS")
            spawned = events_of(store, "REPLACEMENT_SPAWNED")
            self.assertEqual(len(spawned), 1)
            self.assertEqual(spawned[0]["fields"]["spawned_by"], "qa-bad")
            self.assertEqual(len(events_of(store, "TASK_SUPERSEDED")), 1)
            manifest = store.build_release_manifest("replacement", ["final_movie"])
            self.assertEqual(manifest["status"], "RELEASED", manifest)

    def test_replacement_validations_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            plan, catalog, registry = self._system()
            store = DistributedStore(tmp)
            store.enqueue_plan(plan, max_attempts=1)
            worker = DistributedWorker("w1", store, registry)
            state = worker.run_until_terminal(timeout=60)
            self.assertEqual(state["final"], "FAILED", state)

            # Refusal 1: replacement does not cover the failed outputs.
            narrow = {"process_id": "qa-alt", "capability": "test.qa.good",
                      "requires": ["master_video"], "produces": ["other"],
                      "resources": [], "acceptance": {}}
            result = store.spawn_replacement("qa-bad", narrow,
                                             spawned_by="orchestrator-1")
            self.assertFalse(result["accepted"])
            self.assertIn("must cover failed outputs", result["reason"])

            # Refusal 2: unresolvable requirement inside the current run.
            ghost = {"process_id": "qa-alt", "capability": "test.qa.good",
                     "requires": ["ghost"], "produces": ["qa_report"],
                     "resources": [], "acceptance": {}}
            result = store.spawn_replacement("qa-bad", ghost,
                                             spawned_by="orchestrator-1")
            self.assertFalse(result["accepted"])
            self.assertIn("unsatisfiable", result["reason"])

            # Refusal 3: replacing a DONE task is not replacement.
            done = {"process_id": "qa-alt", "capability": "test.qa.good",
                    "requires": ["master_video"], "produces": ["qa_report"],
                    "resources": [], "acceptance": {}}
            result = store.spawn_replacement("render", done,
                                             spawned_by="orchestrator-1")
            self.assertFalse(result["accepted"])
            self.assertIn("FAILED tasks only", result["reason"])

            # Refusal 4: silent re-execution of an existing implementation.
            dup = {"process_id": "package", "capability": "test.package",
                   "requires": ["master_video"], "produces": ["qa_report"],
                   "resources": [], "acceptance": {}}
            result = store.spawn_replacement("qa-bad", dup,
                                             spawned_by="orchestrator-1")
            self.assertFalse(result["accepted"])
            self.assertIn("already enqueued", result["reason"])

            # Nothing changed: the run is still honestly FAILED.
            state = store.run_state()
            self.assertEqual(state["final"], "FAILED")
            self.assertEqual(state["superseded"], 0)
            self.assertEqual(store.failed_tasks()[0]["task_id"], "qa-bad")

    def test_superseded_tasks_are_never_claimed(self):
        with tempfile.TemporaryDirectory() as tmp:
            plan, catalog, registry = self._system()
            store = DistributedStore(tmp)
            store.enqueue_plan(plan, max_attempts=1)
            worker = DistributedWorker("w1", store, registry)
            worker.run_until_terminal(timeout=60)
            replacement = {"process_id": "qa-good", "capability": "test.qa.good",
                           "requires": ["master_video"], "produces": ["qa_report"],
                           "resources": [], "acceptance": self.QA_RULE}
            self.assertTrue(store.spawn_replacement(
                "qa-bad", replacement, spawned_by="orchestrator-1")["accepted"])
            for _ in range(4):
                task = store.claim("w2", ttl_seconds=60)
                if task is None:
                    break
                self.assertNotEqual(task["task_id"], "qa-bad")
                store.abandon(task["task_id"], "w2", task["claim_generation"], reason="drain")



    def test_external_seed_satisfies_replacement_input_and_acceptance_cannot_be_weakened(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            catalog = ProcessCatalog()
            catalog.upsert(ProcessSpec("bad", ("seed",), ("result",), "test.bad"), "bad implementation")
            plan = DAGPlanner(catalog).plan(
                GoalSpec("external-seed-replacement", ("result",)),
                {"test.bad"},
                initial_artifacts=("seed",),
            )
            plan["acceptance_criteria"] = {"result": {"field_equals": {"status": "PASS"}}}
            store.seed_artifacts({"seed": {"sha": "seed-v1"}})
            store.enqueue_plan(plan, max_attempts=1)
            registry = WorkerRegistry()
            registry.register("test.bad", lambda _: (_ for _ in ()).throw(RuntimeError("fail")), version="bad-1")
            worker = DistributedWorker("worker", store, registry)
            state = worker.run_until_terminal(timeout=30)
            self.assertEqual(state["final"], "FAILED", state)
            weaker = {
                "process_id": "good", "capability": "test.good",
                "requires": ["seed"], "produces": ["result"],
                "resources": [], "acceptance": {"result": {}},
            }
            refused = store.spawn_replacement("bad", weaker, spawned_by="orchestrator")
            self.assertFalse(refused["accepted"])
            self.assertIn("cannot weaken", refused["reason"])
            valid = dict(weaker)
            valid["acceptance"] = {"result": {"field_equals": {"status": "PASS"}}}
            accepted = store.spawn_replacement("bad", valid, spawned_by="orchestrator")
            self.assertTrue(accepted["accepted"], accepted)
            self.assertEqual(store.run_state()["superseded"], 1)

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


class R0DerivationLineageVerificationTests(unittest.TestCase):
    """Independent verification of the R0 acceptance criteria (#278, #276).

    Each method walks one issue's scenario end-to-end through the public
    store API, exactly as the issue bodies describe it, so every acceptance
    criterion maps to a named, greppable green test case:

    - #276: content-addressed collisions must keep both derivation lineages
      while the legacy artifact_id formula stays byte-identical.
    - #278: downstream invalidation must be derivation-aware — a stale claim
      is fenced at completion, and only descendants of the changed derivation
      are invalidated.
    """

    def test_issue_276_content_collision_preserves_both_derivation_lineages(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.seed_artifacts({"root_a": {"v": 1}, "root_b": {"v": 2}})
            roots = store.latest_revisions()
            value = {"frames": [1, 2, 3]}

            # Acceptance 1: same name + same bytes + same derivation is idempotent.
            first = publish_revision(
                store, "out", value, producer="renderer", task_id="t1",
                parent_revisions={"root_a": roots["root_a"]},
            )
            repeated = publish_revision(
                store, "out", value, producer="renderer", task_id="t1",
                parent_revisions={"root_a": roots["root_a"]},
            )
            self.assertEqual(first, repeated)
            self.assertEqual(len(store.get_derivations("out")), 1)

            # Acceptance 2: identical bytes from a different producer/task and
            # parent revision keep the same content ID but a second derivation.
            second = publish_revision(
                store, "out", value, producer="renderer", task_id="t2",
                parent_revisions={"root_b": roots["root_b"]},
            )
            self.assertEqual(first["artifact_id"], second["artifact_id"])
            self.assertNotEqual(first["derivation_id"], second["derivation_id"])
            witnesses = store.get_derivations("out", first["artifact_id"])
            self.assertEqual(len(witnesses), 2)
            self.assertFalse(any(w["invalidated"] for w in witnesses))
            # Both lineages survive a store reopen (append-only evidence).
            self.assertEqual(
                len(DistributedStore(tmp).get_derivations("out", first["artifact_id"])),
                2,
            )
            self.assertEqual(store.verify_integrity(), [])

            # The legacy content identity formula is preserved exactly.
            frozen = json.loads(canonical(value))
            self.assertEqual(
                first["artifact_id"],
                digest({"name": "out", "content_sha256": digest(frozen)}),
            )

            # Acceptance 3: different bytes always produce different digests.
            third = publish_revision(
                store, "out", {"frames": [1, 2, 3, 4]}, producer="renderer",
                task_id="t3", parent_revisions={"root_a": roots["root_a"]},
            )
            self.assertNotEqual(first["artifact_id"], third["artifact_id"])

            # Acceptance 6: tampering in content records is detected (the
            # derivation-record case is covered by
            # test_derivation_record_tampering_is_detected).
            with sqlite3.connect(str(store.db_path)) as db:
                db.execute(
                    "UPDATE artifacts SET value='{\"frames\": [9]}' WHERE name='out'"
                )
                db.commit()
            self.assertTrue(store.verify_integrity())

    def test_issue_278_invalidation_is_derivation_aware_and_targeted(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.seed_artifacts({"root_a": {"v": "a"}, "root_b": {"v": "b"}})
            roots = store.latest_revisions()

            # A source with two byte-identical derivations from different
            # parents; the selected revision at claim time is the first.
            first = publish_revision(
                store, "source", {"payload": "identical"},
                producer="source-builder", task_id="s-a",
                parent_revisions={"root_a": roots["root_a"]},
            )
            store.enqueue_plan(plan_for(
                [ProcessSpec("consume", ("source",), ("result",), "fixture.a")],
                ("result",), "derivation-aware", initial_artifacts=("source",),
            ))
            claim = store.claim("worker", ttl_seconds=30)
            self.assertEqual(claim["input_revisions"]["source"], first)

            # Acceptance 3: publish D2 with the same bytes under the same
            # name; the content ID cannot change but the derivation does.
            second = publish_revision(
                store, "source", {"payload": "identical"},
                producer="source-builder", task_id="s-b",
                parent_revisions={"root_b": roots["root_b"]},
            )
            self.assertEqual(first["artifact_id"], second["artifact_id"])
            self.assertNotEqual(first["derivation_id"], second["derivation_id"])

            # Strict mode by default: the stale completion is rejected and
            # the task is requeued for the new revision pair.
            self.assertFalse(
                complete_claim(store, claim, "worker", {"result": {"ok": True}})
            )
            self.assertEqual(len(events_of(store, "TASK_REQUEUED_STALE_INPUTS")), 1)
            self.assertEqual(store.run_state()["queued"], 1)
            next_claim = store.claim("worker-2", ttl_seconds=30)
            self.assertEqual(next_claim["input_revisions"]["source"], second)
            self.assertTrue(
                complete_claim(store, next_claim, "worker-2", {"result": {"ok": True}})
            )

            # Acceptance 5: repeating the exact same execution (same producer,
            # task, parent revision pair and descriptor) is idempotent, and
            # acceptance 6: the content-identical but derivation-distinct
            # output keeps both lineage witnesses.
            republished = publish_revision(
                store, "result", {"ok": True}, producer="consume",
                task_id="consume", parent_revisions={"source": second},
            )
            self.assertNotEqual(
                republished["derivation_id"],
                store.get_derivations(
                    "result", republished["artifact_id"]
                )[0]["derivation_id"],
            )
            again = publish_revision(
                store, "result", {"ok": True}, producer="consume",
                task_id="consume", parent_revisions={"source": second},
            )
            self.assertEqual(republished, again)
            self.assertEqual(
                len(store.get_derivations("result", republished["artifact_id"])), 2
            )

            # Acceptance 4: a change to one upstream derivation invalidates
            # only descendants whose dependency edge references it; an
            # unrelated branch keeps its selected revision and DONE task.
            unrelated = publish_revision(
                store, "unrelated", {"v": "u"}, producer="unrelated-builder",
                task_id="u-task", parent_revisions={"root_b": roots["root_b"]},
            )
            publish_revision(
                store, "source", {"payload": "identical"},
                producer="source-builder-v2", task_id="s-c",
                parent_revisions={"root_b": roots["root_b"]},
            )
            selected = store.latest_revisions()
            self.assertNotIn("result", selected)  # descendant unselected
            self.assertEqual(selected["unrelated"], unrelated)
            with sqlite3.connect(str(store.db_path)) as db:
                statuses = dict(
                    db.execute("SELECT process_id, status FROM tasks").fetchall()
                )
            self.assertEqual(statuses["consume"], "QUEUED")
            self.assertEqual(store.verify_integrity(), [])

            # Acceptance 8: the release manifest binds the exact selected
            # derivation for each accepted output.
            manifest = store.build_release_manifest("derivation-aware", ["unrelated"])
            self.assertEqual(manifest["status"], "RELEASED", manifest)
            self.assertEqual(
                manifest["outputs"]["unrelated"]["derivation_id"],
                unrelated["derivation_id"],
            )
            decision = events_of(store, "RELEASE_DECISION")[-1]
            self.assertEqual(
                decision["fields"]["accepted_revisions"]["unrelated"], unrelated
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
