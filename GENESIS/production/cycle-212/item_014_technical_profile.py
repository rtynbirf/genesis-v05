#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEN-PROD-014: deterministic technical-profile compiler.

Only explicit project requirements are accepted. This module does not invent
platform presets or silently fill missing production parameters.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

ITEM_ID = "GEN-PROD-014"
VERSION = "1.1.0"

VIDEO_FIELDS = {
    "width_px", "height_px", "frame_rate", "display_aspect_ratio",
    "pixel_aspect_ratio", "color_space", "bit_depth", "codec", "container",
}
AUDIO_FIELDS = {
    "sample_rate_hz", "channels", "codec", "target_loudness_lufs",
}
TOP_FIELDS = {"required_fields", "video", "audio", "delivery_targets", "notes"}
FIELD_PATHS = {
    "video.width_px": ("video", "width_px"),
    "video.height_px": ("video", "height_px"),
    "video.frame_rate": ("video", "frame_rate"),
    "video.display_aspect_ratio": ("video", "display_aspect_ratio"),
    "video.pixel_aspect_ratio": ("video", "pixel_aspect_ratio"),
    "video.color_space": ("video", "color_space"),
    "video.bit_depth": ("video", "bit_depth"),
    "video.codec": ("video", "codec"),
    "video.container": ("video", "container"),
    "audio.sample_rate_hz": ("audio", "sample_rate_hz"),
    "audio.channels": ("audio", "channels"),
    "audio.codec": ("audio", "codec"),
    "audio.target_loudness_lufs": ("audio", "target_loudness_lufs"),
    "delivery_targets": ("root", "delivery_targets"),
}


def _positive_int(value: Any, name: str, maximum: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name}: требуется целое число")
    if value <= 0 or value > maximum:
        raise ValueError(f"{name}: значение должно быть в диапазоне 1..{maximum}")
    return value


def _ratio(value: Any, name: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"\d+(?:\.\d+)?:\d+(?:\.\d+)?", value):
        raise ValueError(f"{name}: ожидается строка вида 16:9")
    left, right = (float(part) for part in value.split(":"))
    if left <= 0 or right <= 0:
        raise ValueError(f"{name}: обе части отношения должны быть больше нуля")
    return value


def _frame_rate(value: Any) -> dict[str, int]:
    if not isinstance(value, dict) or set(value) != {"numerator", "denominator"}:
        raise ValueError("video.frame_rate: ожидается {numerator, denominator}")
    numerator = _positive_int(value["numerator"], "frame_rate.numerator", 100000)
    denominator = _positive_int(value["denominator"], "frame_rate.denominator", 100000)
    rate = numerator / denominator
    if rate > 240:
        raise ValueError("video.frame_rate: частота выше поддерживаемого диапазона 240 fps")
    return {"numerator": numerator, "denominator": denominator}


def _text(value: Any, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name}: требуется непустая строка")
    return value.strip()


def _loudness(value: Any) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("audio.target_loudness_lufs: требуется число")
    result = float(value)
    if not -60 <= result <= 0:
        raise ValueError("audio.target_loudness_lufs: допустимый диапазон -60..0 LUFS")
    return result


def _canonical_hash(value: dict[str, Any]) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _valid_aware_timestamp(value: Any) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return False
    return parsed.tzinfo is not None and parsed.utcoffset() is not None


