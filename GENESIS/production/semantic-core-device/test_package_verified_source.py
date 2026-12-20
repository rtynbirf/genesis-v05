import json
import tempfile
import unittest
from pathlib import Path

from package_verified_source import TEST_LOG_NAMES, build_artifact, verify_artifact

SOURCE_FILES = (
    "README.md", "communicate.py", "runtime/device.py", "runtime/transport.py",
    "runtime/wire.py", "core/fidelity.py", "tests/test_v40.py",
    "docs/IMPLEMENTATION_STATUS.md", "extra/module.py",
)


class VerifiedSourcePackageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.source = self.root / "source"
        self.logs = self.root / "logs"
        self.out = self.root / "out"
        self.out.mkdir()
        self.trace_path = self.out / "two-process-e2e-trace.json"
        self.trace = {
            "schema": "genesis.semantic-core-device-two-process-e2e",
            "schema_version": "0.1.0",
            "verdict": "PASS",
            "source_commit": "a" * 40,
            "transport": "HTTP/1.1 loopback; TLS/authentication not claimed",
            "key_exchange": "temporary files shared only between test child processes; not production PKI",
            "processes": {"sender_pid": 111, "receiver_pid": 222, "distinct": True},
            "message_id": "message-001",
            "sender": {"status": "delivered", "e2ee": True, "wire_sha256": "b" * 64,
                       "wire_plaintext_absent": True, "journal_ok": True, "consent_audit_ok": True},
            "first_receipt": {"accepted": True, "duplicate": False},
            "duplicate_receipt": {"accepted": True, "duplicate": True},
            "receiver": {"message_id": "message-001", "inbox_count": 1,
                         "perceived_confirmed": True, "understood_confirmed": False,
                         "journal_ok": True, "consent_audit_ok": True},
            "checks": {"separate_processes": True, "understood_not_auto_promoted": True},
            "authority": {"source_mutated": False, "production_enabled": False,
                          "human_signoff": "NOT_GRANTED", "independent_validation": "NOT_RUN",
                          "release_authorized": False},
        }
        self.trace_path.write_text(json.dumps(self.trace), encoding="utf-8")
        for name in SOURCE_FILES:
            path = self.source / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("source:" + name + "\n", encoding="utf-8")
        self.logs.mkdir()
        for name in TEST_LOG_NAMES:
            (self.logs / name).write_text("PASS " + name + "\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def build(self):
        return build_artifact(
            self.source, self.logs, self.out, self.trace_path,
            source_commit="a" * 40,
            genesis_commit="c" * 40,
            workflow_run_id="123456",
            python_version="3.12.0",
            cryptography_version="45.0.7",
        )

    def test_build_and_verify_provenance_bound_bundle(self):
        manifest = self.build()
        self.assertTrue(verify_artifact(self.source, self.logs, self.out))
        self.assertEqual(manifest["verdict"], "TECHNICAL_PASS")
        self.assertFalse(manifest["authority"]["production_enabled"])
        self.assertEqual(manifest["authority"]["independent_validation"], "NOT_RUN")
        self.assertEqual(manifest["source"]["file_count"], len(SOURCE_FILES))
        self.assertEqual(manifest["producer"]["commit"], "c" * 40)
        self.assertEqual(manifest["execution"]["process_trace"]["message_id"], "message-001")

    def test_deterministic_archive_for_same_source(self):
        first = self.build()["artifact"]["sha256"]
        second_out = self.root / "out-second"
        second_out.mkdir()
        second_trace = second_out / "two-process-e2e-trace.json"
        second_trace.write_text(json.dumps(self.trace), encoding="utf-8")
        second = build_artifact(
            self.source, self.logs, second_out, second_trace,
            source_commit="a" * 40, genesis_commit="c" * 40, workflow_run_id="999999",
            python_version="3.12.0", cryptography_version="45.0.7",
        )["artifact"]["sha256"]
        self.assertEqual(first, second)

    def test_source_mutation_is_detected(self):
        self.build()
        (self.source / "runtime/device.py").write_text("tampered", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "source file set or content"):
            verify_artifact(self.source, self.logs, self.out)

    def test_log_mutation_is_detected(self):
        self.build()
        (self.logs / TEST_LOG_NAMES[0]).write_text("FAIL", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "test log evidence"):
            verify_artifact(self.source, self.logs, self.out)

    def test_archive_tampering_is_detected(self):
        self.build()
        path = self.out / "semantic-core-device-source.tar.gz"
        path.write_bytes(path.read_bytes() + b"tamper")
        with self.assertRaisesRegex(ValueError, "archive digest"):
            verify_artifact(self.source, self.logs, self.out)

    def test_production_authority_cannot_be_promoted(self):
        self.build()
        path = self.out / "evidence.json"
        data = json.loads(path.read_text())
        data["authority"]["production_enabled"] = True
        path.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "authority boundary"):
            verify_artifact(self.source, self.logs, self.out)

    def test_missing_required_source_is_blocked(self):
        (self.source / "tests/test_v40.py").unlink()
        with self.assertRaisesRegex(ValueError, "required source files missing"):
            self.build()

    def test_process_trace_tampering_is_detected(self):
        self.build()
        data = json.loads(self.trace_path.read_text())
        data["receiver"]["understood_confirmed"] = True
        self.trace_path.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "two-process trace digest"):
            verify_artifact(self.source, self.logs, self.out)

    def test_understood_promotion_is_rejected_before_packaging(self):
        data = dict(self.trace)
        data["receiver"] = dict(data["receiver"], understood_confirmed=True)
        self.trace_path.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "UNDERSTOOD was auto-promoted"):
            self.build()

    def test_limitations_cannot_be_removed(self):
        self.build()
        path = self.out / "evidence.json"
        data = json.loads(path.read_text())
        data["limitations"] = []
        path.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "limitations"):
            verify_artifact(self.source, self.logs, self.out)


if __name__ == "__main__":
    unittest.main()
