#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for trusted evaluator attestation envelopes."""
import unittest

from evaluator_attestation_v01 import (
    AttestationError, sign_attestation, verify_attestation,
)


class EvaluatorAttestationTests(unittest.TestCase):
    def setUp(self):
        self.key = b"test-only-secret-key-material-32-bytes-minimum"
        self.keys = {"qa-prod-v1": self.key}
        self.kwargs = {
            "evaluator_id": "independent-visual-qa",
            "evaluator_version": "v1",
            "artifact_sha256": "a" * 64,
            "evidence_sha256": ["b" * 64, "c" * 64],
        }
        self.attestation = sign_attestation(
            key_id="qa-prod-v1", key=self.key, **self.kwargs
        )

    def test_valid_attestation_binds_evaluator_master_and_evidence(self):
        self.assertTrue(verify_attestation(
            self.attestation, trusted_keys=self.keys, **{
                "expected_evaluator_id": self.kwargs["evaluator_id"],
                "expected_evaluator_version": self.kwargs["evaluator_version"],
                "expected_artifact_sha256": self.kwargs["artifact_sha256"],
                "expected_evidence_sha256": self.kwargs["evidence_sha256"],
            }
        ))

    def test_tampered_signature_is_rejected(self):
        forged = dict(self.attestation)
        forged["signature"] = "0" * 64
        with self.assertRaisesRegex(AttestationError, "signature verification failed"):
            verify_attestation(
                forged, trusted_keys=self.keys,
                expected_evaluator_id=self.kwargs["evaluator_id"],
                expected_evaluator_version=self.kwargs["evaluator_version"],
                expected_artifact_sha256=self.kwargs["artifact_sha256"],
                expected_evidence_sha256=self.kwargs["evidence_sha256"],
            )

    def test_attestation_cannot_be_replayed_for_another_master(self):
        with self.assertRaisesRegex(AttestationError, "does not bind"):
            verify_attestation(
                self.attestation, trusted_keys=self.keys,
                expected_evaluator_id=self.kwargs["evaluator_id"],
                expected_evaluator_version=self.kwargs["evaluator_version"],
                expected_artifact_sha256="d" * 64,
                expected_evidence_sha256=self.kwargs["evidence_sha256"],
            )

    def test_unknown_key_id_is_rejected(self):
        with self.assertRaisesRegex(AttestationError, "not trusted"):
            verify_attestation(
                self.attestation, trusted_keys={},
                expected_evaluator_id=self.kwargs["evaluator_id"],
                expected_evaluator_version=self.kwargs["evaluator_version"],
                expected_artifact_sha256=self.kwargs["artifact_sha256"],
                expected_evidence_sha256=self.kwargs["evidence_sha256"],
            )

    def test_short_keys_are_rejected(self):
        with self.assertRaisesRegex(AttestationError, "at least 32 bytes"):
            sign_attestation(
                key_id="qa-prod-v1", key=b"short", **self.kwargs
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
