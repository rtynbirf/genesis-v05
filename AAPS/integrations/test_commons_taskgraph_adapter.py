import unittest
from types import SimpleNamespace

from AAPS.integrations.commons_taskgraph_adapter import (
    TaskGraphAdapterError, build_task_graph,
)


class FakeGraph:
    def __init__(self, name):
        self.name = name
        self.nodes = {}
        self.edges = []

    def add(self, node, dur=0, prob=1):
        if node in self.nodes or dur < 0 or not 0 < prob <= 1:
            raise ValueError("invalid node")
        self.nodes[node] = (dur, prob)
        return self

    def dep(self, source, target, w=0, cost=0, cap=None):
        if source not in self.nodes or target not in self.nodes or source == target:
            raise ValueError("invalid edge")
        self.edges.append((source, target, w, cost, cap))
        return self


def fake_kahn(graph):
    indegree = {node: 0 for node in graph.nodes}
    outgoing = {node: [] for node in graph.nodes}
    for source, target, *_ in graph.edges:
        indegree[target] += 1
        outgoing[source].append(target)
    ready = sorted(node for node, degree in indegree.items() if degree == 0)
    order = []
    while ready:
        node = ready.pop(0)
        order.append(node)
        for target in outgoing[node]:
            indegree[target] -= 1
            if indegree[target] == 0:
                ready.append(target)
                ready.sort()
    if len(order) != len(graph.nodes):
        return [], ["cycle"]
    return order, []


FAKE = SimpleNamespace(TaskGraph=FakeGraph, kahn=fake_kahn)


def payload():
    return {
        "schema_version": "aaps.commons-taskgraph.v1",
        "tasks": [
            {"id": "ingest", "duration": 2, "probability": 0.99},
            {"id": "validate", "duration": 1, "probability": 1},
        ],
        "dependencies": [{"from": "ingest", "to": "validate"}],
    }


class CommonsTaskGraphAdapterTests(unittest.TestCase):
    def test_runs_against_pinned_upstream_commons_package(self):
        try:
            import taskgraph as upstream
        except ImportError:
            self.skipTest("pinned COMMONS package is installed by integration CI")
        graph, order = build_task_graph(payload(), taskgraph_module=upstream)
        self.assertEqual(order, ["ingest", "validate"])
        self.assertEqual(graph.dur["ingest"], 2.0)
        self.assertEqual(graph.prob["validate"], 1.0)
        self.assertEqual(graph.succs("ingest"), ["validate"])

    def test_builds_graph_and_returns_topological_order(self):
        graph, order = build_task_graph(payload(), taskgraph_module=FAKE)
        self.assertEqual(order, ["ingest", "validate"])
        self.assertEqual(len(graph.edges), 1)

    def test_rejects_wrong_schema(self):
        data = payload()
        data["schema_version"] = "unknown"
        with self.assertRaises(TaskGraphAdapterError):
            build_task_graph(data, taskgraph_module=FAKE)

    def test_rejects_duplicate_task_ids(self):
        data = payload()
        data["tasks"].append({"id": "ingest"})
        with self.assertRaises(TaskGraphAdapterError):
            build_task_graph(data, taskgraph_module=FAKE)

    def test_rejects_unknown_dependency_endpoint(self):
        data = payload()
        data["dependencies"][0]["to"] = "missing"
        with self.assertRaises(TaskGraphAdapterError):
            build_task_graph(data, taskgraph_module=FAKE)

    def test_rejects_dependency_cycle(self):
        data = payload()
        data["dependencies"].append({"from": "validate", "to": "ingest"})
        with self.assertRaises(TaskGraphAdapterError):
            build_task_graph(data, taskgraph_module=FAKE)

    def test_rejects_unhashable_dependency_endpoint(self):
        data = payload()
        data["dependencies"][0]["to"] = ["validate"]
        with self.assertRaises(TaskGraphAdapterError):
            build_task_graph(data, taskgraph_module=FAKE)

    def test_rejects_integer_too_large_for_finite_float(self):
        data = payload()
        data["tasks"][0]["duration"] = 10 ** 10000
        with self.assertRaises(TaskGraphAdapterError):
            build_task_graph(data, taskgraph_module=FAKE)

    def test_rejects_negative_dependency_capacity(self):
        data = payload()
        data["dependencies"][0]["capacity"] = -1
        with self.assertRaises(TaskGraphAdapterError):
            build_task_graph(data, taskgraph_module=FAKE)

    def test_rejects_non_finite_duration(self):
        data = payload()
        data["tasks"][0]["duration"] = float("nan")
        with self.assertRaises(TaskGraphAdapterError):
            build_task_graph(data, taskgraph_module=FAKE)

    def test_rejects_bool_as_numeric_duration(self):
        data = payload()
        data["tasks"][0]["duration"] = True
        with self.assertRaises(TaskGraphAdapterError):
            build_task_graph(data, taskgraph_module=FAKE)


if __name__ == "__main__":
    unittest.main()
