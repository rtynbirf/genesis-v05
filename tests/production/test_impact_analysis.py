import unittest
from GENESIS.production.engine.impact_analysis import plan_artifact_impact

def digest(char): return char * 64

class ArtifactImpactTests(unittest.TestCase):
    def test_only_transitive_consumers_in_dependency_order(self):
        old = {"storyboard": {"sha256": digest("a"), "consumers": ["render"]}}
        new = {"storyboard": {"sha256": digest("b"), "consumers": ["render"]}}
        graph = {"design": [], "render": ["design"], "composite": ["render"], "sound": [], "publish": ["composite", "sound"]}
        plan = plan_artifact_impact(old, new, graph)
        self.assertEqual(plan["impacted_items"], ["render", "composite", "publish"])
        self.assertNotIn("sound", plan["impacted_items"])
        self.assertNotIn("design", plan["impacted_items"])
    def test_added_and_removed_artifacts_are_changes(self):
        plan = plan_artifact_impact({"old": {"sha256": digest("a"), "consumers": ["A"]}}, {"new": {"sha256": digest("b"), "consumers": ["B"]}}, {"A": [], "B": []})
        self.assertEqual(plan["changed_artifacts"], ["new", "old"])
        self.assertEqual(plan["impacted_items"], ["A", "B"])
    def test_identical_manifest_has_no_impact(self):
        manifest = {"asset": {"sha256": digest("a"), "consumers": ["A"]}}
        self.assertEqual(plan_artifact_impact(manifest, manifest, {"A": []})["impacted_items"], [])
    def test_unknown_consumer_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "unknown consumers"):
            plan_artifact_impact({}, {"x": {"sha256": digest("a"), "consumers": ["MISSING"]}}, {"A": []})
    def test_cycle_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "contains a cycle"):
            plan_artifact_impact({}, {"x": {"sha256": digest("a"), "consumers": ["A"]}}, {"A": ["B"], "B": ["A"]})
    def test_invalid_digest_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "invalid sha256"):
            plan_artifact_impact({}, {"x": {"sha256": "bad", "consumers": ["A"]}}, {"A": []})

if __name__ == "__main__": unittest.main()