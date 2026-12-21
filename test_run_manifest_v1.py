#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from run_manifest_v1 import write_run_manifest
from runtime_v06 import ExecutionEngine, WorkerRegistry
from planner_v06 import DAGPlanner, ProcessCatalog, ProcessSpec
from operator_space_v06 import GoalSpec


class RunManifestTests(unittest.TestCase):
    def test_runtime_execution_writes_manifest_automatically_when_configured(self):
        catalog = ProcessCatalog()
        catalog.upsert(
            ProcessSpec(
                process_id="make_final", requires=(), produces=("final_artifact",),
                capability="artifact.make",
            ),
            reason="test process",
        )
        workers = WorkerRegistry()
        workers.register("artifact.make", lambda inputs: {"final_artifact": {"sha256": "abc"}}, version="test-1")
        planner = DAGPlanner(catalog)
        plan = planner.plan(GoalSpec("manifest-run", ("final_artifact",)), {"artifact.make"})
        with tempfile.TemporaryDirectory() as tmp:
            engine = ExecutionEngine(catalog, workers, manifest_dir=Path(tmp) / "runs")
            result = engine.execute(
                plan,
                manifest_context={
                    "intent": "one intent to one cartoon",
                    "ontology_snapshot": catalog.snapshot(),
                    "source_revision": "test-head",
                },
            )
            manifest_ref = result["run_manifest"]
            self.assertTrue(Path(manifest_ref["path"]).is_file())
            data = json.loads(Path(manifest_ref["path"]).read_text(encoding="utf-8"))
            self.assertEqual(data["run_id"], result["run_id"])
            self.assertEqual(data["intent"], "one intent to one cartoon")
            self.assertEqual(data["source_revision"], "test-head")
            self.assertEqual(data["verdict"], "ACCEPTED")

    def test_manifest_binds_intent_ontology_dag_workers_and_qa(self):
        plan = {
            "goal_id": "cartoon-001",
            "nodes": [{"process_id": "render", "capability": "media.video.real_engine"}],
            "batches": [["render"]],
            "ontology_snapshot": {"version": "ontology-1"},
        }
        run = {
            "run_id": "run-123",
            "status": "ACCEPTED",
            "tasks": {"render": {"status": "ACCEPTED", "outputs": {"master_video": "a1"}}},
            "artifacts": {"artifacts": [
                {"name": "master_video", "artifact_id": "a1", "content_sha256": "abc"},
                {"name": "media_qa", "artifact_id": "q1", "value": {"status": "PASS"}},
            ]},
        }
        with tempfile.TemporaryDirectory() as tmp:
            result = write_run_manifest(
                tmp, plan=plan, run=run,
                worker_versions={"media.video.real_engine": "1.0"},
                context={"intent": "Один мультфильм о пузыре", "source_revision": "deadbeef"},
            )
            path = Path(result["path"])
            data = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(data["intent"], "Один мультфильм о пузыре")
            self.assertEqual(data["ontology_snapshot"], {"version": "ontology-1"})
            self.assertEqual(data["source_revision"], "deadbeef")
            self.assertEqual(data["worker_versions"]["media.video.real_engine"], "1.0")
            self.assertEqual(data["qa_evidence"][0]["artifact_id"], "q1")
            self.assertEqual(data["final_artifacts"][0]["artifact_id"], "a1")
            self.assertEqual(data["verdict"], "ACCEPTED")
            self.assertEqual(result["sha256"], __import__("hashlib").sha256(path.read_bytes()).hexdigest())


if __name__ == "__main__":
    unittest.main()
