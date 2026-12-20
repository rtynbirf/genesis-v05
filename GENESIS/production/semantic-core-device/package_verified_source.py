"""Build and independently verify a provenance-bound EHC source/evidence bundle.

This tool packages the existing Singulyar Human Communicator reference source.
It does not modify that source, enable production, or claim independent validation.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import os
import re
import tarfile
from pathlib import Path, PurePosixPath
from typing import Any

SOURCE_REPOSITORY = "rtynbirf/singulyar"
SOURCE_PATH = "ДОКУМЕНТЫ/ЕДИНОЕ_ОКНО/EMERGENT/emergent-communicator"
REQUIRED_SOURCE_PATHS = (
    "README.md",
    "communicate.py",
    "runtime/device.py",
    "runtime/transport.py",
    "runtime/wire.py",
    "core/fidelity.py",
    "tests/test_v40.py",
    "docs/IMPLEMENTATION_STATUS.md",
)
TEST_LOG_NAMES = (
    "planner-test.log",
    "test-v32.log",
    "test-v33.log",
    "test-v34.log",
    "test-v35.log",
    "test-v36.log",
    "test-v40.log",
    "schema-check.log",
    "demo.log",
    "two-process-e2e.log",
)
EXCLUDED_PARTS = {".git", "__pycache__", ".pytest_cache", "node_modules"}
LIMITATIONS = [
    "Independent validation is not performed by this bundle.",
    "The source status matrix records no real human-labelled fidelity datasets and no validated default weights/thresholds.",
    "Key lifecycle, durable consent/journal state and at-rest encryption remain partial as recorded by the source implementation status.",
    "The HTTP transport does not claim TLS or authenticated transport; standards conformance is not claimed.",
    "The two-process check runs on one CI host; it is not a test across two physical devices or independently administered networks.",
    "Peer keys are exchanged through temporary test files; this is not production PKI enrollment or human key verification.",
]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _source_files(root: Path) -> list[Path]:
    root = root.resolve()
    if not root.is_dir():
        raise ValueError("source root is not a directory")
    result = []
    for path in root.rglob("*"):
        rel = path.relative_to(root)
        if any(part in EXCLUDED_PARTS for part in rel.parts) or path.suffix == ".pyc":
            continue
        if path.is_symlink():
            raise ValueError(f"source symlink is not allowed: {rel.as_posix()}")
        if path.is_file():
            result.append(path)
    return sorted(result, key=lambda p: p.relative_to(root).as_posix())


def _records(paths: list[Path], root: Path) -> list[dict[str, Any]]:
    rows = []
    for path in paths:
        data = path.read_bytes()
        rows.append({
            "path": path.relative_to(root).as_posix(),
            "size_bytes": len(data),
            "sha256": sha256_bytes(data),
        })
    return rows


def _write_deterministic_tar(source_root: Path, paths: list[Path], destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("wb") as raw:
        with gzip.GzipFile(fileobj=raw, mode="wb", filename="", mtime=0) as gz:
            with tarfile.open(fileobj=gz, mode="w", format=tarfile.PAX_FORMAT) as archive:
                for path in paths:
                    rel = path.relative_to(source_root).as_posix()
                    data = path.read_bytes()
                    info = tarfile.TarInfo(f"emergent-communicator/{rel}")
                    info.size = len(data)
                    info.mtime = 0
                    info.uid = 0
                    info.gid = 0
                    info.uname = ""
                    info.gname = ""
                    info.mode = 0o755 if os.access(path, os.X_OK) else 0o644
                    info.pax_headers = {}
                    archive.addfile(info, io.BytesIO(data))



def validate_process_trace(trace: dict[str, Any], source_commit: str) -> None:
    if trace.get("schema") != "genesis.semantic-core-device-two-process-e2e" or trace.get("schema_version") != "0.1.0":
        raise ValueError("unsupported two-process trace schema")
    if trace.get("verdict") != "PASS" or trace.get("source_commit") != source_commit:
        raise ValueError("two-process trace verdict/source commit mismatch")
    if trace.get("transport") != "HTTP/1.1 loopback; TLS/authentication not claimed":
        raise ValueError("two-process transport boundary mismatch")
    if trace.get("key_exchange") != "temporary files shared only between test child processes; not production PKI":
        raise ValueError("two-process key-exchange boundary mismatch")
    authority = trace.get("authority", {})
    if authority != {
        "source_mutated": False,
        "production_enabled": False,
        "human_signoff": "NOT_GRANTED",
        "independent_validation": "NOT_RUN",
        "release_authorized": False,
    }:
        raise ValueError("two-process authority boundary was modified")

    processes = trace.get("processes", {})
    if processes.get("distinct") is not True or processes.get("sender_pid") == processes.get("receiver_pid"):
        raise ValueError("two-process trace does not prove separate processes")
    sender = trace.get("sender", {})
    receiver = trace.get("receiver", {})
    first = trace.get("first_receipt", {})
    duplicate = trace.get("duplicate_receipt", {})
    message_id = trace.get("message_id")
    if not isinstance(message_id, str) or not message_id or receiver.get("message_id") != message_id:
        raise ValueError("two-process logical message ID mismatch")
    if sender.get("status") != "delivered" or sender.get("e2ee") is not True or sender.get("wire_plaintext_absent") is not True:
        raise ValueError("sender delivery/E2EE/plaintext assertion failed")
    if sender.get("journal_ok") is not True or sender.get("consent_audit_ok") is not True:
        raise ValueError("sender journal or consent audit invalid")
    if first.get("accepted") is not True or first.get("duplicate") is not False:
        raise ValueError("first receiver receipt is not a single accepted application")
    if duplicate.get("accepted") is not True or duplicate.get("duplicate") is not True:
        raise ValueError("duplicate replay was not acknowledged as duplicate")
    if receiver.get("inbox_count") != 1 or receiver.get("perceived_confirmed") is not True:
        raise ValueError("receiver did not apply exactly one message or receipt")
    if receiver.get("understood_confirmed") is not False:
        raise ValueError("UNDERSTOOD was auto-promoted without explicit human proof")
    if receiver.get("journal_ok") is not True or receiver.get("consent_audit_ok") is not True:
        raise ValueError("receiver journal or consent audit invalid")
    checks = trace.get("checks", {})
    if not checks or any(value is not True for value in checks.values()):
        raise ValueError("one or more two-process acceptance checks failed")


def build_artifact(
    source_root: Path,
    logs_root: Path,
    output_root: Path,
    process_trace_path: Path,
    *,
    source_commit: str,
    genesis_commit: str,
    workflow_run_id: str,
    python_version: str,
    cryptography_version: str,
) -> dict[str, Any]:
    source_root, logs_root, output_root = source_root.resolve(), logs_root.resolve(), output_root.resolve()
    process_trace_path = process_trace_path.resolve()
    if process_trace_path != (output_root / "two-process-e2e-trace.json"):
        raise ValueError("process trace must be two-process-e2e-trace.json inside output root")
    if not re.fullmatch(r"[0-9a-f]{40}", source_commit):
        raise ValueError("source_commit must be a full lowercase Git SHA-1")
    if not re.fullmatch(r"[0-9a-f]{40}", genesis_commit):
        raise ValueError("genesis_commit must be a full lowercase Git SHA-1")
    if not workflow_run_id or not python_version or not cryptography_version:
        raise ValueError("run ID and runtime versions are required")

    paths = _source_files(source_root)
    by_rel = {p.relative_to(source_root).as_posix() for p in paths}
    missing = sorted(set(REQUIRED_SOURCE_PATHS) - by_rel)
    if missing:
        raise ValueError("required source files missing: " + ", ".join(missing))

    log_rows = []
    for name in TEST_LOG_NAMES:
        path = logs_root / name
        if not path.is_file() or path.stat().st_size == 0:
            raise ValueError(f"test log missing or empty: {name}")
        data = path.read_bytes()
        log_rows.append({"name": name, "size_bytes": len(data), "sha256": sha256_bytes(data)})

    file_rows = _records(paths, source_root)
    output_root.mkdir(parents=True, exist_ok=True)
    trace_bytes = process_trace_path.read_bytes()
    trace_data = json.loads(trace_bytes.decode("utf-8"))
    validate_process_trace(trace_data, source_commit)
    archive_path = output_root / "semantic-core-device-source.tar.gz"
    _write_deterministic_tar(source_root, paths, archive_path)
    archive_bytes = archive_path.read_bytes()

    manifest = {
        "schema": "genesis.semantic-core-device-evidence",
        "schema_version": "0.1.0",
        "verdict": "TECHNICAL_PASS",
        "artifact_kind": "source-and-test-evidence-bundle",
        "producer": {
            "repository": "rtynbirf/genesis-v05",
            "commit": genesis_commit,
        },
        "source": {
            "repository": SOURCE_REPOSITORY,
            "commit": source_commit,
            "path": SOURCE_PATH,
            "file_count": len(file_rows),
            "total_bytes": sum(x["size_bytes"] for x in file_rows),
            "files": file_rows,
        },
        "execution": {
            "workflow_run_id": str(workflow_run_id),
            "python_version": python_version,
            "cryptography_version": cryptography_version,
            "tests": [{"name": name.removesuffix(".log"), "verdict": "PASS"}
                      for name in TEST_LOG_NAMES],
            "logs": log_rows,
            "process_trace": {
                "filename": process_trace_path.name,
                "size_bytes": len(trace_bytes),
                "sha256": sha256_bytes(trace_bytes),
                "message_id": trace_data["message_id"],
                "sender_pid": trace_data["processes"]["sender_pid"],
                "receiver_pid": trace_data["processes"]["receiver_pid"],
                "inbox_count": trace_data["receiver"]["inbox_count"],
                "perceived_confirmed": trace_data["receiver"]["perceived_confirmed"],
                "understood_confirmed": trace_data["receiver"]["understood_confirmed"],
            },
        },
        "artifact": {
            "filename": archive_path.name,
            "size_bytes": len(archive_bytes),
            "sha256": sha256_bytes(archive_bytes),
        },
        "limitations": LIMITATIONS,
        "authority": {
            "source_mutated": False,
            "production_enabled": False,
            "human_signoff": "NOT_GRANTED",
            "independent_validation": "NOT_RUN",
            "release_authorized": False,
        },
    }
    manifest_path = output_root / "evidence.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
                             encoding="utf-8")
    verify_artifact(source_root, logs_root, output_root)
    return manifest


def verify_artifact(source_root: Path, logs_root: Path, output_root: Path) -> bool:
    source_root, logs_root, output_root = source_root.resolve(), logs_root.resolve(), output_root.resolve()
    manifest = json.loads((output_root / "evidence.json").read_text(encoding="utf-8"))
    if manifest.get("schema") != "genesis.semantic-core-device-evidence" or manifest.get("schema_version") != "0.1.0":
        raise ValueError("unsupported evidence manifest")
    if manifest.get("verdict") != "TECHNICAL_PASS":
        raise ValueError("evidence verdict is not TECHNICAL_PASS")
    authority = manifest.get("authority", {})
    if authority != {
        "source_mutated": False,
        "production_enabled": False,
        "human_signoff": "NOT_GRANTED",
        "independent_validation": "NOT_RUN",
        "release_authorized": False,
    }:
        raise ValueError("authority boundary was modified")

    producer = manifest.get("producer", {})
    if producer.get("repository") != "rtynbirf/genesis-v05" or not re.fullmatch(r"[0-9a-f]{40}", producer.get("commit", "")):
        raise ValueError("GENESIS producer provenance is missing or invalid")
    source = manifest.get("source", {})
    if source.get("repository") != SOURCE_REPOSITORY or source.get("path") != SOURCE_PATH:
        raise ValueError("source locator mismatch")
    if not re.fullmatch(r"[0-9a-f]{40}", source.get("commit", "")):
        raise ValueError("source commit is not an immutable full SHA")
    current_paths = _source_files(source_root)
    current_rows = _records(current_paths, source_root)
    if current_rows != source.get("files"):
        raise ValueError("source file set or content differs from evidence manifest")
    if len(current_rows) != source.get("file_count") or sum(x["size_bytes"] for x in current_rows) != source.get("total_bytes"):
        raise ValueError("source file count/size mismatch")

    expected_logs = []
    for name in TEST_LOG_NAMES:
        path = logs_root / name
        if not path.is_file() or path.stat().st_size == 0:
            raise ValueError(f"test log missing or empty: {name}")
        data = path.read_bytes()
        expected_logs.append({"name": name, "size_bytes": len(data), "sha256": sha256_bytes(data)})
    if expected_logs != manifest.get("execution", {}).get("logs"):
        raise ValueError("test log evidence differs from manifest")
    expected_tests = [{"name": name.removesuffix(".log"), "verdict": "PASS"} for name in TEST_LOG_NAMES]
    if manifest.get("execution", {}).get("tests") != expected_tests:
        raise ValueError("test list or test verdicts differ from the required suite")
    if manifest.get("limitations") != LIMITATIONS:
        raise ValueError("source limitations were modified or omitted")

    trace_record = manifest.get("execution", {}).get("process_trace", {})
    if trace_record.get("filename") != "two-process-e2e-trace.json":
        raise ValueError("two-process trace filename mismatch")
    trace_path = output_root / trace_record["filename"]
    trace_bytes = trace_path.read_bytes()
    if len(trace_bytes) != trace_record.get("size_bytes") or sha256_bytes(trace_bytes) != trace_record.get("sha256"):
        raise ValueError("two-process trace digest mismatch")
    trace_data = json.loads(trace_bytes.decode("utf-8"))
    validate_process_trace(trace_data, source.get("commit", ""))
    expected_trace_record = {
        "filename": trace_path.name,
        "size_bytes": len(trace_bytes),
        "sha256": sha256_bytes(trace_bytes),
        "message_id": trace_data["message_id"],
        "sender_pid": trace_data["processes"]["sender_pid"],
        "receiver_pid": trace_data["processes"]["receiver_pid"],
        "inbox_count": trace_data["receiver"]["inbox_count"],
        "perceived_confirmed": trace_data["receiver"]["perceived_confirmed"],
        "understood_confirmed": trace_data["receiver"]["understood_confirmed"],
    }
    if trace_record != expected_trace_record:
        raise ValueError("two-process trace summary differs from trace")

    artifact = manifest.get("artifact", {})
    if artifact.get("filename") != "semantic-core-device-source.tar.gz":
        raise ValueError("unexpected source archive filename")
    archive_path = output_root / artifact["filename"]
    archive_bytes = archive_path.read_bytes()
    if len(archive_bytes) != artifact.get("size_bytes") or sha256_bytes(archive_bytes) != artifact.get("sha256"):
        raise ValueError("source archive digest mismatch")

    expected_members = {f"emergent-communicator/{x['path']}": x for x in current_rows}
    seen = set()
    with tarfile.open(archive_path, "r:gz") as archive:
        for member in archive.getmembers():
            name = member.name
            rel = PurePosixPath(name)
            if rel.is_absolute() or ".." in rel.parts or not member.isfile() or name in seen:
                raise ValueError(f"unsafe or duplicate archive member: {name}")
            seen.add(name)
            expected = expected_members.get(name)
            if expected is None:
                raise ValueError(f"unexpected archive member: {name}")
            stream = archive.extractfile(member)
            if stream is None:
                raise ValueError(f"unreadable archive member: {name}")
            data = stream.read()
            if len(data) != expected["size_bytes"] or sha256_bytes(data) != expected["sha256"]:
                raise ValueError(f"archive content mismatch: {name}")
    if seen != set(expected_members):
        raise ValueError("archive member set differs from source manifest")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--logs-root", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, required=True)
    parser.add_argument("--process-trace", type=Path, required=True)
    parser.add_argument("--source-commit", required=True)
    parser.add_argument("--genesis-commit", required=True)
    parser.add_argument("--workflow-run-id", required=True)
    parser.add_argument("--python-version", required=True)
    parser.add_argument("--cryptography-version", required=True)
    args = parser.parse_args()
    try:
        manifest = build_artifact(
            args.source_root, args.logs_root, args.output_root, args.process_trace,
            source_commit=args.source_commit,
            genesis_commit=args.genesis_commit,
            workflow_run_id=args.workflow_run_id,
            python_version=args.python_version,
            cryptography_version=args.cryptography_version,
        )
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError, tarfile.TarError) as exc:
        parser.exit(2, f"evidence packaging failed: {exc}\n")
    print(json.dumps({
        "verdict": manifest["verdict"],
        "source_commit": manifest["source"]["commit"],
        "genesis_commit": manifest["producer"]["commit"],
        "source_files": manifest["source"]["file_count"],
        "archive_sha256": manifest["artifact"]["sha256"],
        "process_trace_sha256": manifest["execution"]["process_trace"]["sha256"],
        "processes_distinct": manifest["execution"]["process_trace"]["sender_pid"] != manifest["execution"]["process_trace"]["receiver_pid"],
        "production_enabled": manifest["authority"]["production_enabled"],
        "independent_validation": manifest["authority"]["independent_validation"],
    }, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
