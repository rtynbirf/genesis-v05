import unittest
from GENESIS.runtime.emergence_engine import EmergenceEngine, ProcessEvent

def event(event_id, verb="emerge", parents=(), process="p1"):
    return ProcessEvent(event_id, process, verb, "2026-12-19T00:00:00Z", tuple(parents))

class EmergenceEngineTests(unittest.TestCase):
    def setUp(self):
        self.engine = EmergenceEngine()

    def test_append_and_repeat_are_allowed(self):
        self.engine.append(event("e1", "emerge"))
        self.engine.append(event("e2", "repeat", ["e1"]))
        self.assertEqual([e.event_id for e in self.engine.events("p1")], ["e1", "e2"])

    def test_parallel_branches_are_preserved(self):
        self.engine.append(event("root"))
        self.engine.append(event("left", "differentiate", ["root"]))
        self.engine.append(event("right", "interact", ["root"]))
        self.assertEqual({e.event_id for e in self.engine.frontier("p1")}, {"left", "right"})

    def test_merge_accepts_multiple_causal_parents(self):
        self.engine.append(event("root"))
        self.engine.append(event("left", "differentiate", ["root"]))
        self.engine.append(event("right", "interact", ["root"]))
        self.engine.append(event("join", "restructure", ["left", "right"]))
        self.assertEqual([e.event_id for e in self.engine.frontier("p1")], ["join"])

    def test_unknown_parent_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "must already exist"):
            self.engine.append(event("orphan", parents=["missing"]))

    def test_duplicate_event_is_rejected(self):
        self.engine.append(event("e1"))
        with self.assertRaisesRegex(ValueError, "duplicate event_id"):
            self.engine.append(event("e1", "repeat"))

    def test_unknown_verb_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "unknown verb"):
            self.engine.append(event("e1", "catalogue"))

    def test_cross_process_parent_requires_transmit(self):
        self.engine.append(event("e1", process="p1"))
        with self.assertRaisesRegex(ValueError, "cross-process parent"):
            self.engine.append(event("e2", "interact", ["e1"], process="p2"))

    def test_explicit_transmit_can_cross_process_boundary(self):
        self.engine.append(event("source", process="p1"))
        transmitted = event("transfer", "transmit", ["source"], process="p2")
        self.engine.append(transmitted)
        self.assertEqual(self.engine.get("transfer").verb, "transmit")

    def test_jsonl_keeps_event_provenance(self):
        self.engine.append(event("e1", "verify"))
        self.assertIn('"verb": "verify"', self.engine.to_jsonl("p1"))

if __name__ == "__main__":
    unittest.main()
