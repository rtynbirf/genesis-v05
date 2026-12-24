#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Offline regressions for fail-closed production dispatch and crash recovery."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from production_orchestrator import RUN_SCHEMA, Dispatcher, PlanError, pipeline_is_paused, plan_fingerprint, validate_plan


def plan(tasks, plan_id="test"):
    return {"schema": "genesis-production-plan", "plan_id": plan_id, "tasks": tasks}


def task(task_id, code="pass", **extra):
    return {"id": task_id, "command": [sys.executable, "-c", code], **extra}


class OrchestratorPlanTests(unittest.TestCase):
    def test_topological_order_is_deterministic(self):
        value = plan([task("c", depends_on=["a", "b"]), task("b"), task("a")])
        self.assertEqual(validate_plan(value), ["a", "b", "c"])

    def test_cycle_is_rejected(self):
        with self.assertRaises(PlanError):
            validate_plan(plan([task("a", depends_on=["b"]), task("b", depends_on=["a"])]))

    def test_unknown_dependency_is_rejected(self):
        with self.assertRaises(PlanError):
            validate_plan(plan([task("a", depends_on=["missing"])]))

    def test_duplicate_task_id_is_rejected(self):
        with self.assertRaises(PlanError):
            validate_plan(plan([task("a"), task("a")]))

    def test_invalid_timeout_is_rejected(self):
        with self.assertRaises(PlanError):
            validate_plan(plan([task("a", timeout_sec=0)]))
        with self.assertRaises(PlanError):
            validate_plan(plan([task("a", timeout_sec=True)]))

    def test_duplicate_dependency_is_rejected(self):
        with self.assertRaises(PlanError):
            validate_plan(plan([task("a"), task("b", depends_on=["a", "a"])]))


