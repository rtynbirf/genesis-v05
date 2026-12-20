import json
import tempfile
from pathlib import Path
import unittest

from GENESIS.production.engine.checkpoint_store import CheckpointStore
from GENESIS.production.engine.production_queue import ProductionQueue, Status, WorkItem


class CheckpointStoreTests(unittest.TestCase):
    def sample(self):
        queue = ProductionQueue([WorkItem("A", 1, "Brief", "WP01")])
        queue.start("A")
        return queue.checkpoint()

    def test_save_and_load_round_trip(self):
        with tempfile.TemporaryDirectory() as directory:
            store = CheckpointStore(Path(directory) / "state" / "production.json")
            digest = store.save(self.sample())
            restored = ProductionQueue.from_checkpoint(store.load())
            self.assertEqual(len(digest), 64)
            self.assertEqual(restored.items["A"].status, Status.IN_PROGRESS)
            self.assertTrue(restored.events.verify())

    def test_checkpoint_preserves_worker_lease_across_restart(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "production.json"
            queue = ProductionQueue([WorkItem("A", 1, "Brief", "WP01")],
                                    checkpoint_path=str(path))
            queue.claim_next("WP01", lease_seconds=30, now=100)
            restored = ProductionQueue.from_checkpoint_file(str(path))
            self.assertEqual(restored.items["A"].claimed_by, "WP01")
            self.assertEqual(restored.items["A"].lease_expires_at, 130)
            self.assertEqual(restored.recover_expired_leases(now=129), [])
            self.assertEqual(restored.recover_expired_leases(now=130), ["A"])

    def test_tampered_payload_fails_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "production.json"
            store = CheckpointStore(path)
            store.save(self.sample())
            envelope = json.loads(path.read_text(encoding="utf-8"))
            envelope["payload"]["items"][0]["attempts"] = 700
            path.write_text(json.dumps(envelope), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "checksum mismatch"):
                store.load()

    def test_missing_checkpoint_is_not_replaced_with_empty_state(self):
        with tempfile.TemporaryDirectory() as directory:
            store = CheckpointStore(Path(directory) / "missing.json")
            with self.assertRaises(FileNotFoundError):
                store.load()

    def test_queue_persists_every_transition_and_resumes_automatically(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "production.json"
            queue = ProductionQueue([WorkItem("A", 1, "Brief", "WP01")],
                                    checkpoint_path=str(path))
            queue.start("A")
            restored = ProductionQueue.from_checkpoint_file(str(path))
            self.assertEqual(restored.items["A"].status, Status.IN_PROGRESS)
            restored.fail("A", "worker interruption")
            resumed_again = ProductionQueue.from_checkpoint_file(str(path))
            self.assertEqual(resumed_again.items["A"].status, Status.READY)
            self.assertEqual(resumed_again.items["A"].attempts, 1)
            self.assertTrue(resumed_again.events.verify())

    def test_unknown_envelope_version_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "production.json"
            path.write_text(json.dumps({"envelope_schema": 99}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "unsupported checkpoint envelope"):
                CheckpointStore(path).load()


if __name__ == "__main__":
    unittest.main()
