from __future__ import annotations

import copy
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

import claim_work_package as cwp


def registry() -> dict:
    return {
        "schema": "genesis.capability-registry",
        "work_packages": [
            {"id": "WP-001", "title": "Sample", "status": "NOT_STARTED"},
            {"id": "WP-002", "title": "Another", "status": "READY"},
        ],
    }


class ClaimWorkPackageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.path = self.root / "registry.json"
        self.write(registry())

    def tearDown(self):
        self.temp.cleanup()

    def write(self, document):
        self.path.write_text(json.dumps(document), encoding="utf-8")

    def read(self):
        return json.loads(self.path.read_text(encoding="utf-8"))

    def call(self, *argv):
        return cwp.main(list(argv))

    def test_claim_sets_lease_fields(self):
        rc = self.call("claim", "--registry", str(self.path), "--package", "WP-001",
                       "--by", "agent-a", "--ttl-hours", "24")
        self.assertEqual(rc, 0)
        claim = self.read()["work_packages"][0]["claim"]
        self.assertEqual(claim["owner"], "agent-a")
        self.assertEqual(
            datetime.strptime(claim["lease_expires_at"], cwp.ISO).replace(tzinfo=timezone.utc)
            - datetime.strptime(claim["claimed_at"], cwp.ISO).replace(tzinfo=timezone.utc),
            timedelta(hours=24),
        )

    def test_second_agent_is_refused_while_lease_is_active(self):
        self.call("claim", "--registry", str(self.path), "--package", "WP-001",
                  "--by", "agent-a", "--ttl-hours", "24")
        rc = self.call("claim", "--registry", str(self.path), "--package", "WP-001",
                       "--by", "agent-b")
        self.assertEqual(rc, 1)
        self.assertEqual(self.read()["work_packages"][0]["claim"]["owner"], "agent-a")

    def test_expired_lease_is_free_to_take(self):
        document = self.read()
        document["work_packages"][0]["claim"] = {
            "owner": "agent-dead",
            "claimed_at": "2026-12-01T00:00:00Z",
            "lease_expires_at": "2026-12-02T00:00:00Z",
        }
        self.write(document)
        rc = self.call("claim", "--registry", str(self.path), "--package", "WP-001",
                       "--by", "agent-b", "--ttl-hours", "1")
        self.assertEqual(rc, 0)
        self.assertEqual(self.read()["work_packages"][0]["claim"]["owner"], "agent-b")

    def test_release_by_owner_clears_lease(self):
        self.call("claim", "--registry", str(self.path), "--package", "WP-001",
                  "--by", "agent-a", "--ttl-hours", "24")
        rc = self.call("release", "--registry", str(self.path), "--package", "WP-001",
                       "--by", "agent-a")
        self.assertEqual(rc, 0)
        self.assertNotIn("claim", self.read()["work_packages"][0])

    def test_release_by_non_owner_is_refused(self):
        self.call("claim", "--registry", str(self.path), "--package", "WP-001",
                  "--by", "agent-a", "--ttl-hours", "24")
        rc = self.call("release", "--registry", str(self.path), "--package", "WP-001",
                       "--by", "agent-b")
        self.assertEqual(rc, 1)
        self.assertEqual(self.read()["work_packages"][0]["claim"]["owner"], "agent-a")

    def test_unknown_package_fails_closed(self):
        rc = self.call("claim", "--registry", str(self.path), "--package", "WP-999",
                       "--by", "agent-a")
        self.assertEqual(rc, 2)

    def test_validate_accepts_clean_registry(self):
        self.call("claim", "--registry", str(self.path), "--package", "WP-002",
                  "--by", "agent-a", "--ttl-hours", "5")
        rc = self.call("validate", "--registry", str(self.path))
        self.assertEqual(rc, 0)

    def test_validate_rejects_malformed_claim(self):
        document = self.read()
        document["work_packages"][0]["claim"] = {"owner": "x"}
        self.write(document)
        rc = self.call("validate", "--registry", str(self.path))
        self.assertEqual(rc, 1)

    def test_validate_rejects_backwards_lease(self):
        document = self.read()
        document["work_packages"][0]["claim"] = {
            "owner": "x",
            "claimed_at": "2026-12-02T00:00:00Z",
            "lease_expires_at": "2026-12-01T00:00:00Z",
        }
        self.write(document)
        rc = self.call("validate", "--registry", str(self.path))
        self.assertEqual(rc, 1)

    def test_real_registry_stays_valid_and_claim_compatible(self):
        source = Path(__file__).resolve().parent / cwp.REGISTRY_DEFAULT
        if not source.exists():
            self.skipTest("registry fixture not present")
        document = json.loads(source.read_text(encoding="utf-8"))
        rc = cwp.main(["validate", "--registry", str(source)])
        self.assertEqual(rc, 0)
        probed = copy.deepcopy(document)
        first = probed["work_packages"][0]
        first["claim"] = {
            "owner": "probe-agent",
            "claimed_at": "2026-12-30T00:00:00Z",
            "lease_expires_at": "2026-12-31T00:00:00Z",
        }
        probe = self.root / "probe.json"
        probe.write_text(json.dumps(probed), encoding="utf-8")
        rc = cwp.main(["validate", "--registry", str(probe)])
        self.assertEqual(rc, 0)


if __name__ == "__main__":
    raise SystemExit(unittest.main())
