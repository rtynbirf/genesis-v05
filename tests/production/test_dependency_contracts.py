import json
import unittest

from GENESIS.production.engine.dependency_contracts import (
    apply_dependency_contracts, load_dependency_contracts,
)
from GENESIS.production.engine.production_queue import ProductionQueue, Status, WorkItem


def queue_fixture():
    return ProductionQueue([
        WorkItem("A", 1, "Composition", "WP01", schedule_enabled=False),
        WorkItem("B", 2, "Storyboard", "WP02", schedule_enabled=False),
        WorkItem("C", 3, "Animation", "WP05", schedule_enabled=False),
    ])


def contract(rows):
    return json.dumps({"schema_version": "1.0", "contracts": rows})


def row(item, dependencies):
    return {
        "item_id": item, "depends_on": dependencies,
        "rationale": "The downstream artifact consumes the approved upstream output.",
        "evidence_refs": [{"source": "GENESIS/production/contracts.md", "locator": "C12 -> C14"}],
    }


class DependencyContractTests(unittest.TestCase):
    def test_explicit_contracts_enable_only_dependency_roots(self):
        queue = queue_fixture()
        applied = apply_dependency_contracts(queue, contract([
            row("B", ["A"]), row("C", ["B"]),
        ]))
        self.assertEqual(applied, ["B", "C"])
        self.assertEqual(queue.items["A"].status, Status.READY)
        self.assertEqual(queue.items["B"].status, Status.NOT_STARTED)
        self.assertEqual(queue.items["C"].status, Status.NOT_STARTED)
        accepted = [e for e in queue.events.events if e["type"] == "DEPENDENCY_CONTRACT_ACCEPTED"]
        self.assertEqual(len(accepted), 2)
        self.assertTrue(queue.events.verify())

    def test_missing_rationale_or_evidence_is_rejected(self):
        bad = row("B", ["A"])
        bad["evidence_refs"] = []
        with self.assertRaisesRegex(ValueError, "evidence_ref"):
            load_dependency_contracts(contract([bad]))

    def test_unknown_dependency_is_rejected_without_mutation(self):
        queue = queue_fixture()
        before = len(queue.events.events)
        with self.assertRaisesRegex(ValueError, "unknown dependencies"):
            apply_dependency_contracts(queue, contract([row("B", ["MISSING"])]))
        self.assertEqual(queue.items["B"].dependencies, ())
        self.assertEqual(len(queue.events.events), before)

    def test_cycle_is_rejected_without_partial_mutation(self):
        queue = queue_fixture()
        before = len(queue.events.events)
        with self.assertRaisesRegex(ValueError, "dependency cycle"):
            apply_dependency_contracts(queue, contract([
                row("A", ["B"]), row("B", ["A"]),
            ]))
        self.assertEqual(queue.items["A"].dependencies, ())
        self.assertEqual(queue.items["B"].dependencies, ())
        self.assertEqual(len(queue.events.events), before)

    def test_duplicate_contract_item_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate dependency contract"):
            load_dependency_contracts(contract([row("A", []), row("A", [])]))


if __name__ == "__main__":
    unittest.main()
