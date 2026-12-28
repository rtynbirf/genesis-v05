#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cross-version safety boundary: untrusted absence claims never dispatch runtime.

The Intent Envelope is transport-only. A self-declared producer label and an
unkeyed digest do not authenticate a witness. Until the existing trusted
identity verifier is integrated, UNKNOWN remains blocked and the adaptive
runtime is not invoked.
"""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import intent_envelope_v01 as envelope
from test_intent_envelope_v01 import base_payload


class EnvelopeRuntimeSpineIntegrationTests(unittest.TestCase):
    def test_unsigned_not_executed_claim_cannot_reach_runtime(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            journal = root / "dispatch.jsonl"
            runtime_journal = root / "runtime.jsonl"
            payload = base_payload()
            first = envelope.make_envelope(payload, attempt=1)
            self.assertEqual(envelope.dispatch_durable(journal, first)["action"], "DISPATCHED")

            [unknown] = envelope.recover(journal, now_utc="2030-01-01T12:00:00Z")
            self.assertEqual(unknown["action"], "BLOCK_REDISPATCH")

            declaration = envelope.make_not_executed_evidence(
                payload, evidence_id="UNTRUSTED-WITNESS", producer="claimed-independent-probe",
                method="registry_scan", observed="no artifact",
                checked_at_utc="2030-01-01T12:01:00Z")
            [decision] = envelope.recover(
                journal, now_utc="2030-01-01T12:02:00Z", evidence=[declaration])
            self.assertEqual(decision["action"], "BLOCK_REDISPATCH")
            self.assertEqual(decision["unverified_evidence_id"], "UNTRUSTED-WITNESS")

            self.assertFalse(runtime_journal.exists())
            self.assertFalse((root / "release" / "final.mp4").exists())
            retry = envelope.make_envelope(payload, attempt=2)
            self.assertEqual(envelope.dispatch_durable(journal, retry)["action"], "DEDUP")


if __name__ == "__main__":
    unittest.main()
