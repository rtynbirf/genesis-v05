import tempfile, unittest
from pathlib import Path
from genesis_runtime import Intent, Task, build_plan, PlanError, Executor, write_manifest

class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.intent = Intent("demo-1", "produce verified text", ["final"])
        self.tasks = [Task("draft", "literal", {"value": "hello"}),
                      Task("finalize", "append", {"suffix": " world"}, ("draft",), "final")]
    def test_plan_and_frontiers(self):
        p = build_plan(self.intent, self.tasks)
        self.assertEqual(p.frontiers, (("draft",), ("finalize",)))
    def test_cycle_rejected(self):
        with self.assertRaises(PlanError):
            build_plan(self.intent, [Task("a","literal",depends_on=("b",),output_name="final"),
                                     Task("b","literal",depends_on=("a",))])
    def test_unknown_dependency_rejected(self):
        with self.assertRaises(PlanError):
            build_plan(self.intent, [Task("a","literal",depends_on=("missing",),output_name="final")])
    def test_execution_and_manifest(self):
        handlers = {"literal": lambda i,d: i["value"],
                    "append": lambda i,d: d["draft"].content + i["suffix"]}
        with tempfile.TemporaryDirectory() as tmp:
            result = Executor(handlers, tmp).execute(self.intent, self.tasks)
            self.assertEqual(result.status, "ACCEPTED")
            self.assertEqual(result.artifacts["finalize"].content, "hello world")
            target = Path(tmp) / "manifest.json"; write_manifest(result, target)
            self.assertTrue(target.exists())
            self.assertTrue(list(Path(tmp).glob("*.jsonl")))
    def test_unknown_operation_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = Executor({}, tmp).execute(self.intent, self.tasks)
            self.assertEqual(result.status, "BLOCKED")
            self.assertEqual(result.task_states["draft"], "BLOCKED")
    def test_empty_output_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            tasks = [Task("only","literal",{"value":""},output_name="final",acceptance={"non_empty":True})]
            result = Executor({"literal":lambda i,d:i["value"]},tmp).execute(self.intent,tasks)
            self.assertEqual(result.status, "FAILED")
if __name__ == "__main__": unittest.main()
