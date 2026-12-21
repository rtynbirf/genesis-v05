"""Fixture media producer capability: deterministic synthetic WAV (TZ phase E, fixture-only).

This is NOT real generation and NOT a production asset: it exists so the
Intent -> Blob -> QC -> Gate vertical slice can be proven end-to-end on
fixtures while production PAUSE (РШ-027) is in force. It writes nothing to
the production tree; bytes land only in the content-addressed artifact store.
"""
from __future__ import annotations

import io
import math
import wave
from typing import Any

SAMPLE_RATE = 8000
MAX_FIXTURE_SECONDS = 30.0
BLOB_MARKER = "__genesis_blob__"


def synth_wav(inputs: dict[str, Any], parents: dict[str, Any]) -> Any:
    """Produce a deterministic tone-track WAV sized from the parent animatic.

    Producer (this capability) is verified later by ``core.media_qc`` — a
    different capability, per the Producer != Verifier rule.
    """
    from intent_runtime import ContractError

    duration_s = None
    frame_ids: list[str] = []
    for art in parents.values():
        c = art.content
        if isinstance(c, dict) and c.get("kind") == "animatic_package":
            duration_s = c.get("duration_s")
            frame_ids = [str(f.get("id", "")) for f in c.get("frames", []) if isinstance(f, dict)]
            break
    if duration_s is None:
        raise ContractError("synth_wav requires an animatic_package parent with duration_s")
    try:
        duration_s = float(duration_s)
    except (TypeError, ValueError) as exc:
        raise ContractError(f"animatic duration_s is not a number: {duration_s!r}") from exc
    if not math.isfinite(duration_s) or duration_s <= 0:
        raise ContractError(f"animatic duration_s must be positive finite: {duration_s}")
    duration_s = min(duration_s, MAX_FIXTURE_SECONDS)

    base_freq = float(inputs.get("base_hz", 440.0))
    if not math.isfinite(base_freq) or base_freq <= 0 or base_freq >= SAMPLE_RATE / 2:
        raise ContractError(f"base_hz must be positive and below Nyquist: {base_freq}")
    label = str(inputs.get("label", "fixture-take-1"))

    total_frames = int(round(duration_s * SAMPLE_RATE))
    buf = io.BytesIO()
    written = 0
    with wave.open(buf, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        frames = bytearray()
        per_frame = SAMPLE_RATE  # one tone per animatic second
        for index, _ in enumerate(frame_ids or ["F01"]):
            freq = base_freq * (1.0 + 0.125 * index)
            count = min(per_frame, max(0, total_frames - written))
            for i in range(count):
                t = i / SAMPLE_RATE
                sample = int(12000 * math.sin(2 * math.pi * freq * t))
                frames += int(sample).to_bytes(2, byteorder="little", signed=True)
            written += count
        if not frames:
            raise ContractError("synth_wav produced zero audio frames")
        wav.writeframes(bytes(frames))
    data = buf.getvalue()

    meta = {
        "kind": "media_asset",
        "media_type": "audio/wav",
        "label": label,
        "fixture": True,
        "size_bytes": len(data),
        "duration_s": round(written / SAMPLE_RATE, 3),
        "sample_rate": SAMPLE_RATE,
        "channels": 1,
        "duration_probed": False,  # producer claim; media_qc probes independently
        "parent_animatic_duration_s": round(duration_s, 3),
    }
    return {BLOB_MARKER: data, "meta": meta}


__all__ = ["synth_wav", "BLOB_MARKER", "SAMPLE_RATE", "MAX_FIXTURE_SECONDS"]
