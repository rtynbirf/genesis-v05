import unittest
from concurrent.futures import ThreadPoolExecutor

from GENESIS.production.engine.production_queue import (
    Evidence, ProductionQueue, Status, WorkItem,
)


def proof(name="artifact.json", result="passed"):
    return Evidence(name, "a" * 64, result, "deadbeef")


class ProductionQueueTests(unittest.TestCase):
    def test_worker_claims_only_its_assigned_ready_work_in_source_order(self):
        queue = ProductionQueue([
            WorkItem("B", 2, "Second task", "WP01"),
            WorkItem("C", 3, "Other team task", "WP02"),
            WorkItem("A", 1, "First task", "WP01"),
        ])
        claimed = queue.claim_next("WP01")
        self.assertEqual(claimed.id, "A")
        self.assertEqual(claimed.status, Status.IN_PROGRESS)
        self.assertEqual(queue.items["B"].status, Status.READY)
        self.assertEqual(queue.items["C"].status, Status.READY)
        self.assertEqual(queue.claim_next("WP02").id, "C")
        self.assertEqual(queue.claim_next("WP01").id, "B")

    def test_concurrent_workers_cannot_claim_the_same_item(self):
        queue = ProductionQueue([WorkItem("A", 1, "Single task", "WP01")])
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(queue.claim_next, ["WP01", "WP01"]))
        self.assertEqual(sum(result is not None for result in results), 1)
        self.assertEqual(queue.items["A"].attempts, 1)
        self.assertEqual(queue.items["A"].status, Status.IN_PROGRESS)
        self.assertTrue(queue.events.verify())

    def test_concurrent_evidence_submissions_are_serialized(self):
        from threading import Barrier
        queue = ProductionQueue([WorkItem("A", 1, "Task", "WP01")])
        queue.start("A")
        barrier = Barrier(2)
        def submit(name):
            barrier.wait()
            try:
                queue.submit("A", [proof(name)])
                return "accepted_for_review"
            except ValueError:
                return "rejected"
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(submit, ["first.json", "second.json"]))
        self.assertEqual(results.count("accepted_for_review"), 1)
        self.assertEqual(results.count("rejected"), 1)
        self.assertEqual(queue.items["A"].status, Status.REVIEW)
        self.assertTrue(queue.events.verify())
    def test_expired_worker_attempt_is_fenced_after_reclaim(self):
        queue = ProductionQueue([WorkItem("A", 1, "Task", "WP01")])
        first = queue.claim_next("WP01", lease_seconds=10, now=100)
        self.assertEqual(first.attempts, 1)
        self.assertEqual(queue.recover_expired_leases(now=111), ["A"])
        second = queue.claim_next("WP01", lease_seconds=10, now=112)
        self.assertEqual(second.attempts, 2)
        with self.assertRaisesRegex(ValueError, "generation changed"):
            queue.submit("A", [proof()], worker_id="WP01", expected_attempt=1)
        self.assertEqual(queue.items["A"].status, Status.IN_PROGRESS)
        queue.submit("A", [proof()], worker_id="WP01", expected_attempt=2)
        self.assertEqual(queue.items["A"].status, Status.REVIEW)
        self.assertTrue(queue.events.verify())
    def test_worker_heartbeat_extends_lease_and_rejects_wrong_worker(self):
        queue = ProductionQueue([WorkItem("A", 1, "Task", "WP01")])
        queue.claim_next("WP01", lease_seconds=10, now=100)
        self.assertEqual(queue.items["A"].lease_expires_at, 110)
        self.assertEqual(queue.heartbeat("A", "WP01", lease_seconds=20, now=105), 125)
        with self.assertRaisesRegex(ValueError, "not leased"):
            queue.heartbeat("A", "WP02", now=106)
        self.assertEqual(queue.recover_expired_leases(now=124), [])
        self.assertEqual(queue.recover_expired_leases(now=125), ["A"])
        self.assertEqual(queue.items["A"].status, Status.READY)
        self.assertIsNone(queue.items["A"].claimed_by)
        self.assertIsNone(queue.items["A"].lease_expires_at)

    def test_expired_worker_lease_exhausts_retry_budget_safely(self):
        queue = ProductionQueue([WorkItem("A", 1, "Task", "WP01", retry_limit=0)])
        queue.claim_next("WP01", lease_seconds=5, now=10)
        self.assertEqual(queue.recover_expired_leases(now=15), ["A"])
        self.assertEqual(queue.items["A"].status, Status.BLOCKED_WITH_EVIDENCE)

    def test_worker_with_no_ready_assignment_gets_no_work(self):
        queue = ProductionQueue([
            WorkItem("A", 1, "Task", "WP01", dependencies=("B",)),
            WorkItem("B", 2, "Blocked prerequisite", "WP02", schedule_enabled=False),
        ])
        self.assertIsNone(queue.claim_next("WP01"))
        with self.assertRaisesRegex(ValueError, "worker_id is required"):
            queue.claim_next(" ")

    def test_dependency_unlocks_only_after_acceptance(self):
        queue = ProductionQueue([
            WorkItem("A", 1, "Project brief", "WP01"),
            WorkItem("B", 2, "Research", "WP01", dependencies=("A",)),
        ])
        self.assertEqual(queue.items["A"].status, Status.READY)
        self.assertEqual(queue.items["B"].status, Status.NOT_STARTED)
        queue.start("A")
        queue.submit("A", [proof()])
        unlocked = queue.accept("A", reviewer="qa-agent")
        self.assertEqual(unlocked, ["B"])
        self.assertEqual(queue.items["B"].status, Status.READY)

    def test_imported_items_activate_only_after_explicit_dag_configuration(self):
        queue = ProductionQueue([
            WorkItem("A", 1, "Project brief", "WP01", schedule_enabled=False),
            WorkItem("B", 2, "Research", "WP01", schedule_enabled=False),
        ])
        self.assertEqual(queue.items["A"].status, Status.NOT_STARTED)
        self.assertEqual(queue.configure_dependencies("A", []), ["A"])
        self.assertEqual(queue.items["A"].status, Status.READY)
        self.assertEqual(queue.configure_dependencies("B", ["A"]), [])
        self.assertEqual(queue.items["B"].status, Status.NOT_STARTED)

    def test_dependency_configuration_rolls_back_cycles(self):
        queue = ProductionQueue([
            WorkItem("A", 1, "A", "WP01", schedule_enabled=False),
            WorkItem("B", 2, "B", "WP01", schedule_enabled=False),
        ])
        queue.configure_dependencies("A", ["B"])
        with self.assertRaisesRegex(ValueError, "cycle"):
            queue.configure_dependencies("B", ["A"])
        self.assertEqual(queue.items["B"].dependencies, ())
        self.assertFalse(queue.items["B"].schedule_enabled)

    def test_failed_or_unrun_tests_cannot_be_accepted(self):
        queue = ProductionQueue([WorkItem("A", 1, "Brief", "WP01")])
        queue.start("A")
        queue.submit("A", [proof(result="not_run")])
        self.assertEqual(queue.items["A"].status, Status.NEEDS_REVISION)
        with self.assertRaises(ValueError):
            queue.accept("A", reviewer="qa-agent")

    def test_retry_budget_blocks_after_limit(self):
        queue = ProductionQueue([WorkItem("A", 1, "Brief", "WP01", retry_limit=1)])
        queue.start("A")
        self.assertEqual(queue.fail("A", "first failure"), Status.READY)
        queue.start("A")
        self.assertEqual(queue.fail("A", "second failure"), Status.BLOCKED_WITH_EVIDENCE)

    def test_cycle_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "cycle"):
            ProductionQueue([
                WorkItem("A", 1, "A", "WP01", dependencies=("B",)),
                WorkItem("B", 2, "B", "WP01", dependencies=("A",)),
            ])

    def test_evidence_digest_is_validated(self):
        queue = ProductionQueue([WorkItem("A", 1, "Brief", "WP01")])
        queue.start("A")
        with self.assertRaisesRegex(ValueError, "sha256"):
            queue.submit("A", [Evidence("x", "bad", "passed", "sha")])


    def test_human_approval_grant_returns_to_review_not_acceptance(self):
        queue = ProductionQueue([WorkItem("A", 1, "Brief", "WP01")])
        queue.start("A")
        queue.submit("A", [proof()])
        queue.request_human_approval("A", "release exception requires sign-off")
        self.assertEqual(queue.items["A"].status, Status.HUMAN_APPROVAL_REQUIRED)
        queue.approve_human_request("A", "producer", "scope confirmed")
        self.assertEqual(queue.items["A"].status, Status.REVIEW)
        self.assertNotEqual(queue.items["A"].status, Status.ACCEPTED)
        self.assertTrue(queue.events.verify())
        self.assertEqual(queue.events.events[-1]["type"], "HUMAN_APPROVAL_GRANTED")

    def test_human_approval_rejection_returns_to_revision(self):
        queue = ProductionQueue([WorkItem("A", 1, "Brief", "WP01")])
        queue.start("A")
        queue.request_human_approval("A", "visual exception")
        queue.reject_human_request("A", "producer", "identity mismatch")
        self.assertEqual(queue.items["A"].status, Status.NEEDS_REVISION)
        self.assertEqual(queue.items["A"].reason, "identity mismatch")
        self.assertEqual(queue.events.events[-1]["type"], "HUMAN_APPROVAL_REJECTED")

    def test_human_approval_requires_identity_and_reason_and_single_pending_request(self):
        queue = ProductionQueue([WorkItem("A", 1, "Brief", "WP01")])
        queue.start("A")
        queue.request_human_approval("A", "release sign-off")
        with self.assertRaisesRegex(ValueError, "already has a pending"):
            queue.request_human_approval("A", "duplicate")
        with self.assertRaisesRegex(ValueError, "identity and decision reason"):
            queue.approve_human_request("A", "", "ok")
        with self.assertRaisesRegex(KeyError, "unknown work item"):
            queue.reject_human_request("unknown", "producer", "no")

    def test_rejected_work_can_be_revised_and_resubmitted_with_fresh_evidence(self):
        queue = ProductionQueue([WorkItem("A", 1, "Brief", "WP01", retry_limit=1)])
        queue.start("A")
        queue.submit("A", [proof()])
        queue.request_human_approval("A", "producer sign-off")
        queue.reject_human_request("A", "producer", "revise the cut")
        self.assertEqual(queue.requeue_revision("A", "worker", "updated edit"), Status.READY)
        self.assertEqual(queue.items["A"].evidence, [])
        queue.start("A")
        queue.submit("A", [proof("revised-cut.json")])
        self.assertEqual(queue.items["A"].status, Status.REVIEW)

    def test_revision_retry_exhaustion_blocks_with_evidence(self):
        queue = ProductionQueue([WorkItem("A", 1, "Brief", "WP01", retry_limit=0)])
        queue.start("A")
        queue.request_human_approval("A", "sign-off")
        queue.reject_human_request("A", "producer", "not acceptable")
        self.assertEqual(queue.requeue_revision("A", "worker", "retry budget exhausted"),
                         Status.BLOCKED_WITH_EVIDENCE)

    def test_checkpoint_round_trip_preserves_work_evidence_approval_and_event_history(self):
        queue = ProductionQueue([WorkItem("A", 1, "Brief", "WP01")])
        queue.start("A")
        queue.submit("A", [proof("approved-source.json")])
        queue.request_human_approval("A", "producer decision required")
        checkpoint = queue.checkpoint()
        restored = ProductionQueue.from_checkpoint(checkpoint)
        self.assertEqual(restored.items["A"].status, Status.HUMAN_APPROVAL_REQUIRED)
        self.assertEqual(restored.items["A"].evidence[0].artifact, "approved-source.json")
        self.assertIn("A", restored._approval_requests)
        self.assertTrue(restored.events.verify())
        restored.approve_human_request("A", "producer", "approved after recovery")
        self.assertEqual(restored.items["A"].status, Status.REVIEW)

    def test_checkpoint_rejects_tampered_event_history(self):
        queue = ProductionQueue([WorkItem("A", 1, "Brief", "WP01")])
        queue.start("A")
        checkpoint = queue.checkpoint()
        checkpoint["events"][0]["payload"]["attempt"] = 99
        with self.assertRaisesRegex(ValueError, "hash chain is invalid"):
            ProductionQueue.from_checkpoint(checkpoint)

    def test_checkpoint_rejects_missing_pending_approval_record(self):
        queue = ProductionQueue([WorkItem("A", 1, "Brief", "WP01")])
        queue.start("A")
        queue.request_human_approval("A", "sign-off")
        checkpoint = queue.checkpoint()
        checkpoint["approval_requests"] = {}
        with self.assertRaisesRegex(ValueError, "missing pending approval"):
            ProductionQueue.from_checkpoint(checkpoint)

    def test_event_log_is_hash_chained(self):
        queue = ProductionQueue([WorkItem("A", 1, "Brief", "WP01")])
        queue.start("A")
        self.assertTrue(queue.events.verify())
        self.assertIn('"type":"ITEM_STARTED"', queue.events.export_jsonl())


if __name__ == "__main__":
    unittest.main()
