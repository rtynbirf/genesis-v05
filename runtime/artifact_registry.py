"""Append-only content-addressed registry for real GENESIS production artifacts."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path

STATES = {"DECLARED", "CREATED", "VERIFIED", "REJECTED", "SUPERSEDED"}


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


class ArtifactRegistry:
    def __init__(self, ledger):
        self.ledger = Path(ledger)

    def records(self):
        if not self.ledger.exists():
            return []
        rows = []
        with self.ledger.open(encoding="utf-8") as stream:
            for number, line in enumerate(stream, 1):
                if not line.strip():
                    continue
                try:
                    row = json.loads(line)
                    if row["state"] not in STATES:
                        raise ValueError("unknown artifact state")
                    rows.append(row)
                except Exception as exc:
                    raise ValueError(f"invalid artifact registry line {number}: {exc}") from exc
        return rows

    def register(self, artifact_id, path, kind, producing_event_id=None,
                 producing_graph_sha256=None, producing_event_count=None, state="CREATED"):
        if state not in STATES:
            raise ValueError(f"unknown artifact state: {state}")
        target = Path(path)
        if not target.is_file():
            raise FileNotFoundError(f"artifact bytes do not exist: {target}")
        rows = self.records()
        if any(row["artifact_id"] == artifact_id for row in rows):
            raise ValueError(f"duplicate artifact_id: {artifact_id}")
        if producing_event_id and (not producing_graph_sha256 or producing_event_count is None):
            raise ValueError("causal binding requires graph digest and event count")
        row = {
            "artifact_id": artifact_id,
            "path": str(target.resolve()),
            "kind": kind,
            "sha256": sha256_file(target),
            "size_bytes": target.stat().st_size,
            "producing_event_id": producing_event_id,
            "producing_graph_sha256": producing_graph_sha256,
            "producing_event_count": producing_event_count,
            "state": state,
            "recorded_at": datetime.now(timezone.utc).isoformat(),
        }
        self.ledger.parent.mkdir(parents=True, exist_ok=True)
        with self.ledger.open("a", encoding="utf-8", newline="\\n") as stream:
            stream.write(json.dumps(row, sort_keys=True) + "\\n")
            stream.flush()
            os.fsync(stream.fileno())
        return row

    def verify(self, artifact_id):
        matches = [row for row in self.records() if row["artifact_id"] == artifact_id]
        if not matches:
            raise KeyError(artifact_id)
        record = matches[-1]
        path = Path(record["path"])
        actual = sha256_file(path) if path.is_file() else None
        valid = actual == record["sha256"]
        return {
            "artifact_id": artifact_id,
            "valid": valid,
            "expected_sha256": record["sha256"],
            "actual_sha256": actual,
            "recorded_state": record["state"],
            "verification_state": "PASS" if valid else "FAIL",
        }
