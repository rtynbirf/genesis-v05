#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Runtime execution, provenance, retries, cache and recovery tests."""
import json
import tempfile
import threading
import unittest
from pathlib import Path

from operator_space_v06 import GoalSpec
from planner_v06 import DAGPlanner, ProcessCatalog, ProcessSpec
from runtime_v06 import ArtifactRegistry, ExecutionEngine, WorkerRegistry


class TestRuntimeV06(unittest.TestCase):
    def setUp(self):
        self.catalog = ProcessCatalog()
        self.catalog.upsert(
            ProcessSpec("research", (), ("science_card",), "research", 1),
            "register research",
        )
        self.catalog.upsert(
            ProcessSpec("write", ("science_card",), ("screenplay",), "writing", 1),
            "register writer",
        )
        self.catalog.upsert(
            ProcessSpec("storyboard", ("screenplay",), ("storyboard",), "visual", 1),
            "register storyboard",
        )
        self.catalog.upsert(
            ProcessSpec("voice", ("screenplay",), ("voice_track",), "audio", 1),
            "register voice",
        )
        self.catalog.upsert(
            ProcessSpec("animate", ("storyboard", "voice_track"), ("animatic",), "animation", 2),
            "register animation",
        )
        self.catalog.upsert(
            ProcessSpec("render", ("animatic",), ("master_video",), "render", 2),
            "register renderer",
        )
        self.workers = WorkerRegistry()
        self.workers.register("research", lambda _: {"science_card": {"facts": ["verified"]}})
        self.workers.register("writing", lambda x: {"screenplay": {"based_on": x["science_card"]}})
        self.workers.register("visual", lambda x: {"storyboard": {"script": x["screenplay"]}})
        self.workers.register("audio", lambda x: {"voice_track": {"script": x["screenplay"]}})
        self.workers.register("animation", lambda x: {"animatic": {"shots": [x["storyboard"], x["voice_track"]]}})
        self.workers.register("render", lambda x: {"master_video": {"container": "mp4", "animatic": x["animatic"]}})
        self.planner = DAGPlanner(self.catalog)
        self.goal = GoalSpec("cartoon-master", ("master_video",))
        self.plan = self.planner.plan(self.goal, self.workers.capabilities)

    def test_executes_pipeline_and_records_provenance(self):
        engine = ExecutionEngine(self.catalog, self.workers)
        run = engine.execute(self.plan)
        self.assertEqual(run["status"], "ACCEPTED")
        self.assertEqual(len(run["tasks"]), 6)
        master = engine.artifacts.get("master_video")
        self.assertIsNotNone(master)
        self.assertEqual(master["producer"], "render")
        self.assertIn("animatic", master["parent_artifacts"])

    def test_retry_recovers_transient_worker_failure(self):
        attempts = {"n": 0}
        def flaky(_):
            attempts["n"] += 1
            if attempts["n"] == 1:
                raise RuntimeError("temporary renderer outage")
            return {"master_video": {"ok": True}}

        catalog = ProcessCatalog()
        catalog.upsert(ProcessSpec("render", (), ("master_video",), "render"), "test")
        workers = WorkerRegistry()
        workers.register("render", flaky)
        planner = DAGPlanner(catalog)
        plan = planner.plan(GoalSpec("master", ("master_video",)), workers.capabilities)
        run = ExecutionEngine(catalog, workers).execute(plan, max_retries=1)
        self.assertEqual(run["status"], "ACCEPTED")
        self.assertEqual(run["tasks"]["render"]["attempts"], 2)

    def test_idempotent_cache_reuses_accepted_outputs(self):
        calls = {"n": 0}
        def worker(_):
            calls["n"] += 1
            return {"master_video": {"ok": True}}

        catalog = ProcessCatalog()
        catalog.upsert(ProcessSpec("render", (), ("master_video",), "render"), "test")
        workers = WorkerRegistry()
        workers.register("render", worker)
        planner = DAGPlanner(catalog)
        plan = planner.plan(GoalSpec("master", ("master_video",)), workers.capabilities)
        registry = ArtifactRegistry()
        engine = ExecutionEngine(catalog, workers, registry)
        first = engine.execute(plan)
        second = engine.execute(plan)
        self.assertEqual(first["status"], "ACCEPTED")
        self.assertEqual(second["tasks"]["render"]["status"], "REUSED")
        self.assertEqual(calls["n"], 1)

    def test_cancelled_task_blocks_downstream(self):
        engine = ExecutionEngine(self.catalog, self.workers)
        run = engine.execute(self.plan, cancelled_tasks={"voice"})
        self.assertEqual(run["tasks"]["voice"]["status"], "CANCELLED")
        self.assertEqual(run["tasks"]["animate"]["status"], "BLOCKED")
        self.assertEqual(run["status"], "PARTIAL")

    def test_failed_renderer_replans_to_alternative(self):
        self.catalog.upsert(
            ProcessSpec("render-fallback", ("animatic",), ("master_video",), "render_fallback", 3),
            "register fallback renderer",
        )
        self.workers.register("render", lambda _: (_ for _ in ()).throw(RuntimeError("renderer failed")))
        self.workers.register("render_fallback", lambda x: {"master_video": {"fallback": x["animatic"]}})
        result = ExecutionEngine(self.catalog, self.workers).execute_with_recovery(
            self.planner, self.goal, max_replans=1, max_retries=0
        )
        self.assertEqual(result["status"], "ACCEPTED")
        self.assertEqual(len(result["attempts"]), 2)
        final_run = result["attempts"][-1]["run"]
        self.assertEqual(final_run["tasks"]["render-fallback"]["status"], "ACCEPTED")

    def test_multi_output_publish_is_atomic(self):
        catalog = ProcessCatalog()
        catalog.upsert(
            ProcessSpec("bundle", (), ("left", "right"), "bundle"), "test"
        )
        workers = WorkerRegistry()
        workers.register("bundle", lambda _: {"left": {"ok": True}, "right": object()})
        planner = DAGPlanner(catalog)
        plan = planner.plan(GoalSpec("bundle", ("left", "right")), workers.capabilities)
        registry = ArtifactRegistry()
        run = ExecutionEngine(catalog, workers, registry).execute(plan, max_retries=0)
        self.assertEqual(run["status"], "FAILED")
        self.assertEqual(registry.snapshot()["artifact_count"], 0)
        self.assertEqual(registry.snapshot()["latest"], {})

    def test_stale_worker_result_is_rejected_after_input_changes(self):
        entered = threading.Event()
        release = threading.Event()
        catalog = ProcessCatalog()
        catalog.upsert(
            ProcessSpec("transform", ("source",), ("result",), "transform"),
            "stale input fencing test",
        )
        workers = WorkerRegistry()
        def slow_worker(inputs):
            entered.set()
            self.assertTrue(release.wait(timeout=3))
            return {"result": {"from": inputs["source"]}}
        workers.register("transform", slow_worker)
        planner = DAGPlanner(catalog)
        plan = planner.plan(
            GoalSpec("stale-fence", ("result",)), workers.capabilities,
            initial_artifacts=("source",),
        )
        registry = ArtifactRegistry()
        registry.seed({"source": {"revision": 1}})
        engine = ExecutionEngine(catalog, workers, registry)
        outcome = {}
        thread = threading.Thread(
            target=lambda: outcome.update(engine.execute(plan, max_retries=0))
        )
        thread.start()
        self.assertTrue(entered.wait(timeout=3))
        registry.publish("source", {"revision": 2}, producer="concurrent-update")
        release.set()
        thread.join(timeout=3)
        self.assertFalse(thread.is_alive())
        self.assertEqual(outcome["tasks"]["transform"]["status"], "FAILED")
        self.assertIn("stale task result", outcome["tasks"]["transform"]["errors"][0])
        self.assertIsNone(registry.get("result"))

    def test_worker_version_invalidates_idempotency_cache(self):
        calls = {"n": 0}
        def worker(_):
            calls["n"] += 1
            return {"master_video": {"version": calls["n"]}}

        catalog = ProcessCatalog()
        catalog.upsert(ProcessSpec("render", (), ("master_video",), "render"), "test")
        workers = WorkerRegistry()
        workers.register("render", worker, version="1")
        planner = DAGPlanner(catalog)
        plan = planner.plan(GoalSpec("master", ("master_video",)), workers.capabilities)
        engine = ExecutionEngine(catalog, workers, ArtifactRegistry())
        engine.execute(plan)
        workers.register("render", worker, version="2")
        second = engine.execute(plan)
        self.assertEqual(second["tasks"]["render"]["status"], "ACCEPTED")
        self.assertEqual(calls["n"], 2)

    def test_parallel_frontier_executes_concurrently(self):
        barrier = threading.Barrier(2)
        self.catalog.upsert(
            ProcessSpec("storyboard", ("screenplay",), ("storyboard",), "visual", 1),
            "replace visual worker operation",
        )
        self.catalog.upsert(
            ProcessSpec("voice", ("screenplay",), ("voice_track",), "audio", 1),
            "replace audio worker operation",
        )
        def visual(x):
            barrier.wait(timeout=3)
            return {"storyboard": {"script": x["screenplay"]}}
        def audio(x):
            barrier.wait(timeout=3)
            return {"voice_track": {"script": x["screenplay"]}}
        self.workers.register("visual", visual)
        self.workers.register("audio", audio)
        planner = DAGPlanner(self.catalog)
        plan = planner.plan(self.goal, self.workers.capabilities, max_parallel=4)
        run = ExecutionEngine(self.catalog, self.workers).execute(plan)
        self.assertEqual(run["status"], "ACCEPTED")


    def test_durable_registry_resumes_after_engine_restart(self):
        calls = {"n": 0}
        def render(_):
            calls["n"] += 1
            return {"master_video": {"rendered": True}}

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            catalog = ProcessCatalog()
            catalog.upsert(
                ProcessSpec("render", (), ("master_video",), "render"),
                "durable resume test",
            )
            workers = WorkerRegistry()
            workers.register("render", render, version="stable-1")
            planner = DAGPlanner(catalog)
            plan = planner.plan(
                GoalSpec("durable-master", ("master_video",)),
                workers.capabilities,
            )
            journal = root / "events.jsonl"

            first_registry = ArtifactRegistry(root / "registry")
            first = ExecutionEngine(
                catalog, workers, first_registry, journal
            ).execute(plan)
            self.assertEqual(first["status"], "ACCEPTED")

            # A fresh registry and engine simulate a process restart.
            second_registry = ArtifactRegistry(root / "registry")
            second = ExecutionEngine(
                catalog, workers, second_registry, journal
            ).execute(plan)
            self.assertEqual(second["status"], "ACCEPTED")
            self.assertEqual(second["tasks"]["render"]["status"], "REUSED")
            self.assertEqual(calls["n"], 1)
            self.assertEqual(
                second_registry.get("master_video")["producer"], "render"
            )
            events = [
                json.loads(line)
                for line in journal.read_text(encoding="utf-8").splitlines()
            ]
            self.assertEqual(
                [event["event"] for event in events].count("RUN_STARTED"), 2
            )
            self.assertEqual(
                [event["event"] for event in events].count("RUN_FINISHED"), 2
            )

    def test_durable_registry_rejects_tampered_artifact(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            registry = ArtifactRegistry(root)
            registry.publish("science_card", {"fact": "verified"}, "research")
            state_path = root / "registry.json"
            state = json.loads(state_path.read_text(encoding="utf-8"))
            artifact = next(iter(state["artifacts"].values()))
            artifact["value"]["fact"] = "tampered"
            state_path.write_text(
                json.dumps(state, ensure_ascii=False), encoding="utf-8"
            )
            with self.assertRaisesRegex(ValueError, "integrity failure"):
                ArtifactRegistry(root)


    def test_durable_registry_rejects_provenance_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            registry = ArtifactRegistry(root)
            registry.publish("science_card", {"fact": "verified"}, "research")
            state_path = root / "registry.json"
            state = json.loads(state_path.read_text(encoding="utf-8"))
            artifact = next(iter(state["artifacts"].values()))
            artifact["producer"] = "forged-producer"
            state_path.write_text(
                json.dumps(state, ensure_ascii=False), encoding="utf-8"
            )
            with self.assertRaisesRegex(ValueError, "provenance integrity"):
                ArtifactRegistry(root)


    def test_caller_supplied_approval_labels_never_authorize_execution(self):
        plan = dict(self.plan)
        plan["required_approvals"] = ["creative_signoff", "rights_clearance"]
        engine = ExecutionEngine(self.catalog, self.workers)
        for supplied in (None, set(), {"creative_signoff", "rights_clearance"}):
            with self.subTest(supplied=supplied):
                result = engine.execute(plan, approval_evidence=supplied)
                self.assertEqual(result["status"], "BLOCKED")
                self.assertEqual(
                    result["missing_approvals"],
                    ["creative_signoff", "rights_clearance"],
                )
                self.assertEqual(
                    result["approval_evidence_status"],
                    "UNAUTHENTICATED_CALLER_DECLARATIONS",
                )
                self.assertIn("cannot be authenticated", result["reason"])
                self.assertEqual(result["tasks"], {})


    def test_intent_acceptance_criteria_block_invalid_artifact(self):
        plan = dict(self.plan)
        plan["acceptance_criteria"] = {
            "master_video": {"type": "object", "required_keys": ["codec"]}
        }
        engine = ExecutionEngine(self.catalog, self.workers)
        run = engine.execute(plan, max_retries=0)
        self.assertEqual(run["status"], "FAILED")
        self.assertIsNone(engine.artifacts.get("master_video"))

    def test_failed_independent_qa_blocks_final_artifact(self):
        catalog = ProcessCatalog()
        catalog.upsert(
            ProcessSpec("render", (), ("master_video",), "render"),
            "render master",
        )
        catalog.upsert(
            ProcessSpec("independent-qa", ("master_video",), ("qa_report",), "qa"),
            "independent QA",
        )
        catalog.upsert(
            ProcessSpec("package", ("master_video", "qa_report"), ("final_artifact",), "package"),
            "release only after QA",
        )
        workers = WorkerRegistry()
        workers.register("render", lambda _: {"master_video": {"sha256": "abc"}})
        workers.register(
            "qa",
            lambda x: {"qa_report": {"status": "FAIL", "subject": x["master_video"]["sha256"]}},
        )
        workers.register(
            "package",
            lambda x: {"final_artifact": {"master": x["master_video"], "qa": x["qa_report"]}},
        )
        planner = DAGPlanner(catalog)
        plan = planner.plan(
            GoalSpec("release", ("final_artifact",)), workers.capabilities
        )
        plan["acceptance_criteria"] = {
            "qa_report": {
                "type": "object",
                "required_keys": ["status", "subject"],
                "field_equals": {"status": "PASS"},
            }
        }
        engine = ExecutionEngine(catalog, workers)
        run = engine.execute(plan, max_retries=0)
        self.assertEqual(run["tasks"]["render"]["status"], "ACCEPTED")
        self.assertEqual(run["tasks"]["independent-qa"]["status"], "FAILED")
        self.assertEqual(run["tasks"]["package"]["status"], "BLOCKED")
        self.assertEqual(run["status"], "FAILED")
        self.assertIsNone(engine.artifacts.get("final_artifact"))
        self.assertIsNone(engine.artifacts.get("qa_report"))

    def test_unknown_independent_qa_verdict_blocks_final_artifact(self):
        catalog = ProcessCatalog()
        catalog.upsert(
            ProcessSpec("render", (), ("master_video",), "render"),
            "render master",
        )
        catalog.upsert(
            ProcessSpec("independent-qa", ("master_video",), ("qa_report",), "qa"),
            "independent QA",
        )
        workers = WorkerRegistry()
        workers.register("render", lambda _: {"master_video": {"sha256": "abc"}})
        workers.register("qa", lambda _: {"qa_report": {"status": "UNKNOWN"}})
        planner = DAGPlanner(catalog)
        plan = planner.plan(
            GoalSpec("qa-only", ("qa_report",)), workers.capabilities
        )
        plan["acceptance_criteria"] = {
            "qa_report": {"type": "object", "field_equals": {"status": "PASS"}}
        }
        engine = ExecutionEngine(catalog, workers)
        run = engine.execute(plan, max_retries=0)
        self.assertEqual(run["tasks"]["independent-qa"]["status"], "FAILED")
        self.assertIsNone(engine.artifacts.get("qa_report"))

    def test_independent_qa_pass_allows_final_artifact(self):
        catalog = ProcessCatalog()
        catalog.upsert(
            ProcessSpec("render", (), ("master_video",), "render"),
            "render master",
        )
        catalog.upsert(
            ProcessSpec("independent-qa", ("master_video",), ("qa_report",), "qa"),
            "independent QA",
        )
        catalog.upsert(
            ProcessSpec("package", ("master_video", "qa_report"), ("final_artifact",), "package"),
            "release after QA",
        )
        workers = WorkerRegistry()
        workers.register("render", lambda _: {"master_video": {"sha256": "abc"}})
        workers.register(
            "qa", lambda x: {"qa_report": {"status": "PASS", "subject": x["master_video"]["sha256"]}}
        )
        workers.register(
            "package", lambda x: {"final_artifact": {"master": x["master_video"], "qa": x["qa_report"]}}
        )
        planner = DAGPlanner(catalog)
        plan = planner.plan(
            GoalSpec("release", ("final_artifact",)), workers.capabilities
        )
        plan["acceptance_criteria"] = {
            "qa_report": {
                "type": "object",
                "required_keys": ["status", "subject"],
                "field_equals": {"status": "PASS"},
            }
        }
        engine = ExecutionEngine(catalog, workers)
        run = engine.execute(plan, max_retries=0)
        self.assertEqual(run["status"], "ACCEPTED")
        self.assertEqual(run["tasks"]["independent-qa"]["status"], "ACCEPTED")
        self.assertIsNotNone(engine.artifacts.get("final_artifact"))

    def test_intent_acceptance_criteria_allow_valid_artifact(self):
        plan = dict(self.plan)
        plan["acceptance_criteria"] = {
            "master_video": {"type": "object", "required_keys": ["codec"], "non_empty": True}
        }
        workers = WorkerRegistry()
        for capability in self.workers.capabilities:
            workers.register(capability, self.workers.get(capability), self.workers.version(capability))
        workers.register(
            "render",
            lambda x: {"master_video": {"codec": "h264", "animatic": x["animatic"]}},
            version="render-acceptance-1",
        )
        run = ExecutionEngine(self.catalog, workers).execute(plan)
        self.assertEqual(run["status"], "ACCEPTED")
        self.assertEqual(run["artifacts"]["latest"]["master_video"],
                         run["tasks"]["render"]["outputs"]["master_video"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
