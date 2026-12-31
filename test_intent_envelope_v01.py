#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for GENESIS Intent Envelope v1: durable dispatch, dedupe and crash-window recovery.

The integration test reproduces the real crash window: a child process makes
DISPATCH_INTENT durable and is then hard-killed (os._exit) BEFORE recording
STARTED.  Recovery must report UNKNOWN_WINDOW and must not allow re-dispatch
without independent NOT_EXECUTED evidence.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import intent_envelope_v01 as ie

_ROOT = Path(ie.__file__).resolve().parent


def base_payload():
    ac = ie._load_asset_contract()
    return ac.make_asset(
        asset_id="A-1", asset_type="story", intent_ref="INTENT-001",
        producer={"name": "worker-x", "version": "1.2"},
        content={"beats": ["setup", "turn", "resolution"]},
        inputs=["charter"], dependencies=["charter"],
        creative_requirements=["tone: warm"],
        evidence=[{"evidence_id": "E-1", "kind": "file", "sha256": "a" * 64, "reference": "story.json"}],
    )


_CHILD_SCRIPT = """
import json, os, sys
sys.path.insert(0, sys.argv[3])
import intent_envelope_v01 as env
payload = json.loads(sys.argv[2])
e = env.make_envelope(payload, executor={"pid": str(os.getpid()), "worker": "child-worker", "host": "test-host"})
res = env.dispatch_durable(sys.argv[1], e)
assert res["action"] == "DISPATCHED", res
# hard death inside the crash window: DISPATCH_INTENT is durable, STARTED is not
os._exit(137)
"""


