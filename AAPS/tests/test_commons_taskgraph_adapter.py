import os
import unittest

from AAPS.integrations.commons_taskgraph.adapter import (
    SourcePinMismatch,
    analyze_graph,
    validate_graph_spec,
)


VALID_GRAPH = {
    "schema": "aaps-dependency-graph",
    "version": "0.1.0",
    "name": "test plan",
    "nodes": [
        {"id": "story", "duration": 2},
        {"id": "board", "duration": 3},
        {"id": "review", "duration": 1},
    ],
    "edges": [
        {"from": "story", "to": "board"},
        {"from": "board", "to": "review", "lag": 0.5},
    ],
}


class CommonsTaskgraphAdapterTests(unittest.TestCase):
    def test_validates_graph_contract(self):
        nodes, edges = validate_graph_spec(VALID_GRAPH)
        self.assertEqual([n["id"] for n in nodes], ["story", "board", "review"])
        self.assertEqual(len(edges), 2)

    def test_rejects_duplicate_nodes(self):
        graph = dict(VALID_GRAPH, nodes=VALID_GRAPH["nodes"] + [VALID_GRAPH["nodes"][0]])
        with self.assertRaisesRegex(ValueError, "duplicate node"):
            validate_graph_spec(graph)

    def test_rejects_unknown_edge_endpoint(self):
        graph = dict(VALID_GRAPH, edges=[{"from": "story", "to": "missing"}])
        with self.assertRaisesRegex(ValueError, "unknown node"):
            validate_graph_spec(graph)

    def test_rejects_malformed_edge_endpoint_types(self):
        graph = dict(VALID_GRAPH, edges=[{"from": [], "to": "board"}])
        with self.assertRaisesRegex(ValueError, "unknown node"):
            validate_graph_spec(graph)

    def test_rejects_duplicate_edges(self):
        graph = dict(VALID_GRAPH, edges=[
            {"from": "story", "to": "board"},
            {"from": "story", "to": "board"},
        ])
        with self.assertRaisesRegex(ValueError, "duplicate dependency"):
            validate_graph_spec(graph)

    def test_rejects_negative_or_nonfinite_durations(self):
        for value in (-1, float("inf"), float("nan"), True):
            graph = dict(VALID_GRAPH, nodes=[{"id": "story", "duration": value}])
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "duration"):
                validate_graph_spec(graph)

    def test_rejects_invalid_probabilities(self):
        for value in (0, 1.1, float("nan"), True):
            graph = dict(VALID_GRAPH, nodes=[{"id": "story", "duration": 1, "probability": value}])
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "probability"):
                validate_graph_spec(graph)

    def test_actual_commons_integration_when_checkout_is_available(self):
        commons_root = os.environ.get("AAPS_COMMONS_ROOT")
        if not commons_root:
            self.skipTest("CI supplies the pinned COMMONS checkout; no local checkout configured")
        result = analyze_graph(VALID_GRAPH, commons_root)
        self.assertTrue(result["read_only"])
        self.assertFalse(result["execution_authorized"])
        self.assertEqual(result["source"]["commit"], "1f1bf083d3126c17042ca7fa77059adca5f476bc")
        self.assertAlmostEqual(result["analysis"]["makespan"], 6.5)
        self.assertEqual(result["analysis"]["critical_path"], ["story", "board", "review"])

    def test_cycles_fail_closed_when_checkout_is_available(self):
        commons_root = os.environ.get("AAPS_COMMONS_ROOT")
        if not commons_root:
            self.skipTest("CI supplies the pinned COMMONS checkout; no local checkout configured")
        graph = dict(VALID_GRAPH, edges=[
            {"from": "story", "to": "board"},
            {"from": "board", "to": "story"},
        ])
        with self.assertRaisesRegex(ValueError, "acyclic"):
            analyze_graph(graph, commons_root)


if __name__ == "__main__":
    unittest.main()
