#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.7 media boundary: immutable binary artifacts and independent media QA.

This module deliberately keeps binary payloads out of runtime_v06's JSON registry.
The runtime stores only the returned JSON descriptors; bytes live in a content-
addressed store. Provider adapters are capability-bound and fail closed.
stdlib only.
"""
from __future__ import annotations

import hashlib
import json
import mimetypes
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Callable


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


class BinaryArtifactStore:
    """Immutable content-addressed file store with atomic publication."""

    def __init__(self, root: str | Path):
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def put_file(self, source: str | Path, *, artifact_type: str,
                 producer: str, inputs: dict[str, str] | None = None,
                 media_type: str | None = None) -> dict:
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
                os.replace(temp, target)
            finally:
                if temp.exists():
                    temp.unlink()
        descriptor = {
            "schema": "GENESIS-BINARY-ARTIFACT-1",
            "artifact_id": checksum,
            "artifact_type": artifact_type,
            "uri": str(relative).replace("\\", "/"),
            "sha256": checksum,
            "size_bytes": target.stat().st_size,
            "media_type": media_type or mimetypes.guess_type(src.name)[0] or "application/octet-stream",
            "producer": producer,
            "inputs": dict(inputs or {}),
        }
        # Sidecar describes content only. Producer/input provenance belongs to
        # each runtime descriptor, because identical bytes may have multiple producers.
        sidecar = target.with_suffix(target.suffix + ".json")
        stable_metadata = {
            "schema": "GENESIS-BINARY-CONTENT-1",
            "sha256": checksum,
            "size_bytes": target.stat().st_size,
            "media_type": descriptor["media_type"],
        }
        encoded = json.dumps(stable_metadata, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
        if sidecar.exists():
            if sidecar.read_text(encoding="utf-8") != encoded:
                raise ValueError("immutable artifact metadata conflict")
        else:
            temp_sidecar = sidecar.with_suffix(sidecar.suffix + ".tmp")
            temp_sidecar.write_text(encoded, encoding="utf-8")
            os.replace(temp_sidecar, sidecar)
        return descriptor

    def verify(self, descriptor: dict) -> bool:
        if descriptor.get("schema") != "GENESIS-BINARY-ARTIFACT-1":
            return False
        relative = Path(str(descriptor.get("uri", "")))
        if relative.is_absolute() or ".." in relative.parts:
            return False
        path = (self.root / relative).resolve()
        if self.root not in path.parents or not path.is_file():
            return False
        return (path.stat().st_size == descriptor.get("size_bytes")
                and sha256_file(path) == descriptor.get("sha256") == descriptor.get("artifact_id"))


class CommandMediaWorker:
    """Run an explicitly configured provider command and publish its output file.

    Command tokens support {input}, {output}, {text}, {prompt}, {voice}, {size}.
    No shell is used. The command must be supplied by trusted deployment config.
    """

    def __init__(self, command: list[str], store: BinaryArtifactStore, *,
                 output_name: str, artifact_type: str, producer: str,
                 timeout_seconds: int = 900):
        if not command or not all(isinstance(x, str) and x for x in command):
            raise ValueError("provider command must be a non-empty string list")
        if timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive")
        self.command = list(command)
        self.store = store
        self.output_name = output_name
        self.artifact_type = artifact_type
        self.producer = producer
        self.timeout_seconds = timeout_seconds

    def __call__(self, inputs: dict) -> dict:
        if not isinstance(inputs, dict):
            raise TypeError("media worker input must be an object")
        filename = Path(str(inputs.get("filename", "output.bin"))).name
        if not filename:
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
            command = [token.format_map(values) for token in self.command]
            if not any("{output}" in token for token in self.command):
                raise ValueError("provider command must declare an {output} destination")
            completed = subprocess.run(command, capture_output=True, text=True,
                                       timeout=self.timeout_seconds, check=False)
            if completed.returncode != 0:
                raise RuntimeError(f"provider failed ({completed.returncode}): {completed.stderr[-2000:]}")
            descriptor = self.store.put_file(
                output, artifact_type=self.artifact_type, producer=self.producer,
                inputs={k: str(v) for k, v in inputs.get("input_artifacts", {}).items()},
            )
            return {self.output_name: descriptor}


def verify_media(path: str | Path, *, ffprobe: str = "ffprobe",
                 require_video: bool = True, require_audio: bool = False,
                 min_duration: float = 0.1) -> dict:
    """Independent structural QC; does not claim aesthetic or editorial acceptance."""
    media = Path(path)
    if not media.is_file() or media.stat().st_size == 0:
        raise ValueError("media file is missing or empty")
    proc = subprocess.run(
        [ffprobe, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(media)],
        capture_output=True, text=True, timeout=60, check=False,
    )
    if proc.returncode:
        raise RuntimeError(f"ffprobe failed: {proc.stderr[-2000:]}")
    data = json.loads(proc.stdout)
    streams = data.get("streams", [])
    video = [s for s in streams if s.get("codec_type") == "video"]
    audio = [s for s in streams if s.get("codec_type") == "audio"]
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


def image_worker(store: BinaryArtifactStore, command: list[str] | None = None) -> CommandMediaWorker:
    """T2I adapter. Default command matches the existing z-ai CLI used by the video engine."""
    return CommandMediaWorker(
        command or ["z-ai", "image", "-p", "{prompt}", "-o", "{output}", "-s", "{size}"],
        store, output_name="image", artifact_type="image", producer="t2i-provider",
    )


def tts_worker(store: BinaryArtifactStore, command: list[str]) -> CommandMediaWorker:
    """TTS adapter; provider is injected, never guessed or silently substituted."""
    return CommandMediaWorker(command, store, output_name="audio",
                              artifact_type="audio", producer="tts-provider")


def video_worker(store: BinaryArtifactStore, command: list[str]) -> CommandMediaWorker:
    """Video/renderer adapter; command must produce the requested output file."""
    return CommandMediaWorker(command, store, output_name="video",
                              artifact_type="video", producer="video-provider")


def register_media_workers(registry, store: BinaryArtifactStore, *,
                           tts_command: list[str] | None = None,
                           video_command: list[str] | None = None) -> dict[str, str]:
    """Bind available providers to GENESIS WorkerRegistry; absent providers stay absent."""
    registered = {}
    registry.register("media.image.generate", image_worker(store), version="z-ai-cli-v1")
    registered["media.image.generate"] = "z-ai-cli-v1"
    if tts_command:
        registry.register("media.audio.synthesize", tts_worker(store, tts_command),
                          version="configured-tts-command-v1")
        registered["media.audio.synthesize"] = "configured-tts-command-v1"
    if video_command:
        registry.register("media.video.render", video_worker(store, video_command),
                          version="configured-video-command-v1")
        registered["media.video.render"] = "configured-video-command-v1"
    return registered
