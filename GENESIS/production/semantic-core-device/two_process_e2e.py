"""Two independent OS-process EHC runtime test driven by GENESIS.

The receiver and sender own separate Python heaps and communicate only through
the existing EHC HTTP wire transport. Keys are exchanged through temporary
files for this test only; this is not production PKI or TLS.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
import traceback
from pathlib import Path
from typing import Any


def _write_json(path: Path, data: dict[str, Any]) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
                    encoding="utf-8")


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _wait_for(path: Path, process: subprocess.Popen | None, timeout_s: float, description: str) -> None:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        if path.is_file():
            return
        if process is not None and process.poll() is not None:
            raise RuntimeError(f"{description}: child exited early with code {process.returncode}")
        time.sleep(0.02)
    raise TimeoutError(f"timed out waiting for {description}")


def _receiver(source_root: Path, work: Path, timeout_s: float) -> int:
    sys.path.insert(0, str(source_root))
    from runtime.device import HumanCommunicatorDevice
    from runtime.transport import HTTPTransportServer
    from core.canonical import b64e

    device = HumanCommunicatorDevice("masha")
    device.add_person("masha")
    device.enable_sealing()
    receipts: list[dict[str, Any]] = []

    def handle(body: dict) -> dict:
        receipt = device.receive_wire(body)
        receipts.append(receipt)
        return receipt

    server = HTTPTransportServer(handle, host="127.0.0.1", port=0)
    server.start()
    _write_json(work / "receiver-ready.json", {
        "endpoint": server.endpoint,
        "seal_pub_b64": b64e(device.seal_pub),
    })
    sender_pub_path = work / "sender-public.json"
    deadline = time.monotonic() + timeout_s
    while not sender_pub_path.is_file():
        if time.monotonic() >= deadline:
            server.stop()
            raise TimeoutError("sender public key not received")
        time.sleep(0.02)

    sender_pub = _read_json(sender_pub_path)
    device.register_peer("vasya", sign_pub_b64=sender_pub["sign_pub_b64"])
    _write_json(work / "receiver-peer-ready.json", {"registered": True})

    stop_path = work / "stop-receiver"
    deadline = time.monotonic() + timeout_s
    while not stop_path.exists():
        if time.monotonic() >= deadline:
            server.stop()
            raise TimeoutError("receiver stop signal not received")
        time.sleep(0.02)
    server.stop()
    thread = getattr(server, "_thread", None)
    if thread is not None:
        thread.join(timeout=3.0)

    message_id = device.inbox[0]["message_id"] if device.inbox else None
    state = {
        "pid": os.getpid(),
        "inbox_count": len(device.inbox),
        "message_id": message_id,
        "sender": device.inbox[0]["from"] if device.inbox else None,
        "representation_sha256": hashlib.sha256(
            json.dumps(device.inbox[0]["representation"], ensure_ascii=False, sort_keys=True).encode("utf-8")
        ).hexdigest() if device.inbox else None,
        "receipts": receipts,
        "perceived_confirmed": device.ledger.perceived_confirmed(message_id) if message_id else False,
        "understood_confirmed": device.ledger.understood_confirmed(message_id) if message_id else False,
        "journal_ok": device.journal_ok(),
        "consent_audit_ok": device.consent.audit_ok(),
    }
    _write_json(work / "receiver-state.json", state)
    print(json.dumps({"role": "receiver", "pid": os.getpid(), "inbox_count": len(device.inbox),
                      "perceived": state["perceived_confirmed"],
                      "understood": state["understood_confirmed"]}, sort_keys=True))
    return 0


def _sender(source_root: Path, work: Path, timeout_s: float) -> int:
    sys.path.insert(0, str(source_root))
    from adapters.reference import PlainTextAdapter, LossyASRAdapter
    from runtime.device import HumanCommunicatorDevice
    from runtime.transport import HTTPTransportClient
    from core.canonical import b64e

    class Capture(HTTPTransportClient):
        def __init__(self):
            super().__init__(timeout_s=5.0)
            self.bodies = []

        def post(self, endpoint, body):
            self.bodies.append(body)
            return super().post(endpoint, body)

    def manifest_asr():
        return {
            "id": "asr-reference-lossy", "version": "1.0.0",
            "edges": [{"from": "audio", "to": "text", "latency_p50_ms": 120,
                       "latency_p95_ms": 400, "accuracy_estimate": 0.85,
                       "consent_of": ["self", "counterparty"], "loses": ["prosody", "emotion"]}],
            "permissions": [{"capability": "microphone", "purpose": "распознавание речи"}],
            "privacy_class": "trusted-edge",
            "sdk_contract": {"deterministic": True, "directions": ["decode"],
                             "conformance_probes": {
                                 "unknown": {"audio_tokens": ["zzq_unknown_probe"]},
                                 "ok": {"audio_tokens": ["w_ya", "w_ne", "w_15", "w_come"]},
                                 "malformed": [{"text": "x"}]}},
        }

    def manifest_text():
        return {
            "id": "text-reference", "version": "1.0.0",
            "edges": [{"from": "text", "to": "user", "latency_p50_ms": 2,
                       "latency_p95_ms": 10, "accuracy_estimate": 1.0,
                       "consent_of": ["self"], "loses": []}],
            "permissions": [], "privacy_class": "local",
            "sdk_contract": {"deterministic": True, "directions": ["decode", "encode"],
                             "conformance_probes": {
                                 "unknown": {"text": "zxqjkwфрагмент"},
                                 "ok": {"text": "Я приду в 18:00, Анна"},
                                 "malformed": [{"text": 5}]}},
        }

    ready_path = work / "receiver-ready.json"
    _wait_for(ready_path, None, timeout_s, "receiver ready")
    ready = _read_json(ready_path)
    device = HumanCommunicatorDevice("vasya")
    device.add_person("vasya")
    device.add_person("masha")
    device.grant_capability("microphone", "распознавание речи", "vasya")
    device.install(manifest_asr(), LossyASRAdapter)
    device.install(manifest_text(), PlainTextAdapter)
    device.grant_consent("vasya", "recognize", "convey")
    device.grant_consent("masha", "recognize", "convey", recipient="vasya")
    device.register_peer("masha", seal_pub_b64=ready["seal_pub_b64"], endpoint=ready["endpoint"])
    capture = Capture()
    device.bind_transport(capture)

    _write_json(work / "sender-public.json", {
        "sign_pub_b64": b64e(device.person_sign_key("vasya")),
    })
    peer_ready_path = work / "receiver-peer-ready.json"
    deadline = time.monotonic() + timeout_s
    while not peer_ready_path.is_file():
        if time.monotonic() >= deadline:
            raise TimeoutError("receiver did not register sender key")
        time.sleep(0.02)

    result = device.send("vasya", {"audio_tokens": ["w_greet"]},
                         counterparty="masha", chosen_by_person=True)
    if result.status != "delivered":
        raise RuntimeError(f"sender delivery failed: {result.status}: {result.refusal}")
    if not capture.bodies:
        raise RuntimeError("transport did not capture a wire envelope")
    body = capture.bodies[-1]
    duplicate_receipt = HTTPTransportClient(timeout_s=5.0).post(ready["endpoint"], body)
    raw_wire = json.dumps(body, ensure_ascii=False, sort_keys=True)
    first_receipt = result.delivery["transport"]["receipt"]
    state = {
        "pid": os.getpid(),
        "status": result.status,
        "message_id": result.message_id,
        "e2ee": result.delivery["transport"]["e2ee"],
        "first_receipt": first_receipt,
        "duplicate_receipt": duplicate_receipt,
        "wire_sha256": hashlib.sha256(raw_wire.encode("utf-8")).hexdigest(),
        "wire_plaintext_absent": "w_greet" not in raw_wire and "привет" not in raw_wire,
        "journal_ok": device.journal_ok(),
        "consent_audit_ok": device.consent.audit_ok(),
    }
    _write_json(work / "sender-result.json", state)
    print(json.dumps({"role": "sender", "pid": os.getpid(), "status": result.status,
                      "e2ee": state["e2ee"], "duplicate": duplicate_receipt.get("duplicate")}, sort_keys=True))
    return 0


def run_parent(source_root: Path, output_path: Path, source_commit: str, timeout_s: float) -> dict[str, Any]:
    source_root = source_root.resolve()
    output_path = output_path.resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    script_path = Path(__file__).resolve()
    with tempfile.TemporaryDirectory(prefix="genesis-ehc-two-process-") as tmp:
        work = Path(tmp)
        receiver_log = work / "receiver.log"
        sender_log = work / "sender.log"
        with receiver_log.open("w", encoding="utf-8") as rlog:
            receiver = subprocess.Popen(
                [sys.executable, str(script_path), "--peer", "receiver",
                 "--source-root", str(source_root), "--workdir", str(work),
                 "--timeout", str(timeout_s)],
                stdout=rlog, stderr=subprocess.STDOUT,
            )
        try:
            _wait_for(work / "receiver-ready.json", receiver, timeout_s, "receiver HTTP endpoint")
            with sender_log.open("w", encoding="utf-8") as slog:
                sender = subprocess.Popen(
                    [sys.executable, str(script_path), "--peer", "sender",
                     "--source-root", str(source_root), "--workdir", str(work),
                     "--timeout", str(timeout_s)],
                    stdout=slog, stderr=subprocess.STDOUT,
                )
            sender_code = sender.wait(timeout=timeout_s + 5)
            if sender_code != 0:
                raise RuntimeError(f"sender process failed ({sender_code})")
            (work / "stop-receiver").write_text("stop\n", encoding="utf-8")
            receiver_code = receiver.wait(timeout=timeout_s + 5)
            if receiver_code != 0:
                raise RuntimeError(f"receiver process failed ({receiver_code})")
        except Exception:
            (work / "stop-receiver").write_text("stop\n", encoding="utf-8")
            if receiver.poll() is None:
                receiver.terminate()
                try:
                    receiver.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    receiver.kill()
            rtxt = receiver_log.read_text(encoding="utf-8", errors="replace")
            stxt = sender_log.read_text(encoding="utf-8", errors="replace") if sender_log.exists() else ""
            raise RuntimeError("two-process EHC run failed\nRECEIVER:\n" + rtxt[-5000:] + "\nSENDER:\n" + stxt[-5000:])

        sender_state = _read_json(work / "sender-result.json")
        receiver_state = _read_json(work / "receiver-state.json")
        receipts = receiver_state["receipts"]
        first = sender_state["first_receipt"]
        duplicate = sender_state["duplicate_receipt"]

        checks = {
            "separate_processes": sender_state["pid"] != receiver_state["pid"],
            "sender_delivered": sender_state["status"] == "delivered",
            "e2ee": sender_state["e2ee"] is True,
            "plaintext_absent_from_wire": sender_state["wire_plaintext_absent"] is True,
            "first_receipt_accepted_once": first.get("accepted") is True and first.get("duplicate") is False,
            "replay_acknowledged_as_duplicate": duplicate.get("accepted") is True and duplicate.get("duplicate") is True,
            "receiver_sender_matches": receiver_state["sender"] == "vasya",
            "receiver_inbox_applied_once": receiver_state["inbox_count"] == 1,
            "receiver_first_receipt_matches": receipts[0].get("message_id") == sender_state["message_id"] if len(receipts) >= 1 else False,
            "receiver_duplicate_receipt_matches": receipts[1].get("duplicate") is True if len(receipts) >= 2 else False,
            "receiver_perceived": receiver_state["perceived_confirmed"] is True,
            "understood_not_auto_promoted": receiver_state["understood_confirmed"] is False,
            "two_receiver_receipts": len(receipts) == 2,
            "sender_and_receiver_journals_valid": sender_state["journal_ok"] and receiver_state["journal_ok"],
            "consent_audits_valid": sender_state["consent_audit_ok"] and receiver_state["consent_audit_ok"],
            "same_logical_message_id": sender_state["message_id"] == receiver_state["message_id"],
        }
        failed = [name for name, passed in checks.items() if not passed]
        if failed:
            raise RuntimeError("two-process acceptance failed: " + ", ".join(failed))

        trace = {
            "schema": "genesis.semantic-core-device-two-process-e2e",
            "schema_version": "0.1.0",
            "verdict": "PASS",
            "source_commit": source_commit,
            "transport": "HTTP/1.1 loopback; TLS/authentication not claimed",
            "key_exchange": "temporary files shared only between test child processes; not production PKI",
            "processes": {
                "sender_pid": sender_state["pid"],
                "receiver_pid": receiver_state["pid"],
                "distinct": sender_state["pid"] != receiver_state["pid"],
            },
            "message_id": sender_state["message_id"],
            "sender": {
                "status": sender_state["status"],
                "e2ee": sender_state["e2ee"],
                "wire_sha256": sender_state["wire_sha256"],
                "wire_plaintext_absent": sender_state["wire_plaintext_absent"],
                "journal_ok": sender_state["journal_ok"],
                "consent_audit_ok": sender_state["consent_audit_ok"],
            },
            "first_receipt": first,
            "duplicate_receipt": duplicate,
            "receiver": {
                "message_id": receiver_state["message_id"],
                "inbox_count": receiver_state["inbox_count"],
                "perceived_confirmed": receiver_state["perceived_confirmed"],
                "understood_confirmed": receiver_state["understood_confirmed"],
                "journal_ok": receiver_state["journal_ok"],
                "consent_audit_ok": receiver_state["consent_audit_ok"],
            },
            "checks": checks,
            "authority": {
                "source_mutated": False,
                "production_enabled": False,
                "human_signoff": "NOT_GRANTED",
                "independent_validation": "NOT_RUN",
                "release_authorized": False,
            },
        }
        _write_json(output_path, trace)
        for log in (receiver_log, sender_log):
            if log.exists():
                print(log.read_text(encoding="utf-8", errors="replace").strip())
        print(json.dumps({"verdict": "PASS", "processes": 2,
                          "message_id": trace["message_id"],
                          "first_receipt": first, "duplicate_receipt": duplicate,
                          "receiver_inbox_count": receiver_state["inbox_count"],
                          "perceived": receiver_state["perceived_confirmed"],
                          "understood": receiver_state["understood_confirmed"]}, sort_keys=True))
        return trace


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--source-commit")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--timeout", type=float, default=20.0)
    parser.add_argument("--peer", choices=("receiver", "sender"))
    parser.add_argument("--workdir", type=Path)
    args = parser.parse_args()
    if args.peer:
        if args.workdir is None:
            parser.error("--workdir is required in peer mode")
        try:
            if args.peer == "receiver":
                return _receiver(args.source_root.resolve(), args.workdir.resolve(), args.timeout)
            return _sender(args.source_root.resolve(), args.workdir.resolve(), args.timeout)
        except Exception as exc:
            print(f"{args.peer} peer error: {type(exc).__name__}: {exc}", file=sys.stderr)
            traceback.print_exc()
            return 2
    if not args.source_commit or args.output is None:
        parser.error("--source-commit and --output are required in parent mode")
    try:
        trace = run_parent(args.source_root, args.output, args.source_commit, args.timeout)
    except Exception as exc:
        print(f"two-process EHC failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        traceback.print_exc()
        return 2
    print(json.dumps({"trace": str(args.output), "verdict": trace["verdict"],
                      "message_id": trace["message_id"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