class EnvelopeUnitTests(unittest.TestCase):
    def setUp(self):
        self.payload = base_payload()

    def test_envelope_import_is_transport_only(self):
        script = (
            "import sys; import intent_envelope_v01; "
            "forbidden={'intent_runtime_v08','runtime_v06','planner_v06','distributed_v09'}; "
            "loaded=forbidden.intersection(sys.modules); "
            "assert not loaded, f'envelope imported execution authority: {sorted(loaded)}'"
        )
        result = subprocess.run(
            [sys.executable, "-c", script],
            cwd=str(_ROOT),
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_valid_envelope_passes(self):
        e = ie.make_envelope(self.payload)
        self.assertEqual(e["schema_version"], "1.0")
        self.assertEqual(e["dispatch"]["status"], "DISPATCH_INTENT")
        self.assertEqual(len(e["idempotency_key"]), 64)
        self.assertTrue(e["envelope_id"].startswith("ENV-"))

    def test_idempotency_key_stable_across_envelopes(self):
        self.assertEqual(
            ie.make_envelope(self.payload)["idempotency_key"],
            ie.make_envelope(self.payload)["idempotency_key"],
        )

    def test_idempotency_key_sensitive_to_params_and_inputs(self):
        p2 = json.loads(json.dumps(self.payload))
        p2["producer"]["params"] = {"seed": 7}
        p2["content_digest"] = ie.compute_digest(p2["content"])
        self.assertNotEqual(ie.idempotency_key(self.payload), ie.idempotency_key(p2))
        p3 = json.loads(json.dumps(self.payload))
        p3["inputs"] = ["charter", "bible"]
        self.assertNotEqual(ie.idempotency_key(self.payload), ie.idempotency_key(p3))

    def test_tampered_key_rejected(self):
        e = ie.make_envelope(self.payload)
        e["idempotency_key"] = "0" * 64
        with self.assertRaises(ValueError):
            ie.validate_envelope(e)

    def test_unknown_field_rejected(self):
        e = ie.make_envelope(self.payload)
        e["extra_field"] = 1
        with self.assertRaises(ValueError):
            ie.validate_envelope(e)

    def test_invalid_payload_rejected(self):
        bad = dict(self.payload)
        del bad["content_digest"]
        with self.assertRaises(ValueError):
            ie.make_envelope(bad)

    def test_lifecycle_transitions(self):
        e = ie.make_envelope(self.payload)
        with self.assertRaises(ValueError):
            ie.mark_finished(e, "SUCCEEDED")  # DISPATCH_INTENT -> SUCCEEDED forbidden
        ie.mark_started(e, now_utc="2030-01-01T10:00:00Z", lease_seconds=600)
        self.assertEqual(e["dispatch"]["status"], "STARTED")
        self.assertEqual(e["dispatch"]["lease_deadline_utc"], "2030-01-01T10:10:00Z")
        with self.assertRaises(ValueError):
            ie.mark_started(e)  # double START forbidden
        ie.mark_finished(e, "SUCCEEDED", now_utc="2030-01-01T10:05:00Z")
        self.assertEqual(e["dispatch"]["status"], "SUCCEEDED")
        with self.assertRaises(ValueError):
            ie.mark_started(e)  # terminal state


class JournalTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.journal = os.path.join(self.tmp.name, "dispatch.jsonl")
        self.payload = base_payload()
        self.addCleanup(self.tmp.cleanup)

    def test_append_load_roundtrip(self):
        e = ie.make_envelope(self.payload)
        ie.dispatch_durable(self.journal, e)
        ie.started_durable(self.journal, e)
        ie.finished_durable(self.journal, e, "SUCCEEDED")
        events, torn = ie.load_events(self.journal)
        self.assertFalse(torn)
        self.assertEqual([ev["event"] for ev in events], ["DISPATCH_INTENT", "STARTED", "FINISHED"])
        self.assertEqual(events[-1]["outcome"], "SUCCEEDED")

    def test_torn_tail_dropped(self):
        e = ie.make_envelope(self.payload)
        ie.dispatch_durable(self.journal, e)
        with open(self.journal, "ab") as f:  # hard-kill style torn tail, no fsync
            f.write(b'{"event": "START"')
        events, torn = ie.load_events(self.journal)
        self.assertTrue(torn)
        self.assertEqual(len(events), 1)

    def test_dispatch_refuses_to_append_after_torn_tail(self):
        e = ie.make_envelope(self.payload)
        ie.dispatch_durable(self.journal, e)
        with open(self.journal, "ab") as f:
            f.write(b'{"event": "START"')
        before = Path(self.journal).read_bytes()
        p2 = json.loads(json.dumps(self.payload))
        p2["producer"]["params"] = {"different_operation": True}
        p2["content_digest"] = ie.compute_digest(p2["content"])
        with self.assertRaisesRegex(ValueError, "incomplete torn tail"):
            ie.dispatch_durable(self.journal, ie.make_envelope(p2, attempt=2))
        self.assertEqual(Path(self.journal).read_bytes(), before)
        events, torn = ie.load_events(self.journal)
        self.assertTrue(torn)
        self.assertEqual(len(events), 1)

    def test_complete_record_without_newline_is_terminated_before_append(self):
        e1 = ie.make_envelope(self.payload)
        ie.dispatch_durable(self.journal, e1)
        raw = Path(self.journal).read_bytes()
        Path(self.journal).write_bytes(raw.rstrip(b"\n"))
        p2 = json.loads(json.dumps(self.payload))
        p2["producer"]["params"] = {"attempt": 2}
        p2["content_digest"] = ie.compute_digest(p2["content"])
        e2 = ie.make_envelope(p2)
        self.assertEqual(ie.dispatch_durable(self.journal, e2)["action"], "DISPATCHED")
        events, torn = ie.load_events(self.journal)
        self.assertFalse(torn)
        self.assertEqual(len(events), 2)

    def test_invalid_json_object_tail_is_not_accepted_before_append(self):
        ie.dispatch_durable(self.journal, ie.make_envelope(self.payload))
        raw = Path(self.journal).read_bytes()
        Path(self.journal).write_bytes(raw + b'{"event":"NOT_A_GENESIS_EVENT"}')
        before = Path(self.journal).read_bytes()
        with self.assertRaisesRegex(ValueError, "invalid unterminated record"):
            ie.append_event(self.journal, {"event": "STARTED", "envelope_id": "ENV-X"})
        self.assertEqual(Path(self.journal).read_bytes(), before)

    def test_lifecycle_and_recovery_block_on_torn_tail_even_when_prefix_is_terminal(self):
        started_env = ie.make_envelope(self.payload)
        ie.dispatch_durable(self.journal, started_env)
        ie.started_durable(self.journal, started_env)
        ie.finished_durable(self.journal, started_env, "SUCCEEDED")
        with open(self.journal, "ab") as f:
            f.write(b'{"event":"FIN')
        before = Path(self.journal).read_bytes()
        with self.assertRaisesRegex(ValueError, "lifecycle operations are blocked"):
            ie.dispatch_durable(self.journal, ie.make_envelope(self.payload))
        with self.assertRaisesRegex(ValueError, "lifecycle operations are blocked"):
            ie.recover(self.journal, now_utc="2026-01-01T00:01:00Z")
        self.assertEqual(Path(self.journal).read_bytes(), before)

    def test_midfile_corruption_is_hard_error(self):
        ie.dispatch_durable(self.journal, ie.make_envelope(self.payload))
        raw = Path(self.journal).read_bytes()
        corrupt = raw + b"not-json-at-all\n" + raw
        Path(self.journal).write_bytes(corrupt)
        with self.assertRaises(ValueError):
            ie.load_events(self.journal)

    def test_semantically_forged_success_without_dispatch_is_rejected(self):
        event = {
            "event": "FINISHED", "idempotency_key": "k", "envelope_id": "env",
            "attempt": 1, "at_utc": "2026-01-01T00:00:00Z", "outcome": "SUCCEEDED",
        }
        Path(self.journal).write_bytes(ie.canonical_bytes(event) + b"\n")
        with self.assertRaisesRegex(ValueError, "no preceding DISPATCH_INTENT"):
            ie.recover(self.journal, now_utc="2026-01-01T00:01:00Z")

    def test_semantically_forged_started_without_dispatch_is_rejected(self):
        event = {
            "event": "STARTED", "idempotency_key": "k", "envelope_id": "env",
            "attempt": 1, "at_utc": "2026-01-01T00:00:00Z",
            "lease_deadline_utc": "2026-01-01T00:10:00Z",
        }
        Path(self.journal).write_bytes(ie.canonical_bytes(event) + b"\n")
        with self.assertRaisesRegex(ValueError, "no preceding DISPATCH_INTENT"):
            ie.dispatch_durable(self.journal, ie.make_envelope(self.payload))

    def test_lifecycle_cannot_change_idempotency_key_or_attempt(self):
        env = ie.make_envelope(self.payload)
        ie.dispatch_durable(self.journal, env)
        forged = dict(env)
        forged["attempt"] = 2
        with self.assertRaisesRegex(ValueError, "envelope identity differs"):
            ie.started_durable(self.journal, forged)

    def test_duplicate_dispatch_intent_for_same_envelope_is_rejected(self):
        env = ie.make_envelope(self.payload)
        ie.dispatch_durable(self.journal, env)
        event = {
            "event": "DISPATCH_INTENT", "idempotency_key": env["idempotency_key"],
            "envelope_id": env["envelope_id"], "attempt": env["attempt"],
            "at_utc": "2026-01-01T00:00:00Z", "intent_ref": env["payload"]["intent_ref"],
            "payload_digest": env["payload"]["content_digest"],
            "payload_producer": env["payload"]["producer"]["name"],
            "executor": env["dispatch"]["executor"],
        }
        with open(self.journal, "ab") as f:
            f.write(ie.canonical_bytes(event) + b"\n")
        with self.assertRaisesRegex(ValueError, "duplicate DISPATCH_INTENT"):
            ie.recover(self.journal, now_utc="2026-01-01T00:01:00Z")

    def test_terminal_success_is_not_accepted_after_dispatch_without_start(self):
        env = ie.make_envelope(self.payload)
        ie.dispatch_durable(self.journal, env)
        event = {
            "event": "FINISHED", "idempotency_key": env["idempotency_key"],
            "envelope_id": env["envelope_id"], "attempt": env["attempt"],
            "at_utc": "2026-01-01T00:00:00Z", "outcome": "SUCCEEDED",
        }
        with open(self.journal, "ab") as f:
            f.write(ie.canonical_bytes(event) + b"\n")
        with self.assertRaisesRegex(ValueError, "FINISHED is invalid"):
            ie.recover(self.journal, now_utc="2026-01-01T00:01:00Z")

    def test_retry_attempt_must_increment_after_known_failure(self):
        env = ie.make_envelope(self.payload)
        ie.dispatch_durable(self.journal, env)
        ie.started_durable(self.journal, env)
        ie.finished_durable(self.journal, env, "FAILED")
        skipped = ie.make_envelope(self.payload, attempt=3)
        with self.assertRaisesRegex(ValueError, "attempt must increment exactly once"):
            ie.dispatch_durable(self.journal, skipped)
        retry = ie.make_envelope(self.payload, attempt=2)
        self.assertEqual(ie.dispatch_durable(self.journal, retry)["action"], "DISPATCHED")

    def test_cancelled_operation_cannot_be_directly_redispatched(self):
        env = ie.make_envelope(self.payload)
        ie.dispatch_durable(self.journal, env)
        event = {
            "event": "CANCELLED", "idempotency_key": env["idempotency_key"],
            "envelope_id": env["envelope_id"], "attempt": env["attempt"],
            "at_utc": "2026-01-01T00:00:00Z",
        }
        with open(self.journal, "ab") as f:
            f.write(ie.canonical_bytes(event) + b"\n")
        retry = ie.make_envelope(self.payload, attempt=2)
        self.assertEqual(
            ie.dispatch_durable(self.journal, retry)["action"], "BLOCK_REDISPATCH"
        )


    def test_concurrent_dispatch_is_serialized_across_processes(self):
        payload_json = json.dumps(self.payload)
        child = (
            "import json,sys; "
            "from pathlib import Path; "
            "import intent_envelope_v01 as ie; "
            "p=json.loads(sys.argv[2]); "
            "e=ie.make_envelope(p); "
            "print(ie.dispatch_durable(sys.argv[1],e)['action'])"
        )
        processes = [
            subprocess.Popen(
                [sys.executable, "-c", child, str(self.journal), payload_json],
                cwd=str(_ROOT),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            for _ in range(8)
        ]
        results = []
        for process in processes:
            stdout, stderr = process.communicate(timeout=15)
            self.assertEqual(process.returncode, 0, stderr)
            results.append(stdout.strip())

        self.assertEqual(results.count("DISPATCHED"), 1)
        self.assertEqual(results.count("DEDUP"), 7)
        events, _ = ie.load_events(self.journal)
        intents = [event for event in events if event["event"] == "DISPATCH_INTENT"]
        self.assertEqual(len(intents), 1)
        self.assertFalse(Path(str(self.journal) + ".lock").exists())

    def test_dispatch_dedup_no_double_execution(self):
        e1 = ie.make_envelope(self.payload)
        e2 = ie.make_envelope(self.payload)  # different envelope_id, same logical operation
        self.assertEqual(ie.dispatch_durable(self.journal, e1)["action"], "DISPATCHED")
        res = ie.dispatch_durable(self.journal, e2)
        self.assertEqual(res["action"], "DEDUP")
        events, _ = ie.load_events(self.journal)
        intents = [ev for ev in events if ev["event"] == "DISPATCH_INTENT"]
        self.assertEqual(len(intents), 1)
        self.assertEqual(intents[0]["intent_ref"], self.payload["intent_ref"])

    def test_noop_after_success(self):
        e = ie.make_envelope(self.payload)
        ie.dispatch_durable(self.journal, e)
        ie.started_durable(self.journal, e)
        ie.finished_durable(self.journal, e, "SUCCEEDED")
        e2 = ie.make_envelope(self.payload, attempt=2)
        self.assertEqual(ie.dispatch_durable(self.journal, e2)["action"], "NOOP_ALREADY_SUCCEEDED")

    def test_started_requires_durable_intent(self):
        e = ie.make_envelope(self.payload)
        with self.assertRaises(ValueError):
            ie.started_durable(self.journal, e)
        ie.dispatch_durable(self.journal, e)
        ie.started_durable(self.journal, e)
        with self.assertRaises(ValueError):  # double STARTED in journal
            ie.started_durable(self.journal, e)

    def test_finished_requires_durable_started(self):
        e = ie.make_envelope(self.payload)
        ie.dispatch_durable(self.journal, e)
        with self.assertRaises(ValueError):
            ie.finished_durable(self.journal, e, "SUCCEEDED")


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.journal = os.path.join(self.tmp.name, "dispatch.jsonl")
        self.payload = base_payload()
        self.addCleanup(self.tmp.cleanup)

    def _dispatch_only(self):
        e = ie.make_envelope(self.payload)
        ie.dispatch_durable(self.journal, e)
        return e

    def _dispatch_started(self, lease_seconds=600, start="2030-01-01T10:00:00Z"):
        e = ie.make_envelope(self.payload)
        ie.dispatch_durable(self.journal, e)
        # deterministic clock: lease deadline = start + lease_seconds
        ie.started_durable(self.journal, e, lease_seconds=lease_seconds, now_utc=start)
        return e

    def test_crash_before_start_blocks(self):
        self._dispatch_only()
        [d] = ie.recover(self.journal, now_utc="2030-01-01T11:00:00Z")
        self.assertEqual(d["state"], "UNKNOWN_WINDOW")
        self.assertEqual(d["action"], "BLOCK_REDISPATCH")

    def test_live_lease_blocks_even_with_evidence(self):
        self._dispatch_started()
        ev = ie.make_not_executed_evidence(
            self.payload, evidence_id="EV-1", producer="qa-probe",
            method="registry_scan", observed="no artifact produced", checked_at_utc="2030-01-01T10:01:00Z")
        [d] = ie.recover(self.journal, now_utc="2030-01-01T10:01:00Z", evidence=[ev])
        self.assertEqual(d["state"], "IN_FLIGHT")
        self.assertEqual(d["action"], "BLOCK_REDISPATCH")

    def test_expired_lease_is_unknown_window_and_blocks_without_evidence(self):
        self._dispatch_started()
        [d] = ie.recover(self.journal, now_utc="2030-01-01T11:00:00Z")
        self.assertEqual(d["state"], "UNKNOWN_WINDOW")
        self.assertEqual(d["action"], "BLOCK_REDISPATCH")

    def test_unsigned_evidence_never_authorizes_redispatch(self):
        self._dispatch_started()
        ev = ie.make_not_executed_evidence(
            self.payload, evidence_id="EV-1", producer="qa-probe",
            method="registry_scan", observed="no artifact produced", checked_at_utc="2030-01-01T10:11:00Z")
        [decision] = ie.recover(self.journal, now_utc="2030-01-01T11:00:00Z", evidence=[ev])
        self.assertEqual(decision["action"], "BLOCK_REDISPATCH")
        self.assertEqual(decision["unverified_evidence_id"], "EV-1")
        self.assertIn("unsigned; a signed-evidence/1 document is required", decision["reason"])
        events, _ = ie.load_events(self.journal)
        self.assertFalse(any(x["event"] in {"NOT_EXECUTED_EVIDENCE", "UNKNOWN_MARKED"} for x in events))

    def test_unsigned_recovery_declaration_is_not_persisted_as_verified_evidence(self):
        self._dispatch_started()
        ev = ie.make_not_executed_evidence(
            self.payload, evidence_id="EV-TAMPER", producer="qa-probe",
            method="registry_scan", observed="no artifact produced", checked_at_utc="2030-01-01T10:11:00Z")
        [decision] = ie.recover(self.journal, now_utc="2030-01-01T11:00:00Z", evidence=[ev])
        self.assertEqual(decision["action"], "BLOCK_REDISPATCH")
        events, _ = ie.load_events(self.journal)
        self.assertFalse(any(item["event"] == "NOT_EXECUTED_EVIDENCE" for item in events))

    def test_pre_dispatch_evidence_cannot_authorize_redispatch(self):
        self._dispatch_only()
        ev = ie.make_not_executed_evidence(
            self.payload, evidence_id="EV-PRE-DISPATCH", producer="qa-probe",
            method="registry_scan", observed="no artifact",
            checked_at_utc="2020-01-01T00:00:00Z")
        [decision] = ie.recover(
            self.journal, now_utc="2030-01-01T11:00:00Z", evidence=[ev])
        self.assertEqual(decision["action"], "BLOCK_REDISPATCH")
        events, _ = ie.load_events(self.journal)
        self.assertFalse(any(x["event"] == "NOT_EXECUTED_EVIDENCE" for x in events))

    def test_evidence_before_lease_expiry_cannot_authorize_redispatch(self):
        self._dispatch_started()
        ev = ie.make_not_executed_evidence(
            self.payload, evidence_id="EV-PRE-LEASE", producer="qa-probe",
            method="registry_scan", observed="no artifact",
            checked_at_utc="2030-01-01T10:05:00Z")
        [decision] = ie.recover(
            self.journal, now_utc="2030-01-01T11:00:00Z", evidence=[ev])
        self.assertEqual(decision["action"], "BLOCK_REDISPATCH")

    def test_future_dated_evidence_cannot_authorize_redispatch(self):
        self._dispatch_started()
        ev = ie.make_not_executed_evidence(
            self.payload, evidence_id="EV-FUTURE", producer="qa-probe",
            method="registry_scan", observed="no artifact",
            checked_at_utc="2030-01-01T11:01:00Z")
        [decision] = ie.recover(
            self.journal, now_utc="2030-01-01T11:00:00Z", evidence=[ev])
        self.assertEqual(decision["action"], "BLOCK_REDISPATCH")

    def test_failed_outcome_allows_redispatch(self):
        e = ie.make_envelope(self.payload)
        ie.dispatch_durable(self.journal, e)
        ie.started_durable(self.journal, e)
        ie.finished_durable(self.journal, e, "FAILED")
        [d] = ie.recover(self.journal)
        self.assertEqual(d["state"], "FAILED")
        self.assertEqual(d["action"], "ALLOW_REDISPATCH")

    def test_succeeded_is_noop(self):
        e = ie.make_envelope(self.payload)
        ie.dispatch_durable(self.journal, e)
        ie.started_durable(self.journal, e)
        ie.finished_durable(self.journal, e, "SUCCEEDED")
        [d] = ie.recover(self.journal)
        self.assertEqual(d["action"], "NOOP")

    def test_non_independent_evidence_rejected(self):
        self._dispatch_started()
        ev = ie.make_not_executed_evidence(
            self.payload, evidence_id="EV-SELF", producer="qa-probe",
            method="self_check", observed="trust me", checked_at_utc="2030-01-01T10:11:00Z")
        ev["producer"] = "worker-x"  # forged: same as payload producer (constructor refuses this)
        [d] = ie.recover(self.journal, now_utc="2030-01-01T11:00:00Z", evidence=[ev])
        self.assertEqual(d["action"], "BLOCK_REDISPATCH")

    def test_tampered_evidence_rejected(self):
        self._dispatch_started()
        ev = ie.make_not_executed_evidence(
            self.payload, evidence_id="EV-1", producer="qa-probe",
            method="registry_scan", observed="no artifact produced", checked_at_utc="2030-01-01T10:11:00Z")
        ev["probe"]["observed"] = "actually the artifact exists"  # digest no longer matches
        [d] = ie.recover(self.journal, now_utc="2030-01-01T11:00:00Z", evidence=[ev])
        self.assertEqual(d["action"], "BLOCK_REDISPATCH")

    def test_legacy_unsigned_unknown_mark_does_not_authorize_retry(self):
        env = self._dispatch_started()
        ev = ie.make_not_executed_evidence(
            self.payload, evidence_id="EV-LEGACY-UNSIGNED", producer="claimed-probe",
            method="registry_scan", observed="no artifact",
            checked_at_utc="2030-01-01T10:11:00Z")
        ie.append_event(self.journal, {
            "event": "NOT_EXECUTED_EVIDENCE", "idempotency_key": env["idempotency_key"],
            "envelope_id": env["envelope_id"], "attempt": 1,
            "at_utc": "2030-01-01T11:00:00Z", "evidence_id": ev["evidence_id"],
            "evidence": ev,
        })
        ie.append_event(self.journal, {
            "event": "UNKNOWN_MARKED", "idempotency_key": env["idempotency_key"],
            "envelope_id": env["envelope_id"], "attempt": 1,
            "at_utc": "2030-01-01T11:00:00Z", "evidence_id": ev["evidence_id"],
        })
        retry = ie.make_envelope(self.payload, attempt=2)
        before, _ = ie.load_events(self.journal)
        decision = ie.dispatch_durable(self.journal, retry)
        after, _ = ie.load_events(self.journal)
        self.assertEqual(decision["action"], "BLOCK_REDISPATCH")
        self.assertIn("authenticated witness", decision["reason"])
        self.assertEqual(len(after), len(before))

    def test_unsigned_evidence_keeps_dispatch_deduplicated(self):
        self._dispatch_started()
        ev = ie.make_not_executed_evidence(
            self.payload, evidence_id="EV-1", producer="qa-probe",
            method="registry_scan", observed="no artifact produced", checked_at_utc="2030-01-01T10:11:00Z")
        decision = ie.recover(self.journal, now_utc="2030-01-01T11:00:00Z", evidence=[ev])[0]
        self.assertEqual(decision["action"], "BLOCK_REDISPATCH")
        e2 = ie.make_envelope(self.payload, attempt=2)
        self.assertEqual(ie.dispatch_durable(self.journal, e2)["action"], "DEDUP")


class RecoveryWitnessAuthTests(unittest.TestCase):
    """Аутентификация свидетеля в recovery (интеграция signed_evidence_v01).

    Закон критерия ст.6: только Ed25519-VERIFIED от уполномоченного свидетеля
    авторизует повторную диспетчеризацию; HMAC-переходный и голые ядра — нет.
    """

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.journal = os.path.join(self.tmp.name, "dispatch.jsonl")
        self.payload = base_payload()
        self.addCleanup(self.tmp.cleanup)
        sys.path.insert(0, str(Path(__file__).resolve().parent / "GENESIS" / "evidence"))
        import ed25519_pure as ed
        import signed_evidence_v01 as se
        self.ed, self.se = ed, se
        self.witness_seed = b"w" * 32
        self.witness2_seed = b"v" * 32
        self.registry = {
            "schema": self.se.KEY_REGISTRY_SCHEMA,
            "keys": {
                "witness-ed": {
                    "witness_id": "qa-probe",
                    "alg": self.se.ALG_ED25519,
                    "public_key_b64": __import__("base64").b64encode(
                        ed.public_key(self.witness_seed)).decode(),
                    "grants": [self.se.REDISPATCH_KIND],
                },
                "witness2-ed": {
                    "witness_id": "other-probe",
                    "alg": self.se.ALG_ED25519,
                    "public_key_b64": __import__("base64").b64encode(
                        ed.public_key(self.witness2_seed)).decode(),
                    "grants": [self.se.REDISPATCH_KIND],
                },
            },
        }

    def _unknown_window(self):
        e = ie.make_envelope(self.payload)
        ie.dispatch_durable(self.journal, e)
        ie.started_durable(self.journal, e, lease_seconds=600,
                           now_utc="2030-01-01T10:00:00Z")

    def _signed_doc(self, seed=b"w" * 32, key_id="witness-ed", producer="qa-probe"):
        core = ie.make_not_executed_evidence(
            self.payload, evidence_id="EV-ED-1", producer=producer,
            method="registry_scan", observed="no artifact produced",
            checked_at_utc="2030-01-01T10:11:00Z")
        return self.se.sign_evidence_ed25519(core, key_id, seed)

    def test_ed25519_witness_authorizes_redispatch(self):
        self._unknown_window()
        [d] = ie.recover(self.journal, now_utc="2030-01-01T11:00:00Z",
                         evidence=[self._signed_doc()], key_registry=self.registry)
        self.assertEqual(d["action"], "ALLOW_REDISPATCH")
        self.assertEqual(d["witness_id"], "qa-probe")
        self.assertEqual(d["evidence_verification"]["alg"], "Ed25519")
        self.assertFalse(d["evidence_verification"]["transitional"])

    def test_second_witness_also_authorizes(self):
        self._unknown_window()
        [d] = ie.recover(self.journal, now_utc="2030-01-01T11:00:00Z",
                         evidence=[self._signed_doc(seed=b"v" * 32,
                                                    key_id="witness2-ed",
                                                    producer="other-probe")],
                         key_registry=self.registry)
        self.assertEqual(d["action"], "ALLOW_REDISPATCH")
        self.assertEqual(d["witness_id"], "other-probe")

    def test_bare_core_still_blocked_even_with_registry(self):
        self._unknown_window()
        core = ie.make_not_executed_evidence(
            self.payload, evidence_id="EV-ED-2", producer="qa-probe",
            method="registry_scan", observed="no artifact produced",
            checked_at_utc="2030-01-01T10:11:00Z")
        [d] = ie.recover(self.journal, now_utc="2030-01-01T11:00:00Z",
                         evidence=[core], key_registry=self.registry)
        self.assertEqual(d["action"], "BLOCK_REDISPATCH")
        self.assertEqual(d["unverified_evidence_id"], "EV-ED-2")

    def test_tampered_signed_document_blocked(self):
        self._unknown_window()
        doc = self._signed_doc()
        doc["evidence"]["probe"]["observed"] = "tampered after signing"
        [d] = ie.recover(self.journal, now_utc="2030-01-01T11:00:00Z",
                         evidence=[doc], key_registry=self.registry)
        self.assertEqual(d["action"], "BLOCK_REDISPATCH")

    def test_stranger_key_blocked(self):
        self._unknown_window()
        doc = self._signed_doc(key_id="stranger-ed")
        [d] = ie.recover(self.journal, now_utc="2030-01-01T11:00:00Z",
                         evidence=[doc], key_registry=self.registry)
        self.assertEqual(d["action"], "BLOCK_REDISPATCH")

    def test_no_registry_keeps_fail_closed(self):
        self._unknown_window()
        [d] = ie.recover(self.journal, now_utc="2030-01-01T11:00:00Z",
                         evidence=[self._signed_doc()])
        self.assertEqual(d["action"], "BLOCK_REDISPATCH")

    def test_hmac_transitional_registry_does_not_authorize(self):
        """Переходный HMAC-реестр: секрет общий — независимость не доказана."""
        import base64 as b64
        self._unknown_window()
        hmac_secret = b"h" * 32
        registry = {
            "schema": self.se.KEY_REGISTRY_SCHEMA,
            "keys": {"w-hmac": {
                "witness_id": "qa-probe",
                "alg": self.se.ALG_HMAC,
                "key_b64": b64.b64encode(hmac_secret).decode(),
                "grants": [self.se.REDISPATCH_KIND],
            }},
        }
        core = ie.make_not_executed_evidence(
            self.payload, evidence_id="EV-HMAC-1", producer="qa-probe",
            method="registry_scan", observed="no artifact produced",
            checked_at_utc="2030-01-01T10:11:00Z")
        doc = self.se.sign_evidence(core, "w-hmac", hmac_secret)
        [d] = ie.recover(self.journal, now_utc="2030-01-01T11:00:00Z",
                         evidence=[doc], key_registry=registry)
        self.assertEqual(d["action"], "BLOCK_REDISPATCH")
        self.assertIn("transitional HMAC", d["reason"])
        self.assertEqual(d["evidence_verification"]["verdict"], "VERIFIED")

    def test_signed_evidence_from_payload_producer_blocked(self):
        """Свидетель = продюсер payload: независимость нарушена, REJECTED."""
        self._unknown_window()
        # продюсер payload в base_payload — посмотрим его имя
        producer_name = self.payload["producer"]["name"]
        # регистрируем ключ с witness_id == продюсеру payload
        import base64 as b64
        registry = {
            "schema": self.se.KEY_REGISTRY_SCHEMA,
            "keys": {"producer-key": {
                "witness_id": producer_name,
                "alg": self.se.ALG_ED25519,
                "public_key_b64": b64.b64encode(
                    self.ed.public_key(self.witness_seed)).decode(),
                "grants": [self.se.REDISPATCH_KIND],
            }},
        }
        # конструктор сам запрещает self-witness (первичный слой защиты);
        # здесь проверяем криптослой: core построен напрямую, минуя конструктор
        core = {
            "evidence_id": "EV-SELF-1",
            "kind": "not_executed",
            "target_idempotency_key": ie.idempotency_key(self.payload),
            "sha256": self.se.probe_digest({
                "checked_at_utc": "2030-01-01T10:11:00Z",
                "method": "registry_scan",
                "observed": "no artifact produced",
            }),
            "probe": {
                "checked_at_utc": "2030-01-01T10:11:00Z",
                "method": "registry_scan",
                "observed": "no artifact produced",
            },
            "producer": producer_name,
        }
        doc = self.se.sign_evidence_ed25519(core, "producer-key", self.witness_seed)
        [d] = ie.recover(self.journal, now_utc="2030-01-01T11:00:00Z",
                         evidence=[doc], key_registry=registry)
        self.assertEqual(d["action"], "BLOCK_REDISPATCH")


class CrashWindowIntegrationTest(unittest.TestCase):
    """Real subprocess: DISPATCH_INTENT durable -> hard kill -> recovery is fail-closed."""

    def test_hard_kill_between_dispatch_and_start(self):
        with tempfile.TemporaryDirectory() as tmp:
            journal = os.path.join(tmp, "dispatch.jsonl")
            payload = base_payload()
            payload_json = json.dumps(payload, ensure_ascii=False, sort_keys=True)
            proc = subprocess.run(
                [sys.executable, "-c", _CHILD_SCRIPT, journal, payload_json, str(_ROOT)],
                capture_output=True, text=True, timeout=60, cwd=str(_ROOT),
            )
            self.assertEqual(proc.returncode, 137, f"child did not die hard: {proc.stderr}")
            # durability: the DISPATCH_INTENT survived the hard kill
            events, torn = ie.load_events(journal)
            self.assertFalse(torn)
            self.assertEqual([ev["event"] for ev in events], ["DISPATCH_INTENT"])
            self.assertEqual(events[0]["executor"]["worker"], "child-worker")
            # recovery: UNKNOWN_WINDOW, blocked, and recovery itself writes nothing
            [d] = ie.recover(journal, now_utc="2030-01-01T00:00:00Z")
            self.assertEqual(d["state"], "UNKNOWN_WINDOW")
            self.assertEqual(d["action"], "BLOCK_REDISPATCH")
            events_after, _ = ie.load_events(journal)
            self.assertEqual(len(events_after), 1, "recovery must be read-only without evidence")
            # A caller-supplied producer label and unkeyed digest do not authenticate
            # an independent witness; the unknown effect must remain blocked.
            ev = ie.make_not_executed_evidence(
                payload, evidence_id="EV-PROBE", producer="qa-probe",
                method="registry_scan", observed="no artifact for INTENT-001", checked_at_utc="2030-01-01T00:01:00Z")
            [d2] = ie.recover(journal, now_utc="2030-01-01T00:05:00Z", evidence=[ev])
            self.assertEqual(d2["action"], "BLOCK_REDISPATCH")
            self.assertEqual(d2["unverified_evidence_id"], "EV-PROBE")
            self.assertIn("unsigned; a signed-evidence/1 document is required", d2["reason"])
            e2 = ie.make_envelope(payload, attempt=2)
            self.assertEqual(ie.dispatch_durable(journal, e2)["action"], "DEDUP")


if __name__ == "__main__":
    unittest.main()
