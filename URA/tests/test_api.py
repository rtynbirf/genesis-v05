from fastapi.testclient import TestClient
from uuid import uuid4

from ura.main import app


def test_graph_retains_conflicting_relations_and_provenance():
    suffix = uuid4().hex
    left_id, right_id = f"test-left-{suffix}", f"test-right-{suffix}"
    with TestClient(app) as client:
        left = client.post("/v1/nodes", json={"id": left_id, "kind": "concept", "value": "A"})
        right = client.post("/v1/nodes", json={"id": right_id, "kind": "concept", "value": "B"})
        assert left.status_code == 200
        assert right.status_code == 200

        common = {
            "source": left_id,
            "target": right_id,
            "evidence": [{"source": "test-fixture"}],
            "origin": {"system": "test", "artifact": "fixture-1"},
        }
        first = client.post("/v1/relations", json={**common, "relation": "supports"})
        second = client.post("/v1/relations", json={**common, "relation": "contradicts"})
        assert first.status_code == 200
        assert second.status_code == 200
        assert first.json()["id"] != second.json()["id"]

        graph = client.get(f"/v1/graph/{left_id}")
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
    evidence_id = f"test-evidence-{uuid4().hex}"
    with TestClient(app) as client:
        created = client.post("/v1/nodes", json={
            "id": evidence_id, "kind": "document",
            "value": {"text": "fixture", "sha256": "abc"},
            "origin": {"sha256": "abc"},
        })
        assert created.status_code == 200
        result = client.post("/v1/evidence/verify", json={"node_id": evidence_id})
        assert result.status_code == 200
        assert result.json()["byte_identity_verified"] is True
        assert result.json()["publisher_identity_verified"] is False
        assert result.json()["truth_verified"] is False



def test_event_log_is_retrievable_after_mutation():
    node_id = f"test-events-{uuid4().hex}"
    with TestClient(app) as client:
        created = client.post("/v1/nodes", json={
            "id": node_id, "kind": "concept", "value": "event replay"
        })
        assert created.status_code == 200
        events = client.get("/v1/events")
        assert events.status_code == 200
        matches = [event for event in events.json() if event["subject_id"] == node_id]
        assert len(matches) == 1
        assert matches[0]["event"] == "node.created"
        assert matches[0]["id"]
