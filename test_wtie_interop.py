#!/usr/bin/env python3
"""Regression tests for the lossless PID0/PID1 WTIE interoperability kernel."""
import unittest
from wtie_interop import InteropError, TermMapping, normalize_graph, normalize_source_record, verify_round_trip


class TestWTIEInterop(unittest.TestCase):
    def setUp(self):
        self.mappings = [
            TermMapping("TEST_META", "CreativeWork", "CREATIVE_WORK", "test-map-0.1"),
            TermMapping("TEST_TRACKER", "Episode", "PRODUCTION_UNIT", "test-map-0.1", "EPISODE_OF"),
        ]

    def test_known_term_maps_without_losing_source(self):
        record = {"source_system": "TEST_META", "source_id": "work-42",
                  "source_term": "CreativeWork", "title": "Example",
                  "custom": {"preserve": [1, 2, 3]}}
        node = normalize_source_record(record, self.mappings)
        self.assertEqual(node["canonical_type"], "CREATIVE_WORK")
        self.assertEqual(node["mapping_status"], "MAPPED")
        self.assertEqual(node["source"]["record"], record)
        self.assertTrue(node["source_record_sha256"])

    def test_unknown_terms_are_preserved_not_guessed(self):
        record = {"source_system": "LOCAL", "source_id": "x1",
                  "source_term": "FutureWork", "payload": {"x": 1}}
        node = normalize_source_record(record, self.mappings)
        self.assertEqual(node["canonical_type"], "UNMAPPED")
        self.assertEqual(node["source"]["record"], record)

    def test_graph_provenance_and_round_trip(self):
        records = [
            {"source_system": "TEST_TRACKER", "source_id": "series-1", "source_term": "Production"},
            {"source_system": "TEST_TRACKER", "source_id": "ep-1", "source_term": "Episode",
             "target_source_id": "series-1", "source_relation": "parent"},
        ]
        graph = normalize_graph(records, self.mappings)
        self.assertTrue(verify_round_trip(graph))
        self.assertEqual(len(graph["edges"]), 1)
        self.assertIn("Production", graph["unmapped_terms"])

    def test_edge_tampering_is_detected(self):
        records = [
            {"source_system": "A", "source_id": "parent", "source_term": "P"},
            {"source_system": "B", "source_id": "child", "source_term": "C",
             "target_source_system": "A", "target_source_id": "parent"},
        ]
        graph = normalize_graph(records, [])
        graph["edges"][0]["to"] = "A:forged"
        self.assertFalse(verify_round_trip(graph))

    def test_unmapped_index_tampering_is_detected(self):
        graph = normalize_graph([{"source_system": "X", "source_id": "1",
                                  "source_term": "Unknown"}], [])
        graph["unmapped_terms"] = []
        self.assertFalse(verify_round_trip(graph))

    def test_payload_tampering_is_detected(self):
        graph = normalize_graph([{"source_system": "X", "source_id": "1",
                                  "source_term": "A", "title": "Original"}], [])
        graph["nodes"][0]["source"]["record"]["title"] = "Tampered"
        self.assertFalse(verify_round_trip(graph))

    def test_cross_system_relation_is_supported(self):
        records = [
            {"source_system": "A", "source_id": "parent", "source_term": "P"},
            {"source_system": "B", "source_id": "child", "source_term": "C",
             "target_source_system": "A", "target_source_id": "parent"},
        ]
        graph = normalize_graph(records, [])
        self.assertEqual(graph["edges"][0]["to"], "A:parent")

    def test_ambiguous_mapping_is_rejected(self):
        bad = self.mappings + [TermMapping("TEST_META", "CreativeWork", "OTHER", "test-map-0.2")]
        with self.assertRaises(InteropError):
            normalize_graph([], bad)

    def test_duplicate_identity_rejected(self):
        record = {"source_system": "X", "source_id": "1", "source_term": "A"}
        with self.assertRaises(InteropError):
            normalize_graph([record, record], self.mappings)

    def test_dangling_relation_rejected(self):
        record = {"source_system": "X", "source_id": "1", "source_term": "A",
                  "target_source_id": "missing"}
        with self.assertRaises(InteropError):
            normalize_graph([record], self.mappings)

    def test_non_json_values_rejected(self):
        with self.assertRaises(InteropError):
            normalize_source_record({"source_system": "X", "source_id": "1",
                                     "source_term": "A", "bad": object()}, [])

if __name__ == "__main__":
    unittest.main(verbosity=2)
