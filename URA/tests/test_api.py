from fastapi.testclient import TestClient

from ura.main import app


def test_graph_retains_conflicting_relations_and_provenance():
    with TestClient(app) as client:
        left = client.post("/v1/nodes", json={"id": "test-left", "kind": "concept", "value": "A"})
        right = client.post("/v1/nodes", json={"id": "test-right", "kind": "concept", "value": "B"})
        assert left.status_code == 200
        assert right.status_code == 200

        common = {
            "source": "test-left",
            "target": "test-right",
            "evidence": [{"source": "test-fixture"}],
            "origin": {"system": "test", "artifact": "fixture-1"},
        }
        first = client.post("/v1/relations", json={**common, "relation": "supports"})
        second = client.post("/v1/relations", json={**common, "relation": "contradicts"})
        assert first.status_code == 200
        assert second.status_code == 200
        assert first.json()["id"] != second.json()["id"]

        graph = client.get("/v1/graph/test-left")
        assert graph.status_code == 200
        relations = graph.json()["relations"]
        assert {item["relation"] for item in relations} >= {"supports", "contradicts"}
        assert all(item["origin"]["system"] == "test" for item in relations)


def test_relation_requires_existing_endpoints():
    with TestClient(app) as client:
        response = client.post("/v1/relations", json={
            "source": "missing-a", "target": "missing-b", "relation": "linked"
        })
        assert response.status_code == 404


def test_evidence_verification_does_not_claim_truth():
    with TestClient(app) as client:
        created = client.post("/v1/nodes", json={
            "id": "test-evidence", "kind": "document",
            "value": {"text": "fixture", "sha256": "abc"},
            "origin": {"sha256": "abc"},
        })
        assert created.status_code == 200
        result = client.post("/v1/evidence/verify", json={"node_id": "test-evidence"})
        assert result.status_code == 200
        assert result.json()["byte_identity_verified"] is True
        assert result.json()["publisher_identity_verified"] is False
        assert result.json()["truth_verified"] is False
