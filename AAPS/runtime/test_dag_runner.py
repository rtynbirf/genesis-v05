import tempfile
import unittest
from pathlib import Path

from AAPS.runtime.dag_runner import DurableDagRunner, RuntimeErrorContract


def write_text(inputs, root):
    return {"result.txt": inputs["text"].encode()}


def upper(inputs, root):
    return {"upper.txt": inputs["text"].upper().encode()}


def fail(inputs, root):
    raise RuntimeError("simulated failure")


class DurableDagRunnerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.runner = DurableDagRunner(self.root, {"write": write_text, "upper": upper, "fail": fail}, 2)

    def tearDown(self):
        self.tmp.cleanup()

    def spec(self):
        return {"schema_version": "aaps.run.v1", "tasks": [
            {"id": "source", "handler": "write", "inputs": {"text": "hello"}},
            {"id": "transform", "handler": "upper", "inputs": {"text": "world"}, "depends_on": ["source"]},
        ]}

    def test_executes_dependency_order_and_persists_artifacts(self):
        result = self.runner.run(self.spec())
        self.assertEqual(result["status"], "SUCCEEDED")
        self.assertEqual(set(result["completed"]), {"source", "transform"})
        self.assertEqual((self.root / "artifacts/transform/upper.txt").read_text(), "WORLD")

    def test_resume_reuses_verified_artifacts(self):
        first = self.runner.run(self.spec())
        second = self.runner.run(self.spec())
        self.assertEqual(first["status"], "SUCCEEDED")
        self.assertEqual(second["status"], "SUCCEEDED")
        events = [line for line in (self.root / "events.jsonl").read_text().splitlines()]
        self.assertEqual(sum('"event": "task_started"' in x for x in events), 2)

    def test_tampered_artifact_is_rebuilt(self):
        self.runner.run(self.spec())
        (self.root / "artifacts/source/result.txt").write_text("tampered")
        self.runner.run(self.spec())
        self.assertEqual((self.root / "artifacts/source/result.txt").read_text(), "hello")

    def test_failure_blocks_downstream(self):
        spec = {"schema_version": "aaps.run.v1", "tasks": [
            {"id": "bad", "handler": "fail"},
            {"id": "later", "handler": "write", "inputs": {"text": "x"}, "depends_on": ["bad"]},
        ]}
        result = self.runner.run(spec)
        self.assertEqual(result["status"], "FAILED")
        self.assertEqual(result["failed"], ["bad"])
        self.assertEqual(result["blocked"], ["later"])

    def test_rejects_cycles(self):
        spec = {"schema_version": "aaps.run.v1", "tasks": [
            {"id": "a", "handler": "write", "depends_on": ["b"]},
            {"id": "b", "handler": "write", "depends_on": ["a"]},
        ]}
        with self.assertRaises(RuntimeErrorContract):
            self.runner.run(spec)

    def test_rejects_unregistered_handler(self):
        spec = {"schema_version": "aaps.run.v1", "tasks": [
            {"id": "x", "handler": "shell", "inputs": {}},
        ]}
        with self.assertRaises(RuntimeErrorContract):
            self.runner.run(spec)

    def test_rejects_path_traversal(self):
        def unsafe(inputs, root):
            return {"../../escape": b"no"}
        runner = DurableDagRunner(self.root / "unsafe", {"unsafe": unsafe})
        result = runner.run({"schema_version": "aaps.run.v1", "tasks": [
            {"id": "x", "handler": "unsafe"}]})
        self.assertEqual(result["status"], "FAILED")
        self.assertFalse((self.root / "escape").exists())

    def test_rejects_unknown_dependency(self):
        with self.assertRaises(RuntimeErrorContract):
            self.runner.run({"schema_version": "aaps.run.v1", "tasks": [
                {"id": "x", "handler": "write", "depends_on": ["missing"]}]})

if __name__ == "__main__":
    unittest.main()
