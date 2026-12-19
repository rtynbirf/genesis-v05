import tempfile
import unittest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from process_state_machine import ProcessStateMachine


class ProcessStateMachineTests(unittest.TestCase):
    def test_acceptance_requires_verification_evidence_and_pass(self):
        with tempfile.TemporaryDirectory() as directory:
            machine = ProcessStateMachine(Path(directory) / "states.jsonl")
            machine.transition("P1", "READY", expected_version=0, reason="inputs complete",
                               idempotency_key="k1")
            machine.transition("P1", "RUNNING", expected_version=1, reason="start work",
                               idempotency_key="k2")
            machine.transition("P1", "VERIFYING", expected_version=2, reason="work complete",
                               idempotency_key="k3")
            with self.assertRaises(ValueError):
                machine.transition("P1", "ACCEPTED", expected_version=3,
                                   reason="no evidence", idempotency_key="k4")
            accepted = machine.transition(
                "P1", "ACCEPTED", expected_version=3, reason="checks passed",
                evidence=("sha256:abc", "test-run:42"), verification_state="PASS",
                idempotency_key="k5")
            self.assertEqual(accepted["to_state"], "ACCEPTED")
            self.assertEqual(machine.current("P1"), "ACCEPTED")

    def test_stale_writer_and_duplicate_request_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            machine = ProcessStateMachine(Path(directory) / "states.jsonl")
            machine.transition("P1", "READY", expected_version=0, reason="ready",
                               idempotency_key="same")
            with self.assertRaises(ValueError):
                machine.transition("P1", "RUNNING", expected_version=0, reason="stale",
                                   idempotency_key="other")
            with self.assertRaises(ValueError):
                machine.transition("P1", "RUNNING", expected_version=1, reason="duplicate",
                                   idempotency_key="same")

    def test_illegal_transition_is_rejected_without_mutating_history(self):
        with tempfile.TemporaryDirectory() as directory:
            machine = ProcessStateMachine(Path(directory) / "states.jsonl")
            with self.assertRaises(ValueError):
                machine.transition("P1", "ACCEPTED", expected_version=0, reason="skip",
                                   evidence=("proof",), verification_state="PASS",
                                   idempotency_key="k1")
            self.assertEqual(machine.version("P1"), 0)
            self.assertEqual(machine.current("P1"), "DRAFT")

    def test_recovery_is_explicit_and_history_is_retained(self):
        with tempfile.TemporaryDirectory() as directory:
            machine = ProcessStateMachine(Path(directory) / "states.jsonl")
            machine.transition("P1", "READY", expected_version=0, reason="ready",
                               idempotency_key="k1")
            machine.transition("P1", "RUNNING", expected_version=1, reason="run",
                               idempotency_key="k2")
            machine.transition("P1", "RECOVERY_REQUIRED", expected_version=2,
                               reason="worker crashed", idempotency_key="k3")
            machine.transition("P1", "READY", expected_version=3, reason="recovered",
                               evidence=("recovery-log:1",), idempotency_key="k4")
            self.assertEqual(machine.version("P1"), 4)
            self.assertEqual(machine.current("P1"), "READY")
            self.assertEqual([row["to_state"] for row in machine.history("P1")],
                             ["READY", "RUNNING", "RECOVERY_REQUIRED", "READY"])


if __name__ == "__main__":
    unittest.main()
