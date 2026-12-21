"""Deterministic media probing for blob artifacts (TZ phase D2: QC with numbers).

stdlib-only: file signatures, RIFF/WAVE parsing, container sanity.
ffprobe enrichment is optional and never fatal: when the binary is absent or
fails, the probe result carries ``probe_source: null`` and a ``probe_error``.
Probes are independent evidence: they never read or trust producer claims.
"""
from __future__ import annotations

import json
import math
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

FFPROBE_TIMEOUT_S = 20.0


def _wav_duration(path: Path) -> dict[str, Any]:
    """Parse RIFF/WAVE with the stdlib wave module. Raises on malformed files."""
    import wave

    with wave.open(str(path), "rb") as wav:
        rate = wav.getframerate()
        frames = wav.getnframes()
        if rate <= 0:
            raise ValueError(f"invalid sample rate: {rate}")
        return {
            "duration_s": round(frames / rate, 3),
            "sample_rate": rate,
            "channels": wav.getnchannels(),
            "sample_width_bytes": wav.getsampwidth(),
        }


def _mp4_has_moov(data: bytes) -> bool:
    return b"moov" in data[: 1 << 20]


def detect_signature(data: bytes) -> dict[str, Any]:
    """Identify media type from magic bytes. No producer claims involved."""
    size = len(data)
    if size == 0:
        return {"media_type": "unknown", "known_signature": False}
    known = True
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WAVE":
        media_type = "audio/wav"
    elif data[:8] == b"\x89PNG\r\n\x1a\n":
        media_type = "image/png"
    elif data[:3] == b"\xff\xd8\xff":
        media_type = "image/jpeg"
    elif data[:4] in (b"GIF8",):
        media_type = "image/gif"
    elif data[:4] == b"OggS":
        media_type = "audio/ogg"
    elif len(data) >= 12 and data[4:8] == b"ftyp":
        media_type = "video/mp4"
    elif data[:3] == b"ID3" or (data[0] == 0xFF and (data[1] & 0xE0) == 0xE0):
        media_type = "audio/mpeg"
    elif data[:4] == b"FLV\x01":
        media_type = "video/x-flv"
    elif data[:5] == b"%PDF-":
        media_type = "application/pdf"
    else:
        media_type = "unknown"
        known = False
        try:
            json.loads(data.decode("utf-8"))
            media_type = "application/json"
            known = True
        except (UnicodeDecodeError, json.JSONDecodeError):
            try:
                data.decode("utf-8")
                media_type = "text/plain"
                known = True
            except UnicodeDecodeError:
                pass
    return {"media_type": media_type, "known_signature": known}


def _ffprobe(path: Path) -> dict[str, Any]:
    """Optional ffprobe enrichment. Returns partial dict; never raises."""
    binary = shutil.which("ffprobe")
    if not binary:
        return {"probe_source": None, "probe_error": "ffprobe not available"}
    cmd = [
        binary,
        "-v",
        "error",
        "-print_format",
        "json",
        "-show_format",
        "-show_streams",
        str(path),
    ]
    try:
        proc = subprocess.run(cmd, capture_output=True, timeout=FFPROBE_TIMEOUT_S)
    except subprocess.TimeoutExpired:
        return {"probe_source": None, "probe_error": "ffprobe timeout"}
    if proc.returncode != 0:
        return {
            "probe_source": None,
            "probe_error": f"ffprobe exit {proc.returncode}",
        }
    try:
        payload = json.loads(proc.stdout.decode("utf-8", errors="replace"))
    except json.JSONDecodeError:
        return {"probe_source": None, "probe_error": "ffprobe output not JSON"}
    info: dict[str, Any] = {"probe_source": "ffprobe"}
    fmt = payload.get("format") or {}
    try:
        info["duration_s"] = round(float(fmt.get("duration")), 3)
    except (TypeError, ValueError):
        pass
    streams = payload.get("streams") or []
    info["stream_count"] = len(streams)
    for stream in streams:
        codec_type = stream.get("codec_type")
        if codec_type == "video" and "width" in stream:
            info["width"] = stream.get("width")
            info["height"] = stream.get("height")
            rate = str(stream.get("r_frame_rate", ""))
            if rate and "/" in rate:
                num, _, den = rate.partition("/")
                try:
                    d = float(den)
                    if d:
                        info["fps"] = round(float(num) / d, 3)
                except ValueError:
                    pass
        elif codec_type == "audio":
            info["sample_rate"] = stream.get("sample_rate")
            info["channels"] = stream.get("channels")
    return info


def probe_path(path: str | Path) -> dict[str, Any]:
    """Probe a stored blob file. Deterministic; independent of producers."""
    blob = Path(path)
    data = blob.read_bytes()
    report: dict[str, Any] = {
        "size_bytes": len(data),
        "zero_bytes": len(data) == 0,
    }
    report.update(detect_signature(data))
    media_type = report["media_type"]
    enriched = False
    if media_type == "audio/wav":
        try:
            report.update(_wav_duration(blob))
            report["probe_source"] = "wave"
            enriched = True
        except Exception as exc:
            report["probe_error"] = f"wave parse failed: {type(exc).__name__}: {exc}"
    if not enriched and media_type in ("audio/wav", "video/mp4", "audio/ogg", "video/x-flv"):
        report.update(_ffprobe(blob))
        if media_type == "video/mp4" and "probe_error" not in report:
            report["has_moov_atom"] = _mp4_has_moov(data)
    if "probe_source" not in report:
        report["probe_source"] = None
    if "duration_s" not in report:
        report["duration_s"] = None
    if report.get("duration_s") is not None and (isinstance(report["duration_s"], bool) or not math.isfinite(report["duration_s"])):
        report["duration_s"] = None
        report["probe_error"] = "non-finite duration probed"
    return report


def probe_bytes(data: bytes, suffix: str = ".bin") -> dict[str, Any]:
    """Probe in-memory bytes via a temporary file (self-cleaning)."""
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as handle:
        handle.write(data)
        tmp = Path(handle.name)
    try:
        return probe_path(tmp)
    finally:
        try:
            tmp.unlink()
        except OSError:
            pass


__all__ = ["detect_signature", "probe_path", "probe_bytes", "FFPROBE_TIMEOUT_S"]
