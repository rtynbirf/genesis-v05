#!/usr/bin/env python3
"""Fail-closed tests for the external agent execution bridge."""
import json
import unittest
import urllib.error
from unittest.mock import patch, Mock

from agent_execution_bridge import build_payload, post_handoff, validate_issue, _NoRedirectHandler


def issue(**changes):
    value = {
        "number": 123,
        "state": "open",
        "title": "[Production] PT-0123456789AB — Pilot / G5 Animatic",
        "body": "<!-- production-task-id:PT-0123456789AB -->\n**Task type:** `PRODUCTION_GATE`\n**Source commit:** `bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb`\nTask body",
        "html_url": "https://github.com/rtynbirf/genesis-v05/issues/123",
        "updated_at": "2026-12-17T12:00:00Z",
    }
    value.update(changes)
    return value


class AgentBridgeTests(unittest.TestCase):
    def test_valid_issue_builds_reproducible_request(self):
        a = build_payload(issue(), "rtynbirf/genesis-v05", "a" * 40)
        b = build_payload(issue(), "rtynbirf/genesis-v05", "a" * 40)
        self.assertEqual(a["idempotency_key"], b["idempotency_key"])
        self.assertTrue(a["execution_requirements"]["isolated_branch"])
        self.assertTrue(a["execution_requirements"]["independent_review_required"])

    def test_changed_issue_revision_changes_idempotency_key(self):
        a = build_payload(issue(), "rtynbirf/genesis-v05", "a" * 40)
        b = build_payload(issue(updated_at="2026-12-17T12:01:00Z"), "rtynbirf/genesis-v05", "a" * 40)
        self.assertNotEqual(a["idempotency_key"], b["idempotency_key"])

    def test_rejects_duplicate_task_markers(self):
        body = issue()["body"] + "\n<!-- production-task-id:PT-0123456789AB -->"
        with self.assertRaises(ValueError):
            validate_issue(issue(body=body))

    def test_rejects_unknown_task_type(self):
        body = issue()["body"].replace("PRODUCTION_GATE", "UNTRUSTED_TASK")
        with self.assertRaises(ValueError):
            validate_issue(issue(body=body))

    def test_requires_full_source_provenance(self):
        body = issue()["body"].replace("b" * 40, "short")
        with self.assertRaises(ValueError):
            validate_issue(issue(body=body))

    def test_rejects_non_task_issue(self):
        with self.assertRaises(ValueError):
            validate_issue(issue(body="ordinary issue"))

    def test_rejects_closed_issue(self):
        with self.assertRaises(ValueError):
            validate_issue(issue(state="closed"))

    def test_rejects_pull_request(self):
        with self.assertRaises(ValueError):
            validate_issue(issue(pull_request={"url": "https://api.github.com/..."}))

    def test_rejects_invalid_source_sha(self):
        with self.assertRaises(ValueError):
            build_payload(issue(), "rtynbirf/genesis-v05", "main")

    def test_runtime_requires_https(self):
        payload = build_payload(issue(), "rtynbirf/genesis-v05", "a" * 40)
        with self.assertRaises(ValueError):
            post_handoff("http://localhost/hook", "secret", payload)

    @patch("agent_execution_bridge.urllib.request.build_opener")
    def test_runtime_must_ack_durable_execution(self, mocked):
        payload = build_payload(issue(), "rtynbirf/genesis-v05", "a" * 40)
        response = Mock()
        response.status = 202
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        response.read.return_value = b'{"accepted": true, "execution_id": "exec-001"}'
        mocked.return_value.open.return_value = response
        self.assertEqual(post_handoff("https://agent.example/dispatch", "secret", payload)["execution_id"], "exec-001")
        request = mocked.return_value.open.call_args.args[0]
        self.assertEqual(request.get_header("Idempotency-key"), payload["idempotency_key"])
        self.assertTrue(request.get_header("X-genesis-signature-256").startswith("sha256="))

    @patch("agent_execution_bridge.urllib.request.build_opener")
    def test_rejects_non_durable_runtime_ack(self, mocked):
        payload = build_payload(issue(), "rtynbirf/genesis-v05", "a" * 40)
        response = Mock()
        response.status = 202
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        response.read.return_value = b'{"accepted": true}'
        mocked.return_value.open.return_value = response
        with self.assertRaises(ValueError):
            post_handoff("https://agent.example/dispatch", "secret", payload)

    def test_redirect_handler_refuses_redirect(self):
        handler = _NoRedirectHandler()
        request = __import__("urllib.request").request.Request("https://agent.example/dispatch")
        self.assertIsNone(handler.redirect_request(request, None, 307, "Temporary Redirect", {}, "https://attacker.example/"))

    @patch("agent_execution_bridge.urllib.request.build_opener")
    def test_redirect_response_fails_closed(self, mocked):
        payload = build_payload(issue(), "rtynbirf/genesis-v05", "a" * 40)
        mocked.return_value.open.side_effect = urllib.error.HTTPError(
            "https://agent.example/dispatch", 307, "Temporary Redirect",
            {"Location": "https://attacker.example/collect"}, None
        )
        with self.assertRaisesRegex(ValueError, "HTTP 307"):
            post_handoff("https://agent.example/dispatch", "secret", payload)
        mocked.assert_called_once()
        self.assertIsInstance(mocked.call_args.args[0], _NoRedirectHandler)


if __name__ == "__main__":
    unittest.main()
