import tempfile
import unittest
from pathlib import Path
from GENESIS.production.engine.artifact_registry import ArtifactRegistry
from GENESIS.production.engine.production_queue import Evidence, ProductionQueue, Status, WorkItem
from GENESIS.production.engine.production_state_store import ProductionStateStore

class ProductionStateStoreTests(unittest.TestCase):
    def make_state(self):
        queue = ProductionQueue([WorkItem("C14", 14, "Storyboard", "WP02")])
        item = queue.items["C14"]
        item.status = Status.ACCEPTED
        item.evidence = [Evidence("storyboard", "a" * 64, "passed", "commit-1")]
        registry = ArtifactRegistry()
        registry.publish("storyboard", b"approved", source_item="C14", producer="WP02", commit="commit-1")
        return queue, registry

    def test_joint_checkpoint_round_trip(self):
        queue, registry = self.make_state()
        with tempfile.TemporaryDirectory() as directory:
            store = ProductionStateStore(Path(directory) / "production-state.json")
            store.save(queue, registry)
            restored_queue, restored_registry = store.load()
        self.assertEqual(restored_queue.items["C14"].status, Status.ACCEPTED)
        self.assertEqual(restored_registry.history("storyboard"), registry.history("storyboard"))

    def test_rejects_artifact_from_unaccepted_source(self):
        queue, registry = self.make_state()
        queue.items["C14"].status = Status.REVIEW
        with tempfile.TemporaryDirectory() as directory:
            store = ProductionStateStore(Path(directory) / "state.json")
            with self.assertRaisesRegex(ValueError, "not ACCEPTED"):
                store.save(queue, registry)

    def test_historical_artifact_versions_survive_later_accepted_commit(self):
        queue, registry = self.make_state()
        registry.publish("storyboard", b"approved-v2", source_item="C14", producer="WP02", commit="commit-2")
        queue.items["C14"].evidence = [Evidence("storyboard", "b" * 64, "passed", "commit-2")]
        with tempfile.TemporaryDirectory() as directory:
            store = ProductionStateStore(Path(directory) / "state.json")
            store.save(queue, registry)
            _, restored = store.load()
        self.assertEqual([row["commit"] for row in restored.history("storyboard")], ["commit-1", "commit-2"])
if __name__ == "__main__": unittest.main()