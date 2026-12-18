from __future__ import annotations

import json
import unittest
from pathlib import Path

from commons_taskgraph_adapter import COMMONS_COMMIT, project_dependency_graph


FIXTURE = {
    "schema": "aaps.production-dependency-graph",
    "schema_version": "0.1.0",
    "graph_id": "test",
    "execution_authority": False,
    "scheduling_enabled": False,
    "nodes": [
        {"id": "C11", "namespace": "AAPS_CYCLE"},
        {"id": "C12", "namespace": "AAPS_CYCLE"},
        {"id": "G0", "namespace": "GENESIS_GATE"},
    ],
    "edges": [
        {"from": "C11", "to": "C12"},
    ],
}


class CommonsTaskGraphAdapterTests(unittest.TestCase):
    def test_projects_dag_through_pinned_commons(self):
        result = project_dependency_graph(FIXTURE)
        self.assertEqual(result["commons"]["commit"], COMMONS_COMMIT)
        self.assertEqual(result["projection"]["node_count"], 3)
        self.assertEqual(result["projection"]["edge_count"], 1)
        self.assertEqual(result["projection"]["topological_order"], [
            "AAPS_CYCLE:C11", "AAPS_CYCLE:C12", "GENESIS_GATE:G0"
        ])
        self.assertEqual(result["projection"]["durations"], "UNKNOWN_NOT_ASSIGNED")
        self.assertFalse(result["policy"]["execution_authority"])
        self.assertFalse(result["policy"]["scheduling_enabled"])

    def test_rejects_cycles(self):
        cyclic = json.loads(json.dumps(FIXTURE))
        cyclic["edges"].append({"from": "C12", "to": "C11"})
        with self.assertRaisesRegex(ValueError, "cycle"):
            project_dependency_graph(cyclic)

    def test_rejects_duplicate_edges(self):
        duplicate = json.loads(json.dumps(FIXTURE))
        duplicate["edges"].append({"from": "C11", "to": "C12"})
        with self.assertRaisesRegex(ValueError, "duplicate dependency edge"):
            project_dependency_graph(duplicate)

    def test_rejects_unknown_or_ambiguous_endpoint(self):
        broken = json.loads(json.dumps(FIXTURE))
        broken["edges"].append({"from": "missing", "to": "C12"})
        with self.assertRaisesRegex(ValueError, "resolve uniquely"):
            project_dependency_graph(broken)

    def test_rejects_execution_authority(self):
        unsafe = json.loads(json.dumps(FIXTURE))
        unsafe["execution_authority"] = True
        with self.assertRaisesRegex(ValueError, "non-executable"):
            project_dependency_graph(unsafe)

    def test_rejects_unpinned_commons(self):
        with self.assertRaisesRegex(ValueError, "reviewed pin"):
            project_dependency_graph(FIXTURE, "main")


if __name__ == "__main__":
    unittest.main()
