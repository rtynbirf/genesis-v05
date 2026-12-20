import unittest
from GENESIS.production.engine.artifact_registry import ArtifactRegistry

class ArtifactRegistryTests(unittest.TestCase):
    def test_publish_versions_and_preserves_history(self):
        registry = ArtifactRegistry()
        first = registry.publish("storyboard", b"v1", source_item="C14", producer="WP02", commit="abc")
        second = registry.publish("storyboard", b"v2", source_item="C14", producer="WP02", commit="def", parents=[first["sha256"]])
        self.assertEqual((first["version"], second["version"]), (1, 2))
        self.assertEqual(registry.get("storyboard", first["sha256"])["commit"], "abc")
        self.assertEqual(registry.get("storyboard")["sha256"], second["sha256"])
        self.assertTrue(registry.verify())
    def test_unknown_parent_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "unknown parent"):
            ArtifactRegistry().publish("x", b"x", source_item="1", producer="WP01", commit="abc", parents=["missing"])
    def test_duplicate_parent_is_rejected(self):
        registry = ArtifactRegistry()
        parent = registry.publish("p", b"p", source_item="1", producer="WP01", commit="abc")
        with self.assertRaisesRegex(ValueError, "duplicate parent"):
            registry.publish("c", b"c", source_item="2", producer="WP02", commit="def", parents=[parent["sha256"], parent["sha256"]])
    def test_same_content_does_not_create_duplicate_version(self):
        registry = ArtifactRegistry()
        one = registry.publish("x", b"same", source_item="1", producer="WP01", commit="abc")
        two = registry.publish("x", b"same", source_item="1", producer="WP01", commit="abc")
        self.assertEqual(one, two)
        self.assertEqual(len(registry.history("x")), 1)
    def test_same_content_with_conflicting_provenance_fails(self):
        registry = ArtifactRegistry()
        registry.publish("x", b"same", source_item="1", producer="WP01", commit="abc")
        with self.assertRaisesRegex(ValueError, "different provenance"):
            registry.publish("x", b"same", source_item="2", producer="WP02", commit="def")
    def test_missing_provenance_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "are required"):
            ArtifactRegistry().publish("x", b"x", source_item="", producer="WP01", commit="abc")

    def test_checkpoint_round_trip_preserves_interleaved_publication_order(self):
        registry = ArtifactRegistry()
        a1 = registry.publish("z-board", b"z1", source_item="C14", producer="WP02", commit="a")
        b1 = registry.publish("a-audio", b"a1", source_item="C15", producer="WP03", commit="b")
        a2 = registry.publish("z-board", b"z2", source_item="C14", producer="WP02", commit="c", parents=[a1["sha256"]])
        restored = ArtifactRegistry.from_checkpoint(registry.checkpoint())
        self.assertEqual(restored.history("z-board"), registry.history("z-board"))
        self.assertEqual(restored.history("a-audio"), registry.history("a-audio"))
        self.assertEqual([event["payload"]["artifact_id"] for event in restored.events], ["z-board", "a-audio", "z-board"])
        self.assertTrue(restored.verify())
    def test_checkpoint_round_trip_preserves_versions_and_event_chain(self):
        registry = ArtifactRegistry()
        first = registry.publish("board", b"v1", source_item="C14", producer="WP02", commit="abc")
        registry.publish("board", b"v2", source_item="C14", producer="WP02", commit="def", parents=[first["sha256"]])
        restored = ArtifactRegistry.from_checkpoint(registry.checkpoint())
        self.assertEqual(restored.history("board"), registry.history("board"))
        self.assertTrue(restored.verify())

    def test_checkpoint_rejects_tampered_event(self):
        registry = ArtifactRegistry()
        registry.publish("board", b"v1", source_item="C14", producer="WP02", commit="abc")
        checkpoint = registry.checkpoint()
        checkpoint["events"][0]["payload"]["commit"] = "tampered"
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            ArtifactRegistry.from_checkpoint(checkpoint)

    def test_checkpoint_rejects_version_event_mismatch(self):
        registry = ArtifactRegistry()
        registry.publish("board", b"v1", source_item="C14", producer="WP02", commit="abc")
        checkpoint = registry.checkpoint()
        checkpoint["versions"][0]["commit"] = "tampered"
        with self.assertRaisesRegex(ValueError, "version/event mismatch"):
            ArtifactRegistry.from_checkpoint(checkpoint)

if __name__ == "__main__": unittest.main()