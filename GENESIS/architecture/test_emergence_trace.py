import unittest
from validate_emergence_trace import EXPECTED, validate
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

if __name__ == "__main__":
    unittest.main()
