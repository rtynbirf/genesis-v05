"""Acceptance tests for WTIE PID0→PID1 semantic mapping."""
import unittest
from wtie_interop import Concept, Mapping, MappingError, MappingRegistry


class TestMappingRegistry(unittest.TestCase):
    def setUp(self):
        self.source = Concept("EBUCOREPLUS", "EditorialWork", "Editorial Work")
        self.target = Concept("GENESIS", "WORK", "Creative Work")

    def test_exact_mapping_is_explicit_and_lossless(self):
        registry = MappingRegistry([Mapping(
            self.source, self.target, "EXACT",
            "EBUCorePlus specification section on Editorial Work",
            "Both concepts denote the same work-level entity."
        )])
        result = registry.resolve(self.source)
        self.assertEqual(result["status"], "EXACT")
        self.assertTrue(result["lossless"])
        self.assertFalse(result["requires_review"])

    def test_related_concept_is_not_promoted_to_equivalence(self):
        registry = MappingRegistry([Mapping(
            self.source, self.target, "RELATED_TO",
            "Reviewed ontology mapping",
            "Related concepts; identity equivalence is not established."
        )])
        result = registry.resolve(self.source)
        self.assertEqual(result["status"], "RELATED_ONLY")
        self.assertFalse(result["lossless"])
        self.assertTrue(result["requires_review"])

    def test_unmapped_concept_is_preserved(self):
        result = MappingRegistry().resolve(self.source)
        self.assertEqual(result["status"], "UNMAPPED")
        self.assertEqual(result["source"]["concept_id"], "EditorialWork")

    def test_conflicting_exact_mapping_is_rejected(self):
        other = Concept("GENESIS", "EPISODE", "Episode")
        registry = MappingRegistry([Mapping(
            self.source, self.target, "EXACT", "ref-1", "same meaning"
        )])
        with self.assertRaises(MappingError):
            registry.register(Mapping(
                self.source, other, "EXACT", "ref-2", "different meaning"
            ))

    def test_missing_provenance_is_rejected(self):
        with self.assertRaises(MappingError):
            Mapping(self.source, self.target, "EXACT", "", "reason")


if __name__ == "__main__":
    unittest.main()
