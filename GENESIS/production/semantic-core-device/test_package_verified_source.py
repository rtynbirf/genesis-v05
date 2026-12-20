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
            self.source, self.logs, self.out,
            source_commit="a" * 40,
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

    def test_deterministic_archive_for_same_source(self):
        first = self.build()["artifact"]["sha256"]
        second_out = self.root / "out-second"
        second = build_artifact(
            self.source, self.logs, second_out,
            source_commit="a" * 40, workflow_run_id="999999",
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


if __name__ == "__main__":
    unittest.main()
