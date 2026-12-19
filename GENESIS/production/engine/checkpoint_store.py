"""Crash-safe persistence for GENESIS production checkpoints.

Writes are atomic on a single filesystem: a complete, checksummed envelope is
flushed to a temporary file and then replaced into place. Corrupt checkpoints
fail closed; callers must not silently start a fresh production queue.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import tempfile
from typing import Any, Mapping


_ENVELOPE_SCHEMA = 1


def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


class CheckpointStore:
    """Persist and load JSON-compatible queue checkpoints atomically."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def save(self, checkpoint: Mapping[str, Any]) -> str:
        payload = dict(checkpoint)
        digest = hashlib.sha256(_canonical(payload).encode("utf-8")).hexdigest()
        envelope = {
            "envelope_schema": _ENVELOPE_SCHEMA,
            "payload_sha256": digest,
            "payload": payload,
        }
        encoded = (_canonical(envelope) + "\n").encode("utf-8")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd, temporary = tempfile.mkstemp(
            prefix=f".{self.path.name}.", suffix=".tmp", dir=str(self.path.parent)
        )
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(encoded)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, self.path)
            try:
                directory_fd = os.open(self.path.parent, os.O_RDONLY)
                try:
                    os.fsync(directory_fd)
                finally:
                    os.close(directory_fd)
            except OSError:
                # Some platforms/filesystems do not support directory fsync.
                pass
        except BaseException:
            try:
                os.unlink(temporary)
            except FileNotFoundError:
                pass
            raise
        return digest

    def load(self) -> dict[str, Any]:
        try:
            envelope = json.loads(self.path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            raise
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise ValueError(f"checkpoint cannot be read: {exc}") from exc
        if not isinstance(envelope, dict) or envelope.get("envelope_schema") != _ENVELOPE_SCHEMA:
            raise ValueError("unsupported checkpoint envelope")
        payload = envelope.get("payload")
        if not isinstance(payload, dict):
            raise ValueError("checkpoint payload must be an object")
        actual = hashlib.sha256(_canonical(payload).encode("utf-8")).hexdigest()
        if envelope.get("payload_sha256") != actual:
            raise ValueError("checkpoint payload checksum mismatch")
        return payload
