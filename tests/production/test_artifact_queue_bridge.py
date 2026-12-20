import unittest
from GENESIS.production.engine.artifact_registry import ArtifactRegistry
from GENESIS.production.engine.artifact_queue_bridge import publish_accepted_result, validate_pinned_inputs
from GENESIS.production.engine.production_queue import Evidence, ProductionQueue, Status, WorkItem

class ArtifactQueueBridgeTests(unittest.TestCase):
    def make_queue(self, status=Status.ACCEPTED):
        q = ProductionQueue([WorkItem("C14", 14, "Storyboard", "WP02", schedule_enabled=False)])
        item = q.items["C14"]
        item.status = status
        if status == Status.ACCEPTED:
            item.evidence = [Evidence("storyboard", "a" * 64, "passed", "commit-1")]
        return q
    def test_publish_requires_accepted_item_and_evidence_commit(self):
        registry = ArtifactRegistry()
        with self.assertRaisesRegex(ValueError, "requires ACCEPTED"):
            publish_accepted_result(self.make_queue(Status.REVIEW), registry, "C14", "board", b"x", commit="commit-1")
        with self.assertRaisesRegex(ValueError, "not present in accepted evidence"):
            publish_accepted_result(self.make_queue(), registry, "C14", "board", b"x", commit="other")
    def test_accepted_result_is_published_with_work_package_provenance(self):
        registry = ArtifactRegistry()
        row = publish_accepted_result(self.make_queue(), registry, "C14", "board", b"x", commit="commit-1")
        self.assertEqual(row["source_item"], "C14")
        self.assertEqual(row["producer"], "WP02")
    def test_pinned_input_must_be_latest(self):
        registry = ArtifactRegistry()
        old = registry.publish("board", b"v1", source_item="C14", producer="WP02", commit="commit-1")
        registry.publish("board", b"v2", source_item="C14", producer="WP02", commit="commit-2")
        with self.assertRaisesRegex(ValueError, "stale production inputs"):
            validate_pinned_inputs(registry, {"board": old["sha256"]})
    def test_latest_pinned_input_resolves(self):
        registry = ArtifactRegistry()
        row = registry.publish("board", b"v1", source_item="C14", producer="WP02", commit="commit-1")
        self.assertEqual(validate_pinned_inputs(registry, {"board": row["sha256"]})["board"]["version"], 1)

if __name__ == "__main__": unittest.main()