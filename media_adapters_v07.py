#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.7 media boundary: immutable binary artifacts and independent media QA.

Binary payloads stay outside runtime_v06's JSON registry. Runtime artifacts carry
verified descriptors; media workers resolve those descriptors to immutable files.
Provider commands are explicit, capability-bound and executed without a shell.
stdlib only.
"""
from __future__ import annotations

import errno
import hashlib
import json
import mimetypes
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path


BINARY_SCHEMA = "GENESIS-BINARY-ARTIFACT-1"

# Published masters must carry the container extension of their artifact type.
# Explicit inputs["filename"] still wins when a provider needs a specific name.
DEFAULT_OUTPUT_NAMES = {
    "image": "output.png",
    "video": "output.mp4",
    "audio": "output.wav",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _fsync_directory(path: Path) -> None:
    """Persist directory-entry changes; ignore only explicit unsupported cases."""
    if os.name == "nt":
        # Python's portable os.open/os.fsync interface does not expose a
        # directory handle suitable for fsync on Windows.
        return
    unsupported = {
        errno.EINVAL,
        getattr(errno, "ENOTSUP", errno.EINVAL),
        getattr(errno, "EOPNOTSUPP", errno.EINVAL),
        getattr(errno, "ENOSYS", errno.EINVAL),
    }
    flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
    try:
        fd = os.open(path, flags)
    except OSError as exc:
        if exc.errno in unsupported:
            return
        raise
    try:
        try:
            os.fsync(fd)
        except OSError as exc:
            if exc.errno not in unsupported:
                raise
    finally:
        os.close(fd)


def _fsync_file(path: Path) -> None:
    """Flush file contents before publishing its directory entry."""
    with path.open("rb+") as stream:
        os.fsync(stream.fileno())


class BinaryArtifactStore:
    """Immutable content-addressed file store with atomic publication."""

    def __init__(self, root: str | Path):
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def put_file(self, source: str | Path, *, artifact_type: str,
                 producer: str, inputs: dict[str, str] | None = None,
                 media_type: str | None = None) -> dict:
        if not artifact_type.strip() or not producer.strip():
            raise ValueError("artifact_type and producer are required")
        src = Path(source).resolve()
        if not src.is_file() or src.stat().st_size == 0:
            raise ValueError("binary artifact source must be a non-empty regular file")
        checksum = sha256_file(src)
        suffix = src.suffix.lower()[:16]
        relative = Path(checksum[:2]) / f"{checksum}{suffix}"
        target = self.root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            if sha256_file(target) != checksum:
                raise ValueError("content-address collision or corrupted stored artifact")
        else:
            fd, temp_name = tempfile.mkstemp(prefix=".artifact-", dir=str(target.parent))
            os.close(fd)
            temp = Path(temp_name)
            try:
                shutil.copyfile(src, temp)
                if sha256_file(temp) != checksum:
                    raise IOError("artifact changed while being copied")
                _fsync_file(temp)
                os.replace(temp, target)
                _fsync_directory(target.parent)
            finally:
                if temp.exists():
                    temp.unlink()
        media = media_type or mimetypes.guess_type(src.name)[0] or "application/octet-stream"
        descriptor = {
            "schema": BINARY_SCHEMA,
            "artifact_id": checksum,
            "artifact_type": artifact_type,
            "uri": str(relative).replace("\\", "/"),
            "sha256": checksum,
            "size_bytes": target.stat().st_size,
            "media_type": media,
            "producer": producer,
            "inputs": dict(inputs or {}),
        }
        # The sidecar describes content only; provenance belongs to each descriptor.
        sidecar = target.with_suffix(target.suffix + ".json")
        stable_metadata = {
            "schema": "GENESIS-BINARY-CONTENT-1",
            "sha256": checksum,
            "size_bytes": target.stat().st_size,
            "media_type": media,
        }
        encoded = json.dumps(stable_metadata, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
        if sidecar.exists():
            if sidecar.read_text(encoding="utf-8") != encoded:
                raise ValueError("immutable artifact metadata conflict")
        else:
            # A fixed ".tmp" name races when independent workers publish the same
            # content concurrently. Use a unique sibling, flush it, then atomically
            # replace the sidecar; the stable bytes are identical for this digest.
            fd, temp_name = tempfile.mkstemp(
                prefix=".artifact-metadata-", dir=str(sidecar.parent)
            )
            temp_sidecar = Path(temp_name)
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as stream:
                    stream.write(encoded)
                    stream.flush()
                    os.fsync(stream.fileno())
                os.replace(temp_sidecar, sidecar)
                _fsync_directory(sidecar.parent)
            finally:
                if temp_sidecar.exists():
                    temp_sidecar.unlink()
        return descriptor

    def resolve(self, descriptor: dict) -> Path:
        """Return a local path only after descriptor, containment and content checks."""
        if not isinstance(descriptor, dict) or descriptor.get("schema") != BINARY_SCHEMA:
            raise ValueError("unsupported binary artifact descriptor")
        relative = Path(str(descriptor.get("uri", "")))
        if relative.is_absolute() or ".." in relative.parts or not relative.parts:
            raise ValueError("unsafe binary artifact URI")
        path = (self.root / relative).resolve()
        if self.root not in path.parents or not path.is_file():
            raise ValueError("binary artifact is missing or outside the store")
        if (path.stat().st_size != descriptor.get("size_bytes")
                or sha256_file(path) != descriptor.get("sha256")
                or descriptor.get("sha256") != descriptor.get("artifact_id")):
            raise ValueError("binary artifact integrity check failed")
        return path

    def verify(self, descriptor: dict) -> bool:
        try:
            self.resolve(descriptor)
            return True
        except (OSError, TypeError, ValueError):
            return False


class CommandMediaWorker:
    """Run a trusted provider command and publish its output file.

    Supported placeholders: {input}, {input_<artifact-name>}, {output},
    {text}, {prompt}, {voice}, {size}. No shell is used.
    """

    def __init__(self, command: list[str], store: BinaryArtifactStore, *,
                 output_name: str, artifact_type: str, producer: str,
                 timeout_seconds: int = 900):
        if not command or not all(isinstance(x, str) and x for x in command):
            raise ValueError("provider command must be a non-empty string list")
        if timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive")
        if not output_name.strip() or not artifact_type.strip() or not producer.strip():
            raise ValueError("output_name, artifact_type and producer are required")
        self.command = list(command)
        self.store = store
        self.output_name = output_name
        self.artifact_type = artifact_type
        self.producer = producer
        self.timeout_seconds = timeout_seconds

    def __call__(self, inputs: dict) -> dict:
        if not isinstance(inputs, dict):
            raise TypeError("media worker input must be an object")
        default_name = DEFAULT_OUTPUT_NAMES.get(self.artifact_type, "output.bin")
        filename = Path(str(inputs.get("filename", default_name))).name
        if not filename or filename in {".", ".."}:
            raise ValueError("filename must be a non-empty basename")
        with tempfile.TemporaryDirectory(prefix="genesis-media-") as workdir:
            output = Path(workdir) / filename
            values = {
                "input": str(inputs.get("input_path", "")),
                "output": str(output),
                "text": str(inputs.get("text", "")),
                "prompt": str(inputs.get("prompt", "")),
                "voice": str(inputs.get("voice", "")),
                "size": str(inputs.get("size", "1344x768")),
            }
            parent_ids = {}
            for name, value in inputs.items():
                if isinstance(value, dict) and value.get("schema") == BINARY_SCHEMA:
                    path = self.store.resolve(value)
                    if not re.fullmatch(r"[A-Za-z0-9_]+", name):
                        raise ValueError(f"unsafe artifact input name: {name}")
                    values[f"input_{name}"] = str(path)
                    if not values["input"]:
                        values["input"] = str(path)
                    parent_ids[name] = value["artifact_id"]
            # Replace only known placeholders. Literal braces in provider code remain untouched.
            pattern = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")
            command = [
                pattern.sub(lambda match: values.get(match.group(1), match.group(0)), token)
                for token in self.command
            ]
            if not any("{output}" in token for token in self.command):
                raise ValueError("provider command must declare an {output} destination")
            try:
                completed = subprocess.run(
                    command, capture_output=True, text=True,
                    timeout=self.timeout_seconds, check=False,
                )
            except subprocess.TimeoutExpired:
                # TimeoutExpired carries cmd/stdout/stderr; do not persist that payload.
                raise RuntimeError(
                    f"provider timed out after {self.timeout_seconds}s; captured output omitted"
                ) from None
            stdout_bytes = len((completed.stdout or "").encode("utf-8"))
            stderr_bytes = len((completed.stderr or "").encode("utf-8"))
            if completed.returncode != 0:
                raise RuntimeError(
                    f"provider failed (exit={completed.returncode}, "
                    f"stdout_bytes={stdout_bytes}, stderr_bytes={stderr_bytes}); "
                    "raw output omitted to protect prompts and credentials"
                )
            descriptor = self.store.put_file(
                output, artifact_type=self.artifact_type, producer=self.producer,
                inputs=parent_ids,
            )
            return {self.output_name: descriptor}


def verify_media(path: str | Path, *, ffprobe: str = "ffprobe",
                 require_video: bool = True, require_audio: bool = False,
                 min_duration: float = 0.1) -> dict:
    """Independent structural QC; not an aesthetic or editorial acceptance verdict."""
    if min_duration < 0:
        raise ValueError("min_duration must be non-negative")
    media = Path(path)
    if not media.is_file() or media.stat().st_size == 0:
        raise ValueError("media file is missing or empty")
    try:
        proc = subprocess.run(
            [ffprobe, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(media)],
            capture_output=True, text=True, timeout=60, check=False,
        )
    except subprocess.TimeoutExpired:
        raise RuntimeError("ffprobe timed out after 60s; captured output omitted") from None
    if proc.returncode:
        stderr_bytes = len((proc.stderr or "").encode("utf-8"))
        raise RuntimeError(
            f"ffprobe failed (exit={proc.returncode}, stderr_bytes={stderr_bytes}); "
            "raw output omitted"
        )
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        # JSONDecodeError retains the entire stdout document in ``doc``; suppress it.
        raise ValueError("ffprobe returned invalid JSON; raw output omitted") from None
    streams = data.get("streams", [])
    if not isinstance(streams, list):
        raise ValueError("ffprobe streams must be a list")
    video = [s for s in streams if isinstance(s, dict) and s.get("codec_type") == "video"]
    audio = [s for s in streams if isinstance(s, dict) and s.get("codec_type") == "audio"]
    duration = float(data.get("format", {}).get("duration", 0) or 0)
    failures = []
    if require_video and not video:
        failures.append("missing video stream")
    if require_audio and not audio:
        failures.append("missing audio stream")
    if duration < min_duration:
        failures.append(f"duration {duration} below minimum {min_duration}")
    if video and (int(video[0].get("width", 0)) <= 0 or int(video[0].get("height", 0)) <= 0):
        failures.append("invalid video dimensions")
    return {
        "schema": "GENESIS-MEDIA-QA-1",
        "status": "PASS" if not failures else "FAIL",
        "path": str(media.resolve()),
        "size_bytes": media.stat().st_size,
        "duration_seconds": duration,
        "video_streams": len(video),
        "audio_streams": len(audio),
        "failures": failures,
        "evidence": "ffprobe",
    }


class StructuralMediaQAWorker:
    """Separate runtime capability: validates a stored media artifact independently."""

    def __init__(self, store: BinaryArtifactStore, *, ffprobe: str = "ffprobe",
                 require_video: bool = True, require_audio: bool = False,
                 min_duration: float = 0.1):
        self.store = store
        self.ffprobe = ffprobe
        self.require_video = require_video
        self.require_audio = require_audio
        self.min_duration = min_duration

    def __call__(self, inputs: dict) -> dict:
        if not isinstance(inputs, dict):
            raise TypeError("media QA input must be an object")
        candidates = [
            (name, value) for name, value in inputs.items()
            if isinstance(value, dict) and value.get("schema") == BINARY_SCHEMA
        ]
        if len(candidates) != 1:
            raise ValueError("media QA requires exactly one binary artifact descriptor")
        name, descriptor = candidates[0]
        path = self.store.resolve(descriptor)
        report = verify_media(
            path, ffprobe=self.ffprobe, require_video=self.require_video,
            require_audio=self.require_audio, min_duration=self.min_duration,
        )
        report["artifact_id"] = descriptor["artifact_id"]
        report["artifact_type"] = descriptor.get("artifact_type")
        # The registered QA evidence identifies the file by content hash.
        # Absolute paths are run-scoped and would break reproducible manifests.
        report.pop("path", None)
        return {"media_qa": report}


def image_worker(store: BinaryArtifactStore, command: list[str] | None = None) -> CommandMediaWorker:
    """T2I adapter matching the existing z-ai image CLI."""
    return CommandMediaWorker(
        command or ["z-ai", "image", "-p", "{prompt}", "-o", "{output}", "-s", "{size}"],
        store, output_name="image", artifact_type="image", producer="t2i-provider",
    )


def tts_worker(store: BinaryArtifactStore, command: list[str]) -> CommandMediaWorker:
    """TTS provider is injected; availability is never guessed or silently substituted."""
    return CommandMediaWorker(command, store, output_name="audio",
                              artifact_type="audio", producer="tts-provider")


def video_worker(store: BinaryArtifactStore, command: list[str]) -> CommandMediaWorker:
    """Video/renderer provider is injected and must produce the requested output file."""
    return CommandMediaWorker(command, store, output_name="video",
                              artifact_type="video", producer="video-provider")


def register_media_workers(registry, store: BinaryArtifactStore, *,
                           tts_command: list[str] | None = None,
                           video_command: list[str] | None = None,
                           ffprobe: str = "ffprobe") -> dict[str, str]:
    """Register only configured providers plus the independent structural QA worker."""
    registered = {}
    registry.register("media.image.generate", image_worker(store), version="z-ai-cli-v2")
    registered["media.image.generate"] = "z-ai-cli-v2"
    if tts_command:
        registry.register("media.audio.synthesize", tts_worker(store, tts_command),
                          version="configured-tts-command-v2")
        registered["media.audio.synthesize"] = "configured-tts-command-v2"
    if video_command:
        registry.register("media.video.render", video_worker(store, video_command),
                          version="configured-video-command-v2")
        registered["media.video.render"] = "configured-video-command-v2"
    registry.register(
        "media.qa.structural", StructuralMediaQAWorker(store, ffprobe=ffprobe),
        version="ffprobe-structural-v1",
    )
    registered["media.qa.structural"] = "ffprobe-structural-v1"
    return registered
