#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from run_manifest_v1 import write_run_manifest


class RunManifestTests(unittest.TestCase):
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