class OrchestratorFreezeTests(unittest.TestCase):
    def test_paused_pipeline_blocks_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "pipeline.json"
            path.write_text(json.dumps({"project_status": "PAUSED", "products": {}}), encoding="utf-8")
            self.assertTrue(pipeline_is_paused(path)[0])

    def test_suspended_product_blocks_even_if_project_says_active(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "pipeline.json"
            path.write_text(json.dumps({
                "project_status": "ACTIVE",
                "operational_freeze": {"status": "INACTIVE"},
                "products": {"ep001": {"release_authorization": "SUSPENDED"}},
            }), encoding="utf-8")
            self.assertTrue(pipeline_is_paused(path)[0])

    def test_active_project_with_active_operational_freeze_still_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "pipeline.json"
            path.write_text(json.dumps({
                "project_status": "ACTIVE",
                "operational_freeze": {"status": "ACTIVE"},
                "products": {"ep001": {"release_authorization": "AUTHORIZED"}},
            }), encoding="utf-8")
            self.assertTrue(pipeline_is_paused(path)[0])

    def test_unknown_pipeline_state_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "pipeline.json"
            path.write_text(json.dumps({"products": {"ep001": {"release_authorization": "AUTHORIZED"}}}), encoding="utf-8")
            self.assertTrue(pipeline_is_paused(path)[0])


class OrchestratorExecutionTests(unittest.TestCase):
    def test_executor_records_artifact_hash_and_size(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            value = plan([task("make", "from pathlib import Path; Path('out.txt').write_text('ok')", outputs=["out.txt"])])
            result = Dispatcher(value, root, root / "state.json").run()
            self.assertEqual(result.exit_code, 0)
            artifact = result.state["nodes"]["make"]["artifacts"][0]
            self.assertEqual(artifact["path"], "out.txt")
            self.assertEqual(artifact["bytes"], 2)
            self.assertEqual(len(artifact["sha256"]), 64)

    def test_worker_stdout_and_stderr_are_not_persisted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            value = plan([task(
                "quiet",
                "import sys; print('sensitive-out'); print('sensitive-err', file=sys.stderr)",
            )])
            state_path = root / "state.json"
            result = Dispatcher(value, root, state_path).run()
            serialized = state_path.read_text(encoding="utf-8")
            self.assertEqual(result.exit_code, 0)
            self.assertNotIn("sensitive-out", serialized)
            self.assertNotIn("sensitive-err", serialized)
            self.assertNotIn("log_tail", result.state["nodes"]["quiet"])

    def test_successful_task_is_not_reexecuted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            marker = root / "count.txt"
            code = f"from pathlib import Path; p=Path({str(marker)!r}); p.write_text(p.read_text()+'x' if p.exists() else 'x')"
            value = plan([task("once", code)])
            first = Dispatcher(value, root, root / "state.json").run()
            second = Dispatcher(value, root, root / "state.json").run()
            self.assertEqual(first.exit_code, 0)
            self.assertEqual(second.exit_code, 0)
            self.assertEqual(marker.read_text(), "x")

    def test_modified_success_artifact_becomes_unknown_and_is_not_reused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            marker = root / "calls.txt"
            output = root / "artifact.txt"
            code = (
                "from pathlib import Path; "
                f"p=Path({str(marker)!r}); p.write_text(p.read_text()+'x' if p.exists() else 'x'); "
                f"Path({str(output)!r}).write_text('original')"
            )
            value = plan([task("produce", code, outputs=["artifact.txt"])])
            state_path = root / "state.json"

            first = Dispatcher(value, root, state_path).run()
            output.write_text("tampered", encoding="utf-8")
            second = Dispatcher(value, root, state_path).run()

            self.assertEqual(first.state["nodes"]["produce"]["status"], "SUCCEEDED")
            self.assertEqual(second.state["nodes"]["produce"]["status"], "UNKNOWN")
            self.assertIn("hash changed", second.state["nodes"]["produce"]["reason"])
            self.assertEqual(marker.read_text(encoding="utf-8"), "x")
            self.assertEqual(second.state["nodes"]["produce"]["attempts"], 1)
            self.assertEqual(
                [event["event"] for event in second.state["events"]].count("UNKNOWN_ARTIFACT_RECONCILIATION"),
                1,
            )

    def test_missing_success_artifact_becomes_unknown(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            output = root / "artifact.txt"
            value = plan([task(
                "produce",
                f"from pathlib import Path; Path({str(output)!r}).write_text('present')",
                outputs=["artifact.txt"],
            )])
            state_path = root / "state.json"
            Dispatcher(value, root, state_path).run()
            output.unlink()

            result = Dispatcher(value, root, state_path).run()

            self.assertEqual(result.state["nodes"]["produce"]["status"], "UNKNOWN")
            self.assertIn("missing or size changed", result.state["nodes"]["produce"]["reason"])

    def test_tampered_upstream_invalidates_successful_dependants(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base = root / "base.txt"
            calls = root / "downstream-calls.txt"
            base_task = task(
                "base",
                f"from pathlib import Path; Path({str(base)!r}).write_text('original')",
                outputs=["base.txt"],
            )
            downstream_code = (
                "from pathlib import Path; "
                f"p=Path({str(calls)!r}); p.write_text(p.read_text()+'x' if p.exists() else 'x'); "
                "Path('derived.txt').write_text(Path('base.txt').read_text())"
            )
            downstream_task = task("derived", downstream_code, depends_on=["base"], outputs=["derived.txt"])
            value = plan([base_task, downstream_task])
            state_path = root / "state.json"

            first = Dispatcher(value, root, state_path).run()
            base.write_text("tampered", encoding="utf-8")
            second = Dispatcher(value, root, state_path).run()

            self.assertEqual(first.exit_code, 0)
            self.assertEqual(second.state["nodes"]["base"]["status"], "UNKNOWN")
            self.assertEqual(second.state["nodes"]["derived"]["status"], "UNKNOWN")
            self.assertIn("upstream task result is not verified", second.state["nodes"]["derived"]["reason"])
            self.assertEqual(calls.read_text(encoding="utf-8"), "x")

    def test_interrupted_running_task_becomes_unknown_and_is_not_retried(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            marker = root / "must-not-run.txt"
            code = f"from pathlib import Path; Path({str(marker)!r}).write_text('ran')"
            value = plan([task("interrupted", code)])
            state = {
                "schema": RUN_SCHEMA,
                "plan_id": value["plan_id"],
                "plan_sha256": plan_fingerprint(value),
                "nodes": {"interrupted": {"status": "RUNNING", "attempts": 1}},
                "events": [],
            }
            state_path = root / "state.json"
            state_path.write_text(json.dumps(state), encoding="utf-8")

            first = Dispatcher(value, root, state_path).run()
            second = Dispatcher(value, root, state_path).run()

            self.assertEqual(first.state["nodes"]["interrupted"]["status"], "UNKNOWN")
            self.assertEqual(second.state["nodes"]["interrupted"]["status"], "UNKNOWN")
            self.assertFalse(marker.exists())
            self.assertEqual(
                [event["event"] for event in second.state["events"]].count("UNKNOWN_AFTER_RESTART"),
                1,
            )

    def test_timed_out_task_is_unknown_not_retryable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            value = plan([task("slow", "import time; time.sleep(5)", timeout_sec=1)])
            state_path = root / "state.json"
            first = Dispatcher(value, root, state_path).run()
            second = Dispatcher(value, root, state_path).run()
            self.assertEqual(first.state["nodes"]["slow"]["status"], "UNKNOWN")
            self.assertEqual(second.state["nodes"]["slow"]["status"], "UNKNOWN")
            self.assertEqual(second.state["nodes"]["slow"]["attempts"], 1)

    def test_nonzero_exit_is_terminal_and_not_retried(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            marker = root / "count.txt"
            code = f"from pathlib import Path; p=Path({str(marker)!r}); p.write_text(p.read_text()+'x' if p.exists() else 'x'); raise SystemExit(7)"
            value = plan([task("fails", code)])
            first = Dispatcher(value, root, root / "state.json").run()
            second = Dispatcher(value, root, root / "state.json").run()
            self.assertEqual(first.state["nodes"]["fails"]["status"], "FAILED")
            self.assertEqual(second.state["nodes"]["fails"]["attempts"], 1)
            self.assertEqual(marker.read_text(), "x")

    def test_changed_plan_cannot_reuse_old_run_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            state_path = root / "state.json"
            original = plan([task("one")])
            Dispatcher(original, root, state_path).run()
            changed = plan([task("one", "print('changed')")])
            with self.assertRaisesRegex(PlanError, "fingerprint mismatch"):
                Dispatcher(changed, root, state_path)

    def test_concurrent_controllers_execute_task_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            marker = root / "exclusive.txt"
            code = (
                "import time; from pathlib import Path; "
                f"Path({str(marker)!r}).open('x').write('once'); time.sleep(0.3)"
            )
            value = plan([task("once", code)])
            plan_path = root / "plan.json"
            plan_path.write_text(json.dumps(value), encoding="utf-8")
            pipeline_path = root / "pipeline.json"
            pipeline_path.write_text(json.dumps({
                "project_status": "ACTIVE",
                "operational_freeze": {"status": "INACTIVE"},
                "products": {"fixture": {"release_authorization": "AUTHORIZED"}},
            }), encoding="utf-8")
            command = [
                sys.executable,
                str(Path(__file__).resolve().parents[1] / "production_orchestrator.py"),
                str(plan_path),
                "--workspace", str(root),
                "--pipeline", str(pipeline_path),
                "--state", "state.json",
            ]
            first = subprocess.Popen(command, cwd=root, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            second = subprocess.Popen(command, cwd=root, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            first_out, first_err = first.communicate(timeout=10)
            second_out, second_err = second.communicate(timeout=10)
            self.assertEqual(first.returncode, 0, first_out + first_err)
            self.assertEqual(second.returncode, 0, second_out + second_err)
            self.assertEqual(marker.read_text(encoding="utf-8"), "once")
            state = json.loads((root / "state.json").read_text(encoding="utf-8"))
            self.assertEqual(state["nodes"]["once"]["attempts"], 1)

    def test_workspace_escape_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "workspace"
            root.mkdir()
            outside = Path(tmp) / "outside.txt"
            outside.write_text("outside", encoding="utf-8")
            value = plan([task("read", "pass", outputs=["../outside.txt"])])
            dispatcher = Dispatcher(value, root, root / "state.json")
            with self.assertRaises(PlanError):
                dispatcher._outputs(dispatcher.tasks["read"])


if __name__ == "__main__":
    unittest.main()
