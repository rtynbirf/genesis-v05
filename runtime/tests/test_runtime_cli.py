import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class RuntimeCliTests(unittest.TestCase):
    def setUp(self):
        self.cli = Path(__file__).resolve().parents[1] / "genesis_runtime_cli.py"
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.common = [
            sys.executable, str(self.cli),
            "--ledger", str(self.root / "events.jsonl"),
            "--artifact-ledger", str(self.root / "artifacts.jsonl"),
            "--state-ledger", str(self.root / "states.jsonl"),
        ]

    def tearDown(self):
        self.temp.cleanup()

    def run_cli(self, *args, input_text=None):
        return subprocess.run(self.common + list(args), input=input_text,
                              capture_output=True, text=True)

    def test_plan_command_returns_deterministic_parallel_waves_without_execution_claim(self):
        spec = {
            "operations": [
                {"id": "brief", "depends_on": []},
                {"id": "design", "depends_on": ["brief"]},
                {"id": "story", "depends_on": ["brief"]},
                {"id": "render", "depends_on": ["design", "story"]}
            ],
            "targets": ["render"]
        }
        result = self.run_cli("plan", input_text=json.dumps(spec))
        self.assertEqual(result.returncode, 0, result.stderr)
        plan = json.loads(result.stdout)
        self.assertEqual(plan["parallel_waves"],
                         [["brief"], ["design", "story"], ["render"]])
        self.assertEqual(plan["execution_claim"], "NONE")
        self.assertEqual(plan["plan_state"], "READY_FOR_ORCHESTRATION")

    def test_transition_and_process_state_commands_share_durable_ledger(self):
        ready = self.run_cli(
            "transition", "--process-id", "scene-1", "--to-state", "READY",
            "--expected-version", "0", "--reason", "inputs checked",
            "--idempotency-key", "scene-1-ready")
        self.assertEqual(ready.returncode, 0, ready.stderr)
        state = self.run_cli("process-state", "--process-id", "scene-1")
        self.assertEqual(state.returncode, 0, state.stderr)
        self.assertEqual(json.loads(state.stdout)["state"], "READY")
        self.assertEqual(json.loads(state.stdout)["version"], 1)

    def test_invalid_cli_plan_fails_closed(self):
        result = self.run_cli("plan", input_text=json.dumps({
            "operations": [{"id": "a", "depends_on": ["missing"]}],
            "targets": ["a"]
        }))
        self.assertEqual(result.returncode, 2)
        self.assertIn("unknown dependencies", result.stderr)


if __name__ == "__main__":
    unittest.main()
