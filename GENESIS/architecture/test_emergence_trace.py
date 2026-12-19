import unittest
import tempfile
from pathlib import Path
from validate_emergence_trace import EXPECTED, FOUNDATIONAL, SECONDARY, validate
from emergence_event_graph import EmergenceEventGraph, GenesisEvent

def make_event(event_id, operator="EMERGE", parents=(), process="p1"):
    return GenesisEvent(
        event_id=event_id, process_id=process, operator=operator,
        occurred_at="2026-12-19T00:00:00Z", subject="test subject",
        cause_or_trigger="test trigger", context="test context",
        causal_parents=tuple(parents),
    )

class EmergenceTraceTests(unittest.TestCase):
    def test_complete_bounded_scenario_trace(self):
        self.assertEqual(validate(), [])

    def test_operator_set_is_exact(self):
        self.assertEqual(len(EXPECTED), 12)
        self.assertIn("GENERATE", EXPECTED)
        self.assertIn("RECONFIGURE", EXPECTED)

    def test_five_foundational_dynamics_and_seven_secondary_operations(self):
        self.assertEqual(FOUNDATIONAL, {"EMERGE", "DIFFERENTIATE", "INTERACT", "CHANGE", "RECUR"})
        self.assertEqual(SECONDARY, {"DISCOVER_PATTERN", "ORGANIZE", "VERIFY", "GENERALIZE", "TRANSMIT", "RECONFIGURE", "GENERATE"})
        self.assertEqual(len(FOUNDATIONAL), 5)
        self.assertEqual(len(SECONDARY), 7)
        self.assertFalse(FOUNDATIONAL & SECONDARY)
        self.assertEqual(FOUNDATIONAL | SECONDARY, EXPECTED)

    def test_event_ledger_has_exactly_36_scenario_events(self):
        root = Path(__file__).resolve().parents[2]
        ledger = root / "GENESIS/production/apo-chemu/GENESIS_EVENT_LEDGER.v1.1.jsonl"
        rows = [line for line in ledger.read_text(encoding="utf-8").splitlines() if line.strip()]
        self.assertEqual(len(rows), 36)

    def test_event_graph_preserves_parallel_branches(self):
        graph = EmergenceEventGraph()
        graph.append(make_event("root"))
        graph.append(make_event("left", "DIFFERENTIATE", ["root"]))
        graph.append(make_event("right", "INTERACT", ["root"]))
        self.assertEqual({e.event_id for e in graph.frontier("p1")}, {"left", "right"})

    def test_event_graph_allows_multi_parent_merge(self):
        graph = EmergenceEventGraph()
        graph.append(make_event("root"))
        graph.append(make_event("left", "DIFFERENTIATE", ["root"]))
        graph.append(make_event("right", "INTERACT", ["root"]))
        graph.append(make_event("join", "RECONFIGURE", ["left", "right"]))
        self.assertEqual([e.event_id for e in graph.frontier("p1")], ["join"])

    def test_event_graph_rejects_missing_parent(self):
        graph = EmergenceEventGraph()
        with self.assertRaisesRegex(ValueError, "must already exist"):
            graph.append(make_event("orphan", parents=["missing"]))

    def test_event_graph_rejects_duplicate_event(self):
        graph = EmergenceEventGraph()
        graph.append(make_event("e1"))
        with self.assertRaisesRegex(ValueError, "duplicate event_id"):
            graph.append(make_event("e1", "RECUR"))

    def test_event_graph_rejects_duplicate_causal_parent(self):
        graph = EmergenceEventGraph()
        graph.append(make_event("root"))
        with self.assertRaisesRegex(ValueError, "duplicate causal parent"):
            graph.append(make_event("child", "RECONFIGURE", ["root", "root"]))

    def test_event_graph_rejects_unknown_operator(self):
        graph = EmergenceEventGraph()
        with self.assertRaisesRegex(ValueError, "unknown operator"):
            graph.append(make_event("bad", "CATALOGUE"))

    def test_cross_process_transfer_requires_transmit(self):
        graph = EmergenceEventGraph()
        graph.append(make_event("source", process="p1"))
        with self.assertRaisesRegex(ValueError, "requires TRANSMIT"):
            graph.append(make_event("receiver", "INTERACT", ["source"], process="p2"))
        graph.append(make_event("transfer", "TRANSMIT", ["source"], process="p2"))
        self.assertEqual(graph.get("transfer").operator, "TRANSMIT")


    def test_event_graph_persists_and_recovers_jsonl(self):
        with tempfile.TemporaryDirectory() as directory:
            ledger = Path(directory) / "events.jsonl"
            graph = EmergenceEventGraph()
            graph.append_to_ledger(make_event("root"), ledger)
            graph.append_to_ledger(make_event("branch", "DIFFERENTIATE", ["root"]), ledger)
            recovered = EmergenceEventGraph.from_jsonl(ledger)
            self.assertEqual([e.event_id for e in recovered.events("p1")], ["root", "branch"])
            self.assertEqual(recovered.get("branch").causal_parents, ("root",))


    def test_event_graph_snapshot_has_deterministic_sha256(self):
        graph = EmergenceEventGraph()
        graph.append(make_event("root"))
        first = graph.snapshot_manifest()
        second = graph.snapshot_manifest()
        self.assertEqual(first["sha256"], second["sha256"])
        self.assertEqual(first["event_count"], 1)
        self.assertEqual(first["verification_state"], "COMPUTED_NOT_EXTERNALLY_ATTESTED")

    def test_event_graph_verifies_external_history_commitment(self):
        with tempfile.TemporaryDirectory() as directory:
            ledger = Path(directory) / "events.jsonl"
            graph = EmergenceEventGraph()
            graph.append_to_ledger(make_event("root"), ledger)
            commitment = graph.digest()
            report = EmergenceEventGraph.verify_jsonl(ledger, commitment)
            self.assertTrue(report["valid"])
            self.assertEqual(report["event_count"], 1)
            with ledger.open("a", encoding="utf-8") as stream:
                stream.write("{}\\n")
            with self.assertRaises(ValueError):
                EmergenceEventGraph.verify_jsonl(ledger, commitment)

    def test_event_history_is_jsonl_and_append_only(self):
        graph = EmergenceEventGraph()
        graph.append(make_event("e1", "VERIFY"))
        self.assertIn('"operator": "VERIFY"', graph.to_jsonl("p1"))

    def test_event_graph_rejects_stale_single_writer_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            ledger = Path(directory) / "events.jsonl"
            writer_a = EmergenceEventGraph()
            writer_b = EmergenceEventGraph()
            writer_a.append_to_ledger(make_event("root"), ledger)
            writer_b.append_to_ledger(make_event("other"), ledger)
            with self.assertRaisesRegex(ValueError, "differs from ledger"):
                writer_a.append_to_ledger(make_event("child", "CHANGE", ["root"]), ledger)

if __name__ == "__main__":
    unittest.main()
