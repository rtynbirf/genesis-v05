"""QA Verdict Gate: FAIL/UNKNOWN QA must not become ACCEPTED task or run."""
from __future__ import annotations

import unittest

from planner_v06 import ProcessCatalog, ProcessSpec
from runtime_v06 import ArtifactRegistry, ExecutionEngine, WorkerRegistry


def _qa_report(status: str, failures=None) -> dict:
    return {
        "schema": "GENESIS-MEDIA-QA-1",
        "status": status,
        "path": "/tmp/fake.mp4",
        "size_bytes": 1,
        "duration_seconds": 1.0,
        "video_streams": 1,
        "audio_streams": 0,
        "failures": list(failures or []),
        "evidence": "ffprobe",
    }


def _qa_plan() -> dict:
    return {
        "status": "READY",
        "goal_id": "need-qa",
        "nodes": [{
            "process_id": "qa",
            "depends_on": [],
            "requires": ("seed",),
            "produces": ("media_qa",),
            "resources": (),
            "capability": "media.qa.structural",
        }],
        "batches": [["qa"]],
        "required_approvals": (),
        "acceptance_criteria": {},
    }


class QAVerdictGateTests(unittest.TestCase):
    def _engine(self, worker):
        catalog = ProcessCatalog()
        catalog.upsert(
            ProcessSpec("qa", ("seed",), ("media_qa",), "media.qa.structural"),
            "test",
        )
        workers = WorkerRegistry()
        workers.register("media.qa.structural", worker, version="test-1")
        return ExecutionEngine(catalog, workers, ArtifactRegistry())

    def test_qa_fail_task_is_not_accepted(self):
        def fail_worker(inputs: dict) -> dict:
            return {"media_qa": _qa_report("FAIL", ["missing video stream"])}

        engine = self._engine(fail_worker)
        result = engine.execute(_qa_plan(), initial_artifacts={"seed": {"ok": True}})
        self.assertEqual(result["tasks"]["qa"]["status"], "FAILED")
        self.assertNotEqual(result["status"], "ACCEPTED")
        errors = " ".join(result["tasks"]["qa"].get("errors") or [])
        self.assertIn("QA verdict gate", errors)
        self.assertIn("FAIL", errors)

    def test_qa_unknown_task_is_not_accepted(self):
        def unknown_worker(inputs: dict) -> dict:
            return {"media_qa": _qa_report("UNKNOWN")}

        engine = self._engine(unknown_worker)
        result = engine.execute(_qa_plan(), initial_artifacts={"seed": {"ok": True}})
        self.assertEqual(result["tasks"]["qa"]["status"], "FAILED")
        self.assertNotEqual(result["status"], "ACCEPTED")

    def test_qa_pass_task_is_accepted(self):
        def pass_worker(inputs: dict) -> dict:
            return {"media_qa": _qa_report("PASS")}

        engine = self._engine(pass_worker)
        result = engine.execute(_qa_plan(), initial_artifacts={"seed": {"ok": True}})
        self.assertEqual(result["tasks"]["qa"]["status"], "ACCEPTED")
        self.assertEqual(result["status"], "ACCEPTED")

    def test_qa_fail_blocks_downstream_final(self):
        """FAIL QA blocks finalize; final_artifact must not be published."""

        def fail_qa(inputs: dict) -> dict:
            return {"media_qa": _qa_report("FAIL", ["empty file"])}

        def final_worker(inputs: dict) -> dict:
            return {"final_artifact": {"name": "master", "ref": "should-not-publish"}}

        catalog = ProcessCatalog()
        catalog.upsert(
            ProcessSpec("qa", ("seed",), ("media_qa",), "media.qa.structural"),
            "test",
        )
        catalog.upsert(
            ProcessSpec(
                "finalize", ("media_qa",), ("final_artifact",), "media.finalize",
            ),
            "test",
        )
        workers = WorkerRegistry()
        workers.register("media.qa.structural", fail_qa, version="t1")
        workers.register("media.finalize", final_worker, version="t1")
        engine = ExecutionEngine(catalog, workers, ArtifactRegistry())
        plan = {
            "status": "READY",
            "goal_id": "release",
            "nodes": [
                {
                    "process_id": "qa",
                    "depends_on": [],
                    "requires": ("seed",),
                    "produces": ("media_qa",),
                    "resources": (),
                    "capability": "media.qa.structural",
                },
                {
                    "process_id": "finalize",
                    "depends_on": ["qa"],
                    "requires": ("media_qa",),
                    "produces": ("final_artifact",),
                    "resources": (),
                    "capability": "media.finalize",
                },
            ],
            "batches": [["qa"], ["finalize"]],
            "required_approvals": (),
            "acceptance_criteria": {},
        }
        result = engine.execute(plan, initial_artifacts={"seed": {"ok": True}})
        self.assertEqual(result["tasks"]["qa"]["status"], "FAILED")
        self.assertEqual(result["tasks"]["finalize"]["status"], "BLOCKED")
        self.assertNotEqual(result["status"], "ACCEPTED")
        latest = (result["artifacts"] or {}).get("latest") or {}
        self.assertNotIn("final_artifact", latest)


if __name__ == "__main__":
    unittest.main()
