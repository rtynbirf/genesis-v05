#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.8 — production execution primitives over the v0.6/v0.7 contracts.

Additive layer: engine_v0_2, planner_v06, runtime_v06 and media_adapters_v07
are not modified. This module closes four declared v0.8 gaps in a verifiable
local form:

1. Shared-store locking — LockedBinaryArtifactStore serializes same-content
   publication across processes with flock.
2. Task leases — LeaseManager grants expiring, reclaimable leases so two
   executors cannot run the same task at once. Single-host primitive; no
   cross-host queue is claimed.
3. Independent visual QA — verify_visual / VisualMediaQAWorker analyse real
   decoded frames (ffprobe, blackdetect, freezedetect) instead of trusting
   provider reports; every backend error fails closed.
4. Release manifest — build_release_manifest / ReleaseManifestWorker gate a
   release on verified descriptors and PASSing QA reports, emitting a
   SHA-256 manifest body.

ffmpeg providers (frame, animatic, tone audio, mux) are real offline
producers used for end-to-end runs; they are honest stand-ins, not the
confirmed production T2I/TTS/video providers.
stdlib only; ffmpeg/ffprobe binaries are required for media paths.
"""
from __future__ import annotations

import fcntl  # POSIX stdlib; media production paths run on Linux CI/hosts
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path
from threading import Lock as _ThreadLock
from time import monotonic, sleep, time
from uuid import uuid4

from engine_v0_2 import digest
from media_adapters_v07 import (
    BINARY_SCHEMA,
    BinaryArtifactStore,
    CommandMediaWorker,
    StructuralMediaQAWorker,
    sha256_file,
)


SAFE_TASK_ID = re.compile(r"[A-Za-z0-9._-]+")
SAFE_PARAM_NAME = re.compile(r"[A-Za-z0-9_]+")


class FileLock:
    """Bounded-wait exclusive cross-process lock backed by fcntl.flock."""

    def __init__(self, path: str | Path, timeout_seconds: float = 30.0):
        if timeout_seconds < 0:
            raise ValueError("timeout_seconds must be non-negative")
        self._path = Path(path)
        self._timeout = timeout_seconds
        self._fd: int | None = None

    def acquire(self) -> "FileLock":
        self._path.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(self._path, os.O_RDWR | os.O_CREAT, 0o644)
        deadline = monotonic() + self._timeout
        while True:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                self._fd = fd
                return self
            except OSError:
                if monotonic() >= deadline:
                    os.close(fd)
                    raise TimeoutError(f"lock busy: {self._path}")
                sleep(0.01)

    def release(self) -> None:
        if self._fd is not None:
            fcntl.flock(self._fd, fcntl.LOCK_UN)
            os.close(self._fd)
            self._fd = None

    def __enter__(self) -> "FileLock":
        return self.acquire()

    def __exit__(self, exc_type, exc, tb) -> None:
        self.release()


class LockedBinaryArtifactStore(BinaryArtifactStore):
    """BinaryArtifactStore whose same-content publication is cross-process serialized.

    Two processes publishing identical content lock on the same checksum before
    the base class runs, so no concurrent replace/sidecar write is possible.
    Publication of different content stays naturally parallel (content-addressed).
    """

    def put_file(self, source, *, artifact_type, producer, inputs=None, media_type=None):
        src = Path(source).resolve()
        if not src.is_file() or src.stat().st_size == 0:
            raise ValueError("binary artifact source must be a non-empty regular file")
        checksum = sha256_file(src)
        lock_path = self.root / "locks" / checksum[:2] / f"{checksum}.lock"
        with FileLock(lock_path):
            return super().put_file(
                src, artifact_type=artifact_type, producer=producer,
                inputs=inputs, media_type=media_type,
            )


class LeaseManager:
    """Expiring task leases with atomic grant, renewal and stale reclaim.

    A lease file per task_id is guarded by flock; O_EXCL semantics are not
    needed because every mutation happens under the lock. Expired leases are
    reclaimable by any owner. This is a single-host primitive: it does not
    claim to be a distributed queue.
    """

    SCHEMA = "GENESIS-LEASE-1"

    def __init__(self, root: str | Path, *, default_ttl_seconds: float = 60.0,
                 clock=time):
        if default_ttl_seconds <= 0:
            raise ValueError("default_ttl_seconds must be positive")
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.default_ttl = float(default_ttl_seconds)
        self._clock = clock
        self._io_lock = _ThreadLock()

    @staticmethod
    def _task_id_check(task_id: str) -> str:
        if not isinstance(task_id, str) or not SAFE_TASK_ID.fullmatch(task_id) \
                or task_id in {".", ".."}:
            raise ValueError("task_id must be a safe single path segment")
        return task_id

    def _paths(self, task_id: str) -> tuple[Path, Path]:
        return self.root / f"{task_id}.lease.json", self.root / f"{task_id}.lease.lock"

    def _read(self, lease_path: Path) -> dict | None:
        if not lease_path.exists():
            return None
        try:
            lease = json.loads(lease_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise ValueError(f"corrupt lease file: {lease_path.name}") from exc
        if not isinstance(lease, dict) or lease.get("schema") != self.SCHEMA:
            raise ValueError(f"unsupported lease schema: {lease_path.name}")
        return lease

    def _write(self, lease_path: Path, lease: dict) -> None:
        fd, temp_name = tempfile.mkstemp(prefix=".lease-", dir=str(lease_path.parent))
        temp = Path(temp_name)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as stream:
                stream.write(json.dumps(lease, ensure_ascii=False, sort_keys=True) + "\n")
            os.replace(temp, lease_path)
        finally:
            if temp.exists():
                temp.unlink()

    def acquire(self, task_id: str, owner: str,
                ttl_seconds: float | None = None) -> dict | None:
        self._task_id_check(task_id)
        if not isinstance(owner, str) or not owner.strip():
            raise ValueError("owner is required")
        ttl = self.default_ttl if ttl_seconds is None else float(ttl_seconds)
        if ttl <= 0:
            raise ValueError("ttl_seconds must be positive")
        lease_path, lock_path = self._paths(task_id)
        now = self._clock()
        with self._io_lock, FileLock(lock_path, timeout_seconds=10.0):
            current = self._read(lease_path)
            if current is not None and float(current.get("expires_at", 0)) > now:
                return None
            lease = {
                "schema": self.SCHEMA,
                "task_id": task_id,
                "owner": owner,
                "token": uuid4().hex,
                "granted_at": now,
                "expires_at": now + ttl,
            }
            self._write(lease_path, lease)
            return lease

    def renew(self, task_id: str, token: str, ttl_seconds: float) -> dict | None:
        self._task_id_check(task_id)
        if not isinstance(token, str) or not token.strip() or ttl_seconds <= 0:
            raise ValueError("token is required and ttl_seconds must be positive")
        lease_path, lock_path = self._paths(task_id)
        now = self._clock()
        with self._io_lock, FileLock(lock_path, timeout_seconds=10.0):
            current = self._read(lease_path)
            if current is None or current.get("token") != token \
                    or float(current.get("expires_at", 0)) <= now:
                return None
            current["expires_at"] = now + float(ttl_seconds)
            self._write(lease_path, current)
            return current

    def release(self, task_id: str, token: str) -> bool:
        self._task_id_check(task_id)
        lease_path, lock_path = self._paths(task_id)
        with self._io_lock, FileLock(lock_path, timeout_seconds=10.0):
            current = self._read(lease_path)
            if current is None or current.get("token") != token:
                return False
            lease_path.unlink()
            return True

    def peek(self, task_id: str) -> dict | None:
        self._task_id_check(task_id)
        lease_path, _ = self._paths(task_id)
        now = self._clock()
        with self._io_lock:
            lease = self._read(lease_path)
        if lease is None:
            return None
        lease["expired"] = float(lease.get("expires_at", 0)) <= now
        return lease


def verify_visual(path: str | Path, *, ffmpeg: str = "ffmpeg", ffprobe: str = "ffprobe",
                  max_black_ratio: float = 0.5, max_freeze_ratio: float = 0.5,
                  min_duration: float = 0.2, black_min_duration: float = 0.1,
                  freeze_noise: float = 0.009, freeze_min_duration: float = 0.5) -> dict:
    """Independent frame-level QC on decoded pixels; fails closed on backend errors.

    Black ratio and freeze ratio are measured by ffmpeg blackdetect/freezedetect
    over the real bitstream. This is structural evidence, not an aesthetic verdict.
    """
    for name, value in (("max_black_ratio", max_black_ratio),
                        ("max_freeze_ratio", max_freeze_ratio),
                        ("black_min_duration", black_min_duration),
                        ("freeze_noise", freeze_noise),
                        ("freeze_min_duration", freeze_min_duration)):
        if value < 0:
            raise ValueError(f"{name} must be non-negative")
    if min_duration < 0:
        raise ValueError("min_duration must be non-negative")
    media = Path(path)
    if not media.is_file() or media.stat().st_size == 0:
        raise ValueError("media file is missing or empty")

    probe = subprocess.run(
        [ffprobe, "-v", "error", "-show_streams", "-show_format", "-of", "json",
         str(media)],
        capture_output=True, text=True, timeout=120, check=False,
    )
    if probe.returncode:
        raise RuntimeError(f"ffprobe failed: {probe.stderr[-2000:]}")
    try:
        data = json.loads(probe.stdout)
    except json.JSONDecodeError as exc:
        raise ValueError("ffprobe returned invalid JSON") from exc
    streams = data.get("streams", [])
    video = [s for s in streams if isinstance(s, dict) and s.get("codec_type") == "video"]
    audio = [s for s in streams if isinstance(s, dict) and s.get("codec_type") == "audio"]
    duration = float(data.get("format", {}).get("duration", 0) or 0)

    failures = []
    if not video:
        failures.append("missing video stream")
    if duration < min_duration:
        failures.append(f"duration {duration} below minimum {min_duration}")

    black_intervals: list[dict] = []
    freeze_intervals: list[dict] = []
    if video and duration >= min_duration:
        black_intervals = _run_detector(
            ffmpeg, media,
            f"blackdetect=d={black_min_duration}:pix_th=0.10",
            r"black_start:([0-9.]+)\s+black_end:([0-9.]+)\s+black_duration:([0-9.]+)",
            _black_tuple,
        )
        freeze_intervals = _run_freeze_detector(ffmpeg, media, duration, freeze_noise,
                                                freeze_min_duration)
        black_ratio = (sum(i["duration_seconds"] for i in black_intervals) / duration
                       if duration else 1.0)
        freeze_ratio = (sum(i["duration_seconds"] for i in freeze_intervals) / duration
                        if duration else 1.0)
        if black_ratio > max_black_ratio:
            failures.append(
                f"black_ratio {black_ratio:.3f} exceeds maximum {max_black_ratio}"
            )
        if freeze_ratio > max_freeze_ratio:
            failures.append(
                f"freeze_ratio {freeze_ratio:.3f} exceeds maximum {max_freeze_ratio}"
            )
    else:
        black_ratio = 1.0 if video else None
        freeze_ratio = 1.0 if video else None

    return {
        "schema": "GENESIS-VISUAL-QA-1",
        "status": "PASS" if not failures else "FAIL",
        "path": str(media.resolve()),
        "size_bytes": media.stat().st_size,
        "duration_seconds": duration,
        "video_streams": len(video),
        "audio_streams": len(audio),
        "black_ratio": black_ratio,
        "freeze_ratio": freeze_ratio,
        "black_intervals": black_intervals,
        "freeze_intervals": freeze_intervals,
        "thresholds": {
            "max_black_ratio": max_black_ratio,
            "max_freeze_ratio": max_freeze_ratio,
            "min_duration": min_duration,
            "black_min_duration": black_min_duration,
            "freeze_noise": freeze_noise,
            "freeze_min_duration": freeze_min_duration,
        },
        "failures": failures,
        "evidence": ["ffprobe", "blackdetect", "freezedetect"],
    }


def _black_tuple(match: re.Match) -> dict:
    start, end, span = float(match.group(1)), float(match.group(2)), float(match.group(3))
    return {"start_seconds": start, "end_seconds": end, "duration_seconds": span}


def _run_detector(ffmpeg: str, media: Path, filter_graph: str, pattern: str,
                  to_record) -> list[dict]:
    completed = subprocess.run(
        [ffmpeg, "-hide_banner", "-nostdin", "-i", str(media), "-vf", filter_graph,
         "-an", "-f", "null", "-"],
        capture_output=True, text=True, timeout=300, check=False,
    )
    if completed.returncode != 0:
        raise RuntimeError(
            f"ffmpeg detector failed ({completed.returncode}): {completed.stderr[-2000:]}"
        )
    records = []
    for line in completed.stderr.splitlines():
        match = re.search(pattern, line)
        if match:
            records.append(to_record(match))
    return records


def _run_freeze_detector(ffmpeg: str, media: Path, duration: float,
                         freeze_noise: float, freeze_min_duration: float) -> list[dict]:
    """freezedetect logs freeze_start when a freeze begins; freeze_end only when it
    stops. A freeze lasting to end-of-file must be closed at media duration."""
    completed = subprocess.run(
        [ffmpeg, "-hide_banner", "-nostdin", "-i", str(media), "-vf",
         f"freezedetect=n={freeze_noise}:d={freeze_min_duration}", "-an", "-f", "null", "-"],
        capture_output=True, text=True, timeout=300, check=False,
    )
    if completed.returncode != 0:
        raise RuntimeError(
            f"ffmpeg detector failed ({completed.returncode}): {completed.stderr[-2000:]}"
        )
    intervals: list[dict] = []
    open_start: float | None = None
    for line in completed.stderr.splitlines():
        match = re.search(r"freeze_start:\s*([0-9.]+)", line)
        if match:
            open_start = float(match.group(1))
            continue
        match = re.search(r"freeze_end:\s*([0-9.]+)", line)
        if match is not None and open_start is not None:
            end = float(match.group(1))
            intervals.append({"start_seconds": open_start, "end_seconds": end,
                              "duration_seconds": round(end - open_start, 6)})
            open_start = None
    if open_start is not None:
        intervals.append({"start_seconds": open_start, "end_seconds": duration,
                          "duration_seconds": round(duration - open_start, 6)})
    return intervals


class VisualMediaQAWorker:
    """Separate runtime capability: independent visual QC of a stored media artifact."""

    def __init__(self, store: BinaryArtifactStore, *, ffmpeg: str = "ffmpeg",
                 ffprobe: str = "ffprobe", max_black_ratio: float = 0.5,
                 max_freeze_ratio: float = 0.5, min_duration: float = 0.2,
                 black_min_duration: float = 0.1, freeze_noise: float = 0.009,
                 freeze_min_duration: float = 0.5):
        self.store = store
        self.ffmpeg = ffmpeg
        self.ffprobe = ffprobe
        self.max_black_ratio = max_black_ratio
        self.max_freeze_ratio = max_freeze_ratio
        self.min_duration = min_duration
        self.black_min_duration = black_min_duration
        self.freeze_noise = freeze_noise
        self.freeze_min_duration = freeze_min_duration

    def __call__(self, inputs: dict) -> dict:
        if not isinstance(inputs, dict):
            raise TypeError("visual QA input must be an object")
        candidates = [
            (name, value) for name, value in inputs.items()
            if isinstance(value, dict) and value.get("schema") == BINARY_SCHEMA
        ]
        if len(candidates) != 1:
            raise ValueError("visual QA requires exactly one binary artifact descriptor")
        name, descriptor = candidates[0]
        path = self.store.resolve(descriptor)
        report = verify_visual(
            path, ffmpeg=self.ffmpeg, ffprobe=self.ffprobe,
            max_black_ratio=self.max_black_ratio,
            max_freeze_ratio=self.max_freeze_ratio,
            min_duration=self.min_duration,
            black_min_duration=self.black_min_duration,
            freeze_noise=self.freeze_noise,
            freeze_min_duration=self.freeze_min_duration,
        )
        report["artifact_id"] = descriptor["artifact_id"]
        report["artifact_type"] = descriptor.get("artifact_type")
        return {"visual_qa": report}


def build_release_manifest(store: BinaryArtifactStore, descriptors: dict[str, dict],
                           *, release_name: str) -> dict:
    """Fail-closed release manifest: every descriptor must verify against the store."""
    if not isinstance(release_name, str) or not release_name.strip():
        raise ValueError("release_name is required")
    if not isinstance(descriptors, dict) or not descriptors:
        raise ValueError("release requires at least one artifact descriptor")
    for name, descriptor in descriptors.items():
        if not (isinstance(descriptor, dict) and descriptor.get("schema") == BINARY_SCHEMA):
            raise ValueError(f"release input '{name}' is not a binary artifact descriptor")
        if not SAFE_PARAM_NAME.fullmatch(str(name)):
            raise ValueError(f"unsafe release entry name: {name}")
        if not store.verify(descriptor):
            raise ValueError(
                f"release blocked: descriptor '{name}' failed store verification"
            )
    entries = []
    for name in sorted(descriptors):
        descriptor = descriptors[name]
        entries.append({
            "name": name,
            "artifact_id": descriptor["artifact_id"],
            "artifact_type": descriptor.get("artifact_type"),
            "sha256": descriptor["sha256"],
            "size_bytes": descriptor["size_bytes"],
            "media_type": descriptor.get("media_type"),
            "uri": descriptor.get("uri"),
        })
    body = {
        "schema": "GENESIS-RELEASE-MANIFEST-1",
        "release_name": release_name,
        "created_at": time(),
        "entries": entries,
        "total_bytes": sum(entry["size_bytes"] for entry in entries),
    }
    body["manifest_sha256"] = digest(body)
    return body


class ReleaseManifestWorker:
    """Runtime capability: release gate and manifest builder.

    Fails closed when any embedded QA report is not PASS or any descriptor
    fails store verification; a release manifest is then never produced.
    """

    def __init__(self, store: BinaryArtifactStore, *, release_name: str = "release",
                 producer: str = "genesis-release"):
        self.store = store
        self.release_name = release_name
        self.producer = producer

    def __call__(self, inputs: dict) -> dict:
        if not isinstance(inputs, dict) or not inputs:
            raise ValueError("release worker requires input descriptors and QA reports")
        descriptors = {
            name: value for name, value in inputs.items()
            if isinstance(value, dict) and value.get("schema") == BINARY_SCHEMA
        }
        if not descriptors:
            raise ValueError("release worker requires at least one binary artifact descriptor")
        reports = {
            name: value for name, value in inputs.items()
            if isinstance(value, dict) and "status" in value
        }
        failed = {
            name: value.get("status") for name, value in reports.items()
            if value.get("status") != "PASS"
        }
        if failed:
            raise ValueError(
                "release blocked by failed QA reports: "
                + ", ".join(f"{name}={status}" for name, status in sorted(failed.items()))
            )
        manifest = build_release_manifest(
            self.store, descriptors, release_name=self.release_name,
        )
        return {"release_manifest": manifest}


class ParameterizedCommandWorker(CommandMediaWorker):
    """CommandMediaWorker with named scalar parameters (e.g. {fps}, {tone_hz}).

    Substitution stays placeholder-only: scalar inputs become string values,
    binary descriptors resolve exactly as in the v0.7 base class, no shell is
    used and {output} is still mandatory. The output extension is part of the
    implementation contract and defaults per worker; callers may override it
    with an explicit "filename" input.
    """

    def __init__(self, command, store, *, output_name, artifact_type, producer,
                 timeout_seconds: int = 900, default_filename: str = "output.bin"):
        super().__init__(command, store, output_name=output_name,
                         artifact_type=artifact_type, producer=producer,
                         timeout_seconds=timeout_seconds)
        filename = Path(default_filename).name
        if not filename or filename in {".", ".."}:
            raise ValueError("default_filename must be a non-empty basename")
        self.default_filename = filename

    def __call__(self, inputs: dict) -> dict:
        if not isinstance(inputs, dict):
            raise TypeError("media worker input must be an object")
        filename = Path(str(inputs.get("filename", self.default_filename))).name
        if not filename or filename in {".", ".."}:
            raise ValueError("filename must be a non-empty basename")
        values = {
            "input": str(inputs.get("input_path", "")),
            "output": "",
            "text": str(inputs.get("text", "")),
            "prompt": str(inputs.get("prompt", "")),
            "voice": str(inputs.get("voice", "")),
            "size": str(inputs.get("size", "1344x768")),
        }
        parent_ids = {}
        for name, value in inputs.items():
            if isinstance(value, dict) and value.get("schema") == BINARY_SCHEMA:
                path = self.store.resolve(value)
                if not SAFE_PARAM_NAME.fullmatch(name):
                    raise ValueError(f"unsafe artifact input name: {name}")
                values[f"input_{name}"] = str(path)
                if not values["input"]:
                    values["input"] = str(path)
                parent_ids[name] = value["artifact_id"]
            elif isinstance(value, (str, int, float)):
                if not SAFE_PARAM_NAME.fullmatch(str(name)):
                    raise ValueError(f"unsafe parameter name: {name}")
                values[name] = str(value)
        with tempfile.TemporaryDirectory(prefix="genesis-media-") as workdir:
            output = Path(workdir) / filename
            values["output"] = str(output)
            pattern = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")
            command = [
                pattern.sub(lambda match: values.get(match.group(1), match.group(0)), token)
                for token in self.command
            ]
            if not any("{output}" in token for token in self.command):
                raise ValueError("provider command must declare an {output} destination")
            completed = subprocess.run(
                command, capture_output=True, text=True,
                timeout=self.timeout_seconds, check=False,
            )
            if completed.returncode != 0:
                raise RuntimeError(
                    f"provider failed ({completed.returncode}): {completed.stderr[-2000:]}"
                )
            descriptor = self.store.put_file(
                output, artifact_type=self.artifact_type, producer=self.producer,
                inputs=parent_ids,
            )
            return {self.output_name: descriptor}


def ffmpeg_frame_worker(store: BinaryArtifactStore, *, ffmpeg: str = "ffmpeg",
                        producer: str = "ffmpeg-lavfi-frame-v1") -> ParameterizedCommandWorker:
    """Real offline T2I stand-in: one decoded frame from an ffmpeg test source."""
    return ParameterizedCommandWorker(
        [ffmpeg, "-y", "-nostdin", "-v", "error", "-f", "lavfi", "-i",
         "testsrc2=size={size}:rate={fps}:duration=1", "-frames:v", "1", "{output}"],
        store, output_name="image", artifact_type="image", producer=producer,
        default_filename="frame.png",
    )


def ffmpeg_animatic_worker(store: BinaryArtifactStore, *, ffmpeg: str = "ffmpeg",
                           producer: str = "ffmpeg-animatic-v1") -> ParameterizedCommandWorker:
    """Real offline animation stand-in: zoompan motion rendered from the art frame."""
    return ParameterizedCommandWorker(
        [ffmpeg, "-y", "-nostdin", "-v", "error", "-i", "{input}", "-vf",
         "zoompan=z='min(zoom+0.0015,1.25)':d={frames}:s={size}:fps={fps}",
         "-frames:v", "{frames}", "-c:v", "libx264", "-pix_fmt", "yuv420p",
         "-r", "{fps}", "{output}"],
        store, output_name="video", artifact_type="video", producer=producer,
        default_filename="animatic.mp4",
    )


def ffmpeg_tone_worker(store: BinaryArtifactStore, *, ffmpeg: str = "ffmpeg",
                       producer: str = "ffmpeg-tone-v1") -> ParameterizedCommandWorker:
    """Real offline audio stand-in: AAC tone score; not a confirmed TTS provider."""
    return ParameterizedCommandWorker(
        [ffmpeg, "-y", "-nostdin", "-v", "error", "-f", "lavfi", "-i",
         "sine=frequency={tone_hz}:duration={duration}", "-c:a", "aac", "-b:a",
         "96k", "{output}"],
        store, output_name="audio", artifact_type="audio", producer=producer,
        default_filename="score.m4a",
    )


def ffmpeg_mux_worker(store: BinaryArtifactStore, *, ffmpeg: str = "ffmpeg",
                      producer: str = "ffmpeg-mux-v1") -> ParameterizedCommandWorker:
    """Assembly stage: muxes rendered video and score audio into a master MP4."""
    return ParameterizedCommandWorker(
        [ffmpeg, "-y", "-nostdin", "-v", "error", "-i", "{input_video}", "-i",
         "{input_audio}", "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
         "-c:a", "aac", "-shortest", "{output}"],
        store, output_name="master", artifact_type="master", producer=producer,
        default_filename="master.mp4",
    )


def register_production_workers(registry, store: BinaryArtifactStore, *,
                                ffmpeg: str = "ffmpeg", ffprobe: str = "ffprobe",
                                release_name: str = "release") -> dict[str, str]:
    """Register the offline production pool plus independent QA and release gates."""
    registered: dict[str, str] = {}
    registry.register("media.image.frame", ffmpeg_frame_worker(store, ffmpeg=ffmpeg),
                      version="ffmpeg-lavfi-frame-v1")
    registered["media.image.frame"] = "ffmpeg-lavfi-frame-v1"
    registry.register("media.video.animatic", ffmpeg_animatic_worker(store, ffmpeg=ffmpeg),
                      version="ffmpeg-animatic-v1")
    registered["media.video.animatic"] = "ffmpeg-animatic-v1"
    registry.register("media.audio.tone", ffmpeg_tone_worker(store, ffmpeg=ffmpeg),
                      version="ffmpeg-tone-v1")
    registered["media.audio.tone"] = "ffmpeg-tone-v1"
    registry.register("media.assemble.mux", ffmpeg_mux_worker(store, ffmpeg=ffmpeg),
                      version="ffmpeg-mux-v1")
    registered["media.assemble.mux"] = "ffmpeg-mux-v1"
    registry.register("media.qa.structural",
                      StructuralMediaQAWorker(store, ffprobe=ffprobe),
                      version="ffprobe-structural-v1")
    registered["media.qa.structural"] = "ffprobe-structural-v1"
    registry.register("media.qa.visual",
                      VisualMediaQAWorker(store, ffmpeg=ffmpeg, ffprobe=ffprobe),
                      version="ffmpeg-visual-qa-v1")
    registered["media.qa.visual"] = "ffmpeg-visual-qa-v1"
    registry.register("media.release.manifest",
                      ReleaseManifestWorker(store, release_name=release_name),
                      version="release-manifest-v1")
    registered["media.release.manifest"] = "release-manifest-v1"
    return registered
