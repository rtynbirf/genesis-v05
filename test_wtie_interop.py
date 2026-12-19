#!/usr/bin/env python3
"""Regression tests for the lossless PID0/PID1 WTIE interoperability kernel."""
import unittest

from wtie_interop import (
    InteropError, TermMapping, normalize_graph, normalize_source_record,
    verify_round_trip,
)


class TestWTIEInterop(unittest.TestCase):
    def setUp(self):
        self.mappings = [
            TermMapping("EBUCOREPLUS", "EditorialWork", "CREATIVE_WORK", "map-0.1"),
            TermMapping("KITSU", "Episode", "PRODUCTION_UNIT", "map-0.1", "EPISODE_OF"),
        ]

    def test_known_terms_map_without_losing_source(self):
        record = {
            "source_system": "EBUCOREPLUS",
            "source_id": "work-42",
            "source_term": "EditorialWork",
            "title": "Example",
            "custom": {"preserve": [1, 2, 3]},
        }
        node = normalize_source_record(record, self.mappings)
        self.assertEqual(node["canonical_type"], "CREATIVE_WORK")
        self.assertEqual(node["mapping_status"], "MAPPED")
        self.assertEqual(node["source"]["record"], record)

    def test_unknown_terms_are_preserved_not_guessed(self):
        record = {"source_system": "LOCAL", "source_id": "x1",
                  "source_term": "UnregisteredFutureWork", "payload": {"x": 1}}
        node = normalize_source_record(record, self.mappings)
        self.assertEqual(node["canonical_type"], "UNMAPPED")
        self.assertEqual(node["source"]["term"], "UnregisteredFutureWork")
        self.assertEqual(node["source"]["record"], record)

    def test_graph_retains_provenance_and_round_trips(self):
        records = [
            {"source_system": "KITSU", "source_id": "series-1",
             "source_term": "Production"},
            {"source_system": "KITSU", "source_id": "ep-1",
             "source_term": "Episode", "target_source_id": "series-1",
             "source_relation": "parent"},
        ]
        graph = normalize_graph(records, self.mappings)
        self.assertTrue(verify_round_trip(graph))
        self.assertEqual(len(graph["edges"]), 1)
        self.assertEqual(graph["edges"][0]["provenance"]["source_record_id"], "ep-1")
        self.assertIn("Production", graph["unmapped_terms"])

    def test_duplicate_identity_rejected(self):
        record = {"source_system": "X", "source_id": "1", "source_term": "A"}
        with self.assertRaises(InteropError):
            normalize_graph([record, record], self.mappings)

    def test_dangling_relation_rejected(self):
        record = {"source_system": "X", "source_id": "1", "source_term": "A",
                  "target_source_id": "missing"}
        with self.assertRaises(InteropError):
            normalize_graph([record], self.mappings)

    def test_invalid_identity_rejected(self):
        with self.assertRaises(InteropError):
            normalize_source_record({"source_system": "", "source_id": "1",
                                     "source_term": "A"}, self.mappings)


if __name__ == "__main__":
    unittest.main(verbosity=2)
