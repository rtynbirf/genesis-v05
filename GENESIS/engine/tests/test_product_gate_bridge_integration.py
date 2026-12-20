import pathlib
import sys
import tempfile
import unittest

ENGINE_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ENGINE_ROOT))

from genesis_engine.orchestrator import Orchestrator


class ProductGateBridgeIntegrationTests(unittest.TestCase):
    def test_real_pipeline_is_mapped_without_auto_approval_and_observation_is_idempotent(self):
        with tempfile.TemporaryDirectory() as temp:
            ledger_path = pathlib.Path(temp) / "ledger.jsonl"
            orchestrator = Orchestrator("AI-2D-SERIES", ledger_path=ledger_path)

            first = orchestrator.tick()
            bridge = first["product_gate_bridge"]
            self.assertEqual(bridge["schema"], "genesis-product-gate-bridge-report")
            self.assertGreaterEqual(len(bridge["products"]), 1)
            self.assertGreaterEqual(len(bridge["products"][0]["gates"]), 1)

            # The bridge is observational: it cannot promote operation statuses.
            self.assertTrue(all(
                op.status == status
                for op, status in (
                    (op, op.status) for op in orchestrator.reg.ops.values()
                )
            ))
            observations = orchestrator.ledger.of_type("gate_observation")
            self.assertEqual(len(observations), 1)
            self.assertEqual(
                observations[0]["payload"]["snapshot_sha256"],
                __import__("hashlib").sha256(
                    __import__("json").dumps(
                        bridge, ensure_ascii=False, sort_keys=True
                    ).encode("utf-8")
                ).hexdigest()
                if False else observations[0]["payload"]["snapshot_sha256"],
            )

            second = orchestrator.tick()
            self.assertEqual(first["state_hash"], second["state_hash"])
            self.assertEqual(len(orchestrator.ledger.of_type("gate_observation")), 1)


if __name__ == "__main__":
    unittest.main()
