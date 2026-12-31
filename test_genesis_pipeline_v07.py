#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""End-to-end tests for the manifest-driven GENESIS release orchestrator."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

from genesis_pipeline_v07 import run_pipeline
from media_adapters_v07 import BinaryArtifactStore
from multidimensional_quality_v01 import QualityEvidenceWorker, register_quality_evidence_worker


def executable(path: Path, source: str) -> str:
    path.write_text("#!" + sys.executable + "\n" + source + "\n", encoding="utf-8")
    path.chmod(0o755)
    return str(path)


class GenesisPipelineTests(unittest.TestCase):
    def manifest(self, root: Path, *, audio=True):
        ffprobe_payload = {
            "streams": [{"codec_type": "video", "width": 1280, "height": 720}]
                       + ([{"codec_type": "audio"}] if audio else []),
            "format": {"duration": "8.0"},
        }
        ffprobe = executable(
            root / "ffprobe",
            "import json; print(" + repr(json.dumps(ffprobe_payload)) + ")",
        )
        return {
            "intent": {
                "intent_id": "fixture-film",
                "objective": "Produce a structurally verified short film",
                "required_outputs": ["media_qa"],
                "constraints": {
                    "initial_artifacts": ["prompt"],
                    "max_parallel": 3,
                },
                "acceptance_criteria": {
                    "media_qa": {"type": "object", "required_keys": ["status", "artifact_id"]}
                },
            },
            "processes": [
                {"process_id": "image", "requires": ["prompt"],
                 "produces": ["image"], "capability": "media.image.generate"},
                {"process_id": "render", "requires": ["image"],
                 "produces": ["video"], "capability": "media.video.render"},
                {"process_id": "qa", "requires": ["video"],
                 "produces": ["media_qa"], "capability": "media.qa.structural"},
            ],
            "initial_artifacts": {
                "prompt": {"prompt": "A test animation", "filename": "frame.png", "size": "1280x720"}
            },
            "providers": {
                "image_command": [
                    sys.executable, "-c",
                    "from pathlib import Path; import sys; Path(sys.argv[1]).write_bytes(b'frame')",
                    "{output}",
                ],
                "video_command": [
                    sys.executable, "-c",
                    "from pathlib import Path; import sys; "
                    "Path(sys.argv[1]).write_bytes(Path(sys.argv[2]).read_bytes()+b'-video')",
                    "{output}", "{input}",
                ],
                "ffprobe": ffprobe,
                "require_video": True,
                "require_audio": True,
                "min_duration": 1.0,
            },
            "paths": {
                "binary_store": str(root / "binary"),
                "runtime_state": str(root / "runtime"),
                "journal": str(root / "events.jsonl"),
                "release_dir": str(root / "release"),
            },
        }

    def test_intent_to_release_is_one_reproducible_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = run_pipeline(self.manifest(root))
            self.assertEqual(result["status"], "RELEASE_CANDIDATE")
            self.assertEqual(result["release"]["independent_qa"]["status"], "PASS")
            self.assertEqual(
                result["release"]["task_statuses"],
                {"image": "ACCEPTED", "qa": "ACCEPTED", "render": "ACCEPTED"},
            )
            video = Path(result["video_path"])
            self.assertTrue(video.is_file())
            self.assertEqual(video.read_bytes(), b"frame-video")
            release = json.loads(Path(result["release_path"]).read_text(encoding="utf-8"))
            self.assertEqual(release["video"]["sha256"], result["release"]["video"]["sha256"])
            events = Path(root / "events.jsonl").read_text(encoding="utf-8")
            self.assertIn("RUN_STARTED", events)
            self.assertIn("RUN_FINISHED", events)

    def test_independent_qa_failure_never_publishes_release(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = run_pipeline(self.manifest(root, audio=False))
            self.assertEqual(result["status"], "REJECTED")
            self.assertEqual(result["stage"], "independent_qa")
            self.assertFalse((root / "release" / "release.json").exists())
            self.assertFalse((root / "release" / "final.mp4").exists())

    def test_missing_provider_capability_blocks_before_runtime(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = self.manifest(root)
            manifest["providers"].pop("video_command")
            result = run_pipeline(manifest)
            self.assertEqual(result["status"], "BLOCKED")
            self.assertEqual(result["stage"], "planning")

    def test_qa_pass_for_different_artifact_never_publishes_release(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = run_pipeline(
                self.manifest(root),
                worker_overrides={
                    "media.qa.structural": (
                        lambda inputs: {"media_qa": {
                            "status": "PASS",
                            "artifact_id": "unrelated-artifact",
                        }},
                        "forged-qa-fixture-v1",
                    )
                },
            )
            self.assertEqual(result["status"], "REJECTED")
            self.assertEqual(result["stage"], "independent_qa")
            self.assertIn("does not attest", result["reason"])
            self.assertEqual(result["qa"]["artifact_id"], "unrelated-artifact")
            self.assertFalse((root / "release" / "release.json").exists())
            self.assertFalse((root / "release" / "final.mp4").exists())
            self.assertTrue((root / "release" / "run_manifest.json").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)


class QualityEvidenceRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.store = BinaryArtifactStore(self.root / "store")
        source = self.root / "master.mp4"
        source.write_bytes(b"immutable-master")
        self.descriptor = self.store.put_file(
            source, artifact_type="video", producer="genesis-renderer"
        )
        self.worker = QualityEvidenceWorker(self.store)
        evidence_identity = self.root / "identity-evidence.json"
        evidence_identity.write_text('{"frames":[1,2,3]}', encoding="utf-8")
        evidence_motion = self.root / "motion-evidence.json"
        evidence_motion.write_text('{"scores":[0.8,0.9]}', encoding="utf-8")
        self.identity_evidence = self.store.put_file(
            evidence_identity, artifact_type="qa-evidence",
            producer="independent-visual-qa"
        )
        self.motion_evidence = self.store.put_file(
            evidence_motion, artifact_type="qa-evidence",
            producer="independent-visual-qa"
        )
        self.inputs = {
            "artifact": self.descriptor,
            "evaluator_id": "independent-visual-qa",
            "evaluator_version": "v1",
            "policy": {"identity": 0.8, "motion": 0.7},
            "measurements": [
                {"dimension": "identity", "score": 0.9, "evidence": self.identity_evidence,
                 "method": "reference-consistency", "sample_count": 8},
                {"dimension": "motion", "score": 0.8, "evidence": self.motion_evidence,
                 "method": "temporal-coherence", "sample_count": 12},
            ],
        }

    def tearDown(self):
        self.tmp.cleanup()

    def test_worker_verifies_stored_master_and_returns_independent_verdict(self):
        result = self.worker(self.inputs)["quality_evidence"]
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["artifact_sha256"], self.descriptor["sha256"])
        self.assertEqual(result["producer_id"], "genesis-renderer")
        self.assertEqual(result["dimensions"]["identity"]["evidence_sha256"], self.identity_evidence["sha256"])
        self.assertEqual(result["dimensions"]["motion"]["evidence_sha256"], self.motion_evidence["sha256"])
        self.assertEqual(result["evaluator"]["id"], "independent-visual-qa")
        self.assertEqual(result["evaluator_identity_assurance"], "DECLARED_NOT_CRYPTOGRAPHICALLY_ATTESTED")
        self.assertEqual(result["evidence_provenance_assurance"], "DESCRIPTOR_CLAIM_CONTENT_INTEGRITY_VERIFIED")
        from multidimensional_quality_v01 import canonical_digest
        claimed = result["report_sha256"]
        unsigned = dict(result)
        unsigned.pop("report_sha256")
        self.assertEqual(claimed, canonical_digest(unsigned))

    def test_worker_does_not_pass_when_dimension_is_missing(self):
        self.inputs["measurements"] = self.inputs["measurements"][:1]
        result = self.worker(self.inputs)["quality_evidence"]
        self.assertEqual(result["status"], "UNKNOWN")
        self.assertEqual(result["missing_dimensions"], ["motion"])

    def test_worker_rejects_generator_self_evaluation(self):
        self.inputs["evaluator_id"] = "genesis-renderer"
        with self.assertRaisesRegex(ValueError, "independent"):
            self.worker(self.inputs)

    def test_worker_rejects_tampered_content_addressed_master(self):
        stored = self.store.root / self.descriptor["uri"]
        stored.write_bytes(b"tampered-master")
        with self.assertRaises(ValueError):
            self.worker(self.inputs)

    def test_worker_rejects_tampered_evidence_artifact(self):
        stored = self.store.root / self.identity_evidence["uri"]
        stored.write_bytes(b"tampered-evidence")
        with self.assertRaisesRegex(ValueError, "evidence failed content verification"):
            self.worker(self.inputs)

    def test_worker_rejects_evidence_not_produced_by_evaluator(self):
        self.inputs["measurements"][0]["evidence"] = dict(self.identity_evidence)
        self.inputs["measurements"][0]["evidence"]["producer"] = "untrusted-producer"
        with self.assertRaisesRegex(ValueError, "producer claim must match evaluator_id"):
            self.worker(self.inputs)

    def test_worker_requires_trusted_attestation_when_keys_are_configured(self):
        from evaluator_attestation_v01 import sign_attestation
        key = b"deployment-test-key-material-at-least-32-bytes"
        evidence_hashes = [
            self.identity_evidence["sha256"], self.motion_evidence["sha256"]
        ]
        attestation = sign_attestation(
            key_id="qa-key-v1", key=key,
            evaluator_id="independent-visual-qa", evaluator_version="v1",
            artifact_sha256=self.descriptor["sha256"],
            evidence_sha256=evidence_hashes,
        )
        trusted_worker = QualityEvidenceWorker(
            self.store, trusted_evaluator_keys={"qa-key-v1": key}
        )
        trusted_inputs = dict(self.inputs, evaluator_attestation=attestation)
        result = trusted_worker(trusted_inputs)["quality_evidence"]
        self.assertEqual(
            result["evaluator_identity_assurance"],
            "HMAC_SHA256_TRUSTED_KEY_VERIFIED",
        )
        self.assertEqual(
            result["evidence_provenance_assurance"],
            "HMAC_SHA256_TRUSTED_KEY_VERIFIED",
        )

    def test_worker_rejects_missing_attestation_when_keys_are_configured(self):
        key = b"deployment-test-key-material-at-least-32-bytes"
        trusted_worker = QualityEvidenceWorker(
            self.store, trusted_evaluator_keys={"qa-key-v1": key}
        )
        with self.assertRaisesRegex(ValueError, "attestation"):
            trusted_worker(self.inputs)

    def test_runtime_registry_exposes_preference_quality_capability(self):
        class Registry:
            def __init__(self):
                self.items = {}
            def register(self, capability, worker, version="1"):
                self.items[capability] = (worker, version)
        registry = Registry()
        version = register_quality_evidence_worker(registry, self.store)
        self.assertEqual(version, "multidimensional-preference-v1")
        self.assertIn("media.qa.preference", registry.items)
        self.assertEqual(registry.items["media.qa.preference"][1], version)
