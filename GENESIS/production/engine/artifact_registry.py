"""Append-only, content-addressed artifact version registry for GENESIS."""
from __future__ import annotations
import hashlib
import json
from typing import Any, Mapping

def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))

class ArtifactRegistry:
    """Stores immutable artifact versions and verifiable provenance records."""
    def __init__(self) -> None:
        self._versions: dict[str, dict[str, Any]] = {}
        self._events: list[dict[str, Any]] = []

    @property
    def events(self) -> tuple[dict[str, Any], ...]:
        return tuple(dict(event) for event in self._events)

    def publish(self, artifact_id: str, content: bytes, *, source_item: str,
                producer: str, commit: str, parents: list[str] | None = None,
                media_type: str = "application/octet-stream") -> dict[str, Any]:
        if not artifact_id.strip() or not source_item.strip() or not producer.strip() or not commit.strip():
            raise ValueError("artifact_id, source_item, producer and commit are required")
        if not isinstance(content, bytes):
            raise TypeError("artifact content must be bytes")
        if not media_type.strip():
            raise ValueError("media_type is required")
        parent_ids = list(parents or [])
        if len(parent_ids) != len(set(parent_ids)):
            raise ValueError("duplicate parent artifact references")
        for parent in parent_ids:
            if not self.has_version(parent):
                raise ValueError(f"unknown parent artifact version: {parent}")
        digest = hashlib.sha256(content).hexdigest()
        versions = self._versions.setdefault(artifact_id, {})
        if digest in versions:
            existing = versions[digest]
            if existing["source_item"] != source_item or existing["producer"] != producer:
                raise ValueError("identical content already registered with different provenance")
            return dict(existing)
        version = {
            "artifact_id": artifact_id, "sha256": digest, "version": len(versions) + 1,
            "source_item": source_item, "producer": producer, "commit": commit,
            "parents": parent_ids, "media_type": media_type, "size_bytes": len(content),
        }
        self._append("ARTIFACT_VERSION_PUBLISHED", version)
        versions[digest] = version
        return dict(version)

    def has_version(self, reference: str) -> bool:
        return any(reference in versions for versions in self._versions.values())

    def get(self, artifact_id: str, sha256: str | None = None) -> dict[str, Any]:
        versions = self._versions.get(artifact_id)
        if not versions:
            raise KeyError(artifact_id)
        if sha256 is None:
            return dict(next(reversed(versions.values())))
        if sha256 not in versions:
            raise KeyError(f"{artifact_id}@{sha256}")
        return dict(versions[sha256])

    def history(self, artifact_id: str) -> list[dict[str, Any]]:
        return [dict(row) for row in self._versions.get(artifact_id, {}).values()]

    def verify(self) -> bool:
        previous = "0" * 64
        for index, event in enumerate(self._events, 1):
            body = {key: event[key] for key in ("sequence", "type", "payload", "previous_hash")}
            if body["sequence"] != index or body["previous_hash"] != previous:
                return False
            digest = hashlib.sha256(_canonical(body).encode("utf-8")).hexdigest()
            if event["hash"] != digest:
                return False
            previous = digest
        return True

    def export_jsonl(self) -> str:
        return "".join(_canonical(event) + "\n" for event in self._events)

    def _append(self, event_type: str, payload: Mapping[str, Any]) -> None:
        previous = self._events[-1]["hash"] if self._events else "0" * 64
        body = {"sequence": len(self._events) + 1, "type": event_type,
                "payload": dict(payload), "previous_hash": previous}
        digest = hashlib.sha256(_canonical(body).encode("utf-8")).hexdigest()
        self._events.append({**body, "hash": digest})

    def checkpoint(self) -> dict[str, Any]:
        """Return a JSON-serializable snapshot of versions and their event chain."""
        return {
            "schema_version": 1,
            "versions": [
                dict(version)
                for artifact_id in sorted(self._versions)
                for version in self._versions[artifact_id].values()
            ],
            "events": [dict(event) for event in self._events],
        }

    @classmethod
    def from_checkpoint(cls, data: Mapping[str, Any]) -> "ArtifactRegistry":
        """Restore only when versions match a valid append-only publication log."""
        if not isinstance(data, Mapping) or data.get("schema_version") != 1:
            raise ValueError("unsupported artifact registry checkpoint schema_version")
        rows, events = data.get("versions"), data.get("events")
        if not isinstance(rows, list) or not isinstance(events, list):
            raise ValueError("artifact registry checkpoint requires versions and events lists")
        registry = cls()
        previous = "0" * 64
        published = []
        for index, event in enumerate(events, 1):
            if not isinstance(event, Mapping):
                raise ValueError("invalid artifact registry event")
            try:
                body = {key: event[key] for key in ("sequence", "type", "payload", "previous_hash")}
            except KeyError as exc:
                raise ValueError("incomplete artifact registry event") from exc
            if body["sequence"] != index or body["previous_hash"] != previous:
                raise ValueError("artifact registry event chain sequence mismatch")
            digest = hashlib.sha256(_canonical(body).encode("utf-8")).hexdigest()
            if event.get("hash") != digest:
                raise ValueError("artifact registry event hash mismatch")
            if body["type"] != "ARTIFACT_VERSION_PUBLISHED" or not isinstance(body["payload"], dict):
                raise ValueError("unsupported artifact registry event")
            published.append(body["payload"])
            previous = digest
            registry._events.append({**body, "hash": digest})
        if len(rows) != len(published):
            raise ValueError("artifact registry versions do not match event history")
        for version, event_version in zip(rows, published):
            if not isinstance(version, Mapping) or dict(version) != event_version:
                raise ValueError("artifact registry version/event mismatch")
            artifact_id = version.get("artifact_id")
            digest = version.get("sha256")
            if not isinstance(artifact_id, str) or not isinstance(digest, str):
                raise ValueError("artifact registry version has invalid identity")
            versions = registry._versions.setdefault(artifact_id, {})
            if digest in versions or version.get("version") != len(versions) + 1:
                raise ValueError("artifact registry version sequence is invalid")
            if len(digest) != 64 or any(char not in "0123456789abcdef" for char in digest):
                raise ValueError("artifact registry version has invalid sha256")
            versions[digest] = dict(version)
        if not registry.verify():
            raise ValueError("artifact registry event chain verification failed")
        return registry