def compile_profile(brief: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(brief, dict):
        raise ValueError("Project Brief должен быть JSON-объектом")
    project_id = _text(brief.get("project_id"), "project_id")
    technical = brief.get("technical")
    if not isinstance(technical, dict):
        raise ValueError("technical должен быть объектом")
    unknown_top = sorted(set(technical) - TOP_FIELDS)
    if unknown_top:
        raise ValueError(f"Неизвестные поля technical: {unknown_top}")

    required = technical.get("required_fields")
    if not isinstance(required, list) or not required or any(
        not isinstance(item, str) or item not in FIELD_PATHS for item in required
    ):
        raise ValueError("technical.required_fields должен содержать известные пути полей")
    if len(set(required)) != len(required):
        raise ValueError("technical.required_fields содержит дубликаты")

    video = technical.get("video", {})
    audio = technical.get("audio", {})
    if not isinstance(video, dict) or not isinstance(audio, dict):
        raise ValueError("technical.video и technical.audio должны быть объектами")
    if set(video) - VIDEO_FIELDS:
        raise ValueError(f"Неизвестные поля video: {sorted(set(video) - VIDEO_FIELDS)}")
    if set(audio) - AUDIO_FIELDS:
        raise ValueError(f"Неизвестные поля audio: {sorted(set(audio) - AUDIO_FIELDS)}")

    normalized_video: dict[str, Any] = {}
    normalized_audio: dict[str, Any] = {}
    errors: list[str] = []
    warnings: list[str] = []

    for key in ("width_px", "height_px"):
        if key in video:
            normalized_video[key] = _positive_int(video[key], f"video.{key}", 16384)
    if "frame_rate" in video:
        normalized_video["frame_rate"] = _frame_rate(video["frame_rate"])
    for key in ("display_aspect_ratio", "pixel_aspect_ratio"):
        if key in video:
            normalized_video[key] = _ratio(video[key], f"video.{key}")
    for key in ("color_space", "codec", "container"):
        if key in video:
            normalized_video[key] = _text(video[key], f"video.{key}")
    if "bit_depth" in video:
        depth = _positive_int(video["bit_depth"], "video.bit_depth", 64)
        if depth not in {8, 10, 12, 16, 24, 32}:
            raise ValueError("video.bit_depth: неподдерживаемая разрядность")
        normalized_video["bit_depth"] = depth

    if "sample_rate_hz" in audio:
        normalized_audio["sample_rate_hz"] = _positive_int(
            audio["sample_rate_hz"], "audio.sample_rate_hz", 384000
        )
        if normalized_audio["sample_rate_hz"] < 8000:
            raise ValueError("audio.sample_rate_hz: минимальное значение 8000 Hz")
    if "channels" in audio:
        normalized_audio["channels"] = _positive_int(audio["channels"], "audio.channels", 32)
    if "codec" in audio:
        normalized_audio["codec"] = _text(audio["codec"], "audio.codec")
    if "target_loudness_lufs" in audio:
        normalized_audio["target_loudness_lufs"] = _loudness(audio["target_loudness_lufs"])

    targets = technical.get("delivery_targets", [])
    if not isinstance(targets, list) or any(not isinstance(x, str) or not x.strip() for x in targets):
        raise ValueError("technical.delivery_targets должен быть массивом непустых строк")
    normalized_targets = sorted(set(x.strip() for x in targets))

    missing = []
    for field in required:
        root, key = FIELD_PATHS[field]
        present = key in normalized_video if root == "video" else (
            key in normalized_audio if root == "audio" else bool(normalized_targets)
        )
        if not present:
            missing.append(field)

    width, height = normalized_video.get("width_px"), normalized_video.get("height_px")
    dar = normalized_video.get("display_aspect_ratio")
    if width and height and dar:
        left, right = (float(part) for part in dar.split(":"))
        expected = width / height
        declared = left / right
        if abs(expected - declared) / declared > 0.01:
            warnings.append(
                f"Разрешение {width}x{height} не соответствует заявленному DAR {dar}; "
                "требуется решение оператора."
            )

    if ("video.width_px" in required) != ("video.height_px" in required):
        warnings.append("Для согласованного raster-профиля ширина и высота должны требоваться совместно.")
    if not normalized_targets:
        warnings.append("Цели поставки не заданы; платформенные ограничения не применялись.")

    followups = [f"Предоставить или явно снять требование: {field}." for field in missing]
    if not technical.get("notes"):
        followups.append("Зафиксировать ограничения, исключения и допущения технического профиля.")
    status = "NEEDS_INPUT" if missing or followups else (
        "NEEDS_REVIEW" if warnings or errors else "READY_FOR_APPROVAL"
    )

    profile = {
        "item_id": ITEM_ID,
        "algorithm_version": VERSION,
        "project_id": project_id,
        "status": status,
        "video": normalized_video,
        "audio": normalized_audio,
        "delivery_targets": normalized_targets,
        "missing_fields": missing,
        "validation_errors": errors,
        "warnings": warnings,
        "required_followups": followups,
        "requires_human_approval": True,
    }
    profile["profile_sha256"] = _canonical_hash(profile)

    decision = brief.get("decision")
    if isinstance(decision, dict) and decision.get("status") == "APPROVED":
        if not (isinstance(decision.get("approved_by"), str) and decision["approved_by"].strip()
                and _valid_aware_timestamp(decision.get("approved_at"))):
            warnings.append("Аттестация отклонена: нужны approved_by и approved_at.")
            profile["status"] = "NEEDS_REVIEW" if not missing else "NEEDS_INPUT"
            profile["profile_sha256"] = _canonical_hash({
                k: v for k, v in profile.items() if k != "profile_sha256"
            })
        elif status == "READY_FOR_APPROVAL":
            profile["status"] = "LOCKED"
            profile["approval"] = {
                "decision": "APPROVED",
                "approved_by": decision["approved_by"],
                "approved_at": decision["approved_at"],
            }
            profile["profile_sha256"] = _canonical_hash({
                k: v for k, v in profile.items() if k != "profile_sha256"
            })
    return profile


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brief", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        result = compile_profile(json.loads(args.brief.read_text(encoding="utf-8")))
        rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(rendered, encoding="utf-8")
        else:
            print(rendered, end="")
        return 0 if result["status"] in {"READY_FOR_APPROVAL", "LOCKED"} else 2
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
