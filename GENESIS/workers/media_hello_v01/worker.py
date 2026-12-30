#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS · media_hello_v01 — первый реальный медиаисполнитель организма.

Hello-World полного медиацикла: JSON-спека сцены → реальный 5-секундный MP4
(цветной фон + титул-текст + синусоидальный тон) → receipt.json с провенансом
(sha256 спеки и клипа, версия ffmpeg, параметры, время создания).

Назначение: закрыть разрыв «медиаворкеры» (polimat-hub #118, секция C —
минимальный end-to-end сценарий «задача → специализированный исполнитель →
артефакт → независимый аудит → receipt») на синтетическом фикстуре.
Это МЕХАНИЗМ, а не контент: production эпизодов не запускается, замороженные
материалы не читаются (РШ-027 / operational_freeze), сеть не используется.

Контракт fail-closed (stdout всегда JSON-отчёт, exit code отдельный):
  exit 0  — OK:    клип сгенерирован и самопроверен ffprobe, receipt записан;
  exit 2  — INVALID_SPEC: спека не читается / не проходит валидацию;
  exit 3  — UNKNOWN: ffmpeg или ffprobe отсутствуют в PATH (среда не даёт
                  возможности исполнить медиацикл — причина сообщается явно);
  exit 4  — FAILED: ffmpeg/ffprobe исполнялись, но упали или самопроверка
                  (длительность/стримы) не сошлась.

stdlib-only (мембрана genesis-v05): json/hashlib/subprocess/shutil/argparse.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

WORKER_NAME = "media_hello_v01"

# --- параметры рендера (фиксированы в v0.1: Hello-World, не ТВ-вещание) -------
WIDTH = 640
HEIGHT = 360
FPS = 25
VIDEO_CODEC = "libx264"
AUDIO_CODEC = "aac"
AUDIO_BITRATE = "128k"
SAMPLE_RATE = 44100
FONT_SIZE = 40
DURATION_TOLERANCE_S = 0.25

# --- exit codes (fail-closed, каждый статус — отдельный код) -----------------
EXIT_OK = 0
EXIT_INVALID_SPEC = 2
EXIT_UNKNOWN = 3
EXIT_FAILED = 4

# --- границы валидации спеки -------------------------------------------------
SPEC_KEYS = ("title", "duration_s", "bg_color", "text_color", "tone_hz")
TITLE_MAX_LEN = 120
DURATION_MIN_S = 0.1
DURATION_MAX_S = 60.0
TONE_MIN_HZ = 20.0
TONE_MAX_HZ = 20000.0
# Пунктуация, безопасная внутри одиночно-кавыченного text= фильтра drawtext.
# Специальные для ffmpeg-фильтрграфа символы (: ' \ , ; [ ] = %) запрещены.
TITLE_SAFE_PUNCT = set(".,!?-_+/()&«»·—–")
# Кандидаты шрифта: если найден — передаётся fontfile (не зависит от fontconfig).
FONT_CANDIDATES = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
)


class SpecError(ValueError):
    """Спека не проходит валидацию: список явных причин."""


class WorkerError(RuntimeError):
    """Исполнение упало или самопроверка не сошлась (exit FAILED).

    stage — точный этап отказа: render | probe | verify | version.
    """

    def __init__(self, reason: str, stage: str = "render"):
        super().__init__(reason)
        self.stage = stage


@dataclass
class Report:
    """JSON-отчёт воркера: всегда выводится, независимо от статуса."""

    status: str
    worker: str = WORKER_NAME
    reason: str | None = None
    errors: list = field(default_factory=list)
    stage: str | None = None
    receipt: dict | None = None

    def to_dict(self) -> dict:
        data = {"worker": self.worker, "status": self.status}
        if self.reason is not None:
            data["reason"] = self.reason
        if self.errors:
            data["errors"] = self.errors
        if self.stage is not None:
            data["stage"] = self.stage
        if self.receipt is not None:
            data["receipt"] = self.receipt
        return data


def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _valid_color(value) -> bool:
    if not isinstance(value, str) or not value:
        return False
    text = value.strip()
    if text != value or " " in text:
        return False
    if text.lower().startswith("0x"):
        hexpart = text[2:]
        return len(hexpart) == 6 and all(c in "0123456789abcdefABCDEF" for c in hexpart)
    return text[0].isalpha() and all(c.isalnum() or c == "_" for c in text)


def _title_error(title) -> str | None:
    if not isinstance(title, str):
        return "title: должен быть строкой"
    stripped = title.strip()
    if not stripped:
        return "title: пустой или только пробелы"
    if len(stripped) > TITLE_MAX_LEN:
        return f"title: длиннее {TITLE_MAX_LEN} символов ({len(stripped)})"
    for pos, ch in enumerate(title):
        if ch.isalnum() or ch.isspace() or ch in TITLE_SAFE_PUNCT:
            continue
        return (
            f"title: недопустимый символ {ch!r} на позиции {pos} "
            "(разрешены буквы/цифры/пробел и .,!?-_+/()&«»·—–)"
        )
    return None


def validate_spec(spec) -> dict:
    """Строгая валидация спеки сцены. Битая спека -> SpecError со списком причин."""
    if not isinstance(spec, dict):
        raise SpecError(f"спека должна быть JSON-объектом, получен {type(spec).__name__}")

    errors: list[str] = []
    keys = set(spec)
    missing = [k for k in SPEC_KEYS if k not in keys]
    if missing:
        errors.append(f"отсутствуют обязательные ключи: {', '.join(missing)}")
    unknown = sorted(keys - set(SPEC_KEYS))
    if unknown:
        errors.append(f"неизвестные ключи (лишние запрещены): {', '.join(unknown)}")

    if "title" in keys:
        err = _title_error(spec["title"])
        if err:
            errors.append(err)

    if "duration_s" in keys:
        d = spec["duration_s"]
        if not _is_number(d):
            errors.append(f"duration_s: должен быть числом, получен {type(d).__name__}")
        elif not (DURATION_MIN_S <= float(d) <= DURATION_MAX_S):
            errors.append(
                f"duration_s: {d} вне допустимого диапазона "
                f"[{DURATION_MIN_S}, {DURATION_MAX_S}] секунд"
            )

    if "tone_hz" in keys:
        t = spec["tone_hz"]
        if not _is_number(t):
            errors.append(f"tone_hz: должен быть числом, получен {type(t).__name__}")
        elif not (TONE_MIN_HZ <= float(t) <= TONE_MAX_HZ):
            errors.append(
                f"tone_hz: {t} вне слышимого диапазона [{TONE_MIN_HZ:g}, {TONE_MAX_HZ:g}] Гц"
            )

    for color_key in ("bg_color", "text_color"):
        if color_key in keys and not _valid_color(spec[color_key]):
            errors.append(
                f"{color_key}: {spec[color_key]!r} не является цветом ffmpeg "
                "(имя вроде steelblue или 0xRRGGBB)"
            )

    if errors:
        raise SpecError("; ".join(errors))

    return {
        "title": str(spec["title"]).strip(),
        "duration_s": float(spec["duration_s"]),
        "bg_color": spec["bg_color"],
        "text_color": spec["text_color"],
        "tone_hz": float(spec["tone_hz"]),
    }


def find_tool(name: str) -> str | None:
    return shutil.which(name)


def find_font() -> str | None:
    for candidate in FONT_CANDIDATES:
        if Path(candidate).is_file():
            return candidate
    return None


def _run(cmd: list, timeout: float) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd, capture_output=True, text=True, timeout=timeout, check=False
    )


def tool_version(tool: str) -> str:
    """Первая строка `<tool> -version` — провенанс окружения в receipt."""
    proc = _run([tool, "-version"], timeout=30)
    if proc.returncode != 0:
        raise WorkerError(
            f"{Path(tool).name} -version упал: {proc.stderr.strip()[:500]}",
            stage="version",
        )
    first_line = proc.stdout.splitlines()[0].strip() if proc.stdout else ""
    return first_line


def build_ffmpeg_cmd(ffmpeg: str, params: dict, font_path: str | None, out_path: Path) -> list:
    """argv рендера (список, без shell — инъекции исключены валидацией спеки)."""
    duration = f"{params['duration_s']:g}"
    drawtext = (
        f"drawtext=text='{params['title']}':"
        f"fontcolor={params['text_color']}:fontsize={FONT_SIZE}:"
        f"x=(w-text_w)/2:y=(h-text_h)/2"
    )
    if font_path:
        drawtext = f"drawtext=fontfile={font_path}:" + drawtext[len("drawtext="):]
    return [
        ffmpeg, "-nostdin", "-v", "error", "-y",
        "-f", "lavfi",
        "-i", f"color=c={params['bg_color']}:s={WIDTH}x{HEIGHT}:r={FPS}:d={duration}",
        "-f", "lavfi",
        "-i", f"sine=frequency={params['tone_hz']:g}:duration={duration}",
        "-vf", drawtext,
        "-c:v", VIDEO_CODEC, "-pix_fmt", "yuv420p",
        "-c:a", AUDIO_CODEC, "-b:a", AUDIO_BITRATE, "-ar", str(SAMPLE_RATE),
        "-t", duration, "-shortest", "-movflags", "+faststart",
        "-f", "mp4", str(out_path),
    ]


def render_clip(ffmpeg: str, params: dict, font_path: str | None, out_path: Path) -> None:
    cmd = build_ffmpeg_cmd(ffmpeg, params, font_path, out_path)
    proc = _run(cmd, timeout=180)
    if proc.returncode != 0 or not out_path.is_file():
        raise WorkerError(
            f"ffmpeg вернул rc={proc.returncode}; stderr: {proc.stderr.strip()[:1000]}",
            stage="render",
        )


def probe_clip(ffprobe: str, clip_path: Path) -> dict:
    cmd = [
        ffprobe, "-v", "error", "-show_streams", "-show_format",
        "-of", "json", str(clip_path),
    ]
    proc = _run(cmd, timeout=60)
    if proc.returncode != 0:
        raise WorkerError(
            f"ffprobe вернул rc={proc.returncode}: {proc.stderr.strip()[:500]}",
            stage="probe",
        )
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise WorkerError(f"ffprobe отдал не-JSON: {exc}", stage="probe") from exc


def verify_probe(probe_data: dict, expected_duration_s: float) -> dict:
    """Самопроверка (независимый аудит внутри воркера): стримы + длительность."""
    streams = probe_data.get("streams", [])
    video = [s for s in streams if s.get("codec_type") == "video"]
    audio = [s for s in streams if s.get("codec_type") == "audio"]
    if not video:
        raise WorkerError("в клипе нет video-стрима (ffprobe)", stage="verify")
    if not audio:
        raise WorkerError("в клипе нет audio-стрима (ffprobe)", stage="verify")
    try:
        duration = float(probe_data["format"]["duration"])
    except (KeyError, TypeError, ValueError) as exc:
        raise WorkerError(
            f"ffprobe не отдал числовую duration: {exc}", stage="verify"
        ) from exc
    if abs(duration - expected_duration_s) > DURATION_TOLERANCE_S:
        raise WorkerError(
            f"длительность клипа {duration}s расходится со спекой "
            f"{expected_duration_s}s больше допуска {DURATION_TOLERANCE_S}s",
            stage="verify",
        )
    return {
        "duration_s": duration,
        "video_codec": video[0].get("codec_name"),
        "audio_codec": audio[0].get("codec_name"),
        "width": video[0].get("width"),
        "height": video[0].get("height"),
    }


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_spec(spec_path: Path) -> dict:
    try:
        raw = spec_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise SpecError(f"спека не читается: {exc}") from exc
    try:
        spec = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise SpecError(f"спека не является валидным JSON: {exc}") from exc
    return validate_spec(spec)


def run_worker(spec_path: Path, out_dir: Path) -> tuple[int, dict]:
    """Полный цикл: спека → клип → ffprobe-самопроверка → receipt.

    Возвращает (exit_code, report_dict). Отчёт выводит вызывающая сторона:
    статус всегда явный, UNKNOWN не маскируется под успех.
    """
    # 1. Спека (exit 2).
    try:
        params = load_spec(spec_path)
    except SpecError as exc:
        return EXIT_INVALID_SPEC, Report(
            status="INVALID_SPEC", reason=str(exc), errors=str(exc).split("; ")
        ).to_dict()

    # 2. Инструменты (exit 3 — UNKNOWN, среда не позволяет исполнить).
    ffmpeg = find_tool("ffmpeg")
    ffprobe = find_tool("ffprobe")
    missing = [n for n, p in (("ffmpeg", ffmpeg), ("ffprobe", ffprobe)) if p is None]
    if missing:
        return EXIT_UNKNOWN, Report(
            status="UNKNOWN",
            reason=(
                "в PATH нет " + " и ".join(missing)
                + ": медиацикл не может быть исполнен в этой среде "
                "(fail-closed: успех не заявляется без реального рендера)"
            ),
        ).to_dict()

    # 3. Исполнение (exit 4).
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
        clip_path = out_dir / "hello.mp4"
        font_path = find_font()
        render_clip(ffmpeg, params, font_path, clip_path)
        probe_data = probe_clip(ffprobe, clip_path)
        probe_summary = verify_probe(probe_data, params["duration_s"])
        ffmpeg_ver = tool_version(ffmpeg)
        ffprobe_ver = tool_version(ffprobe)
    except WorkerError as exc:
        return EXIT_FAILED, Report(
            status="FAILED", stage=exc.stage, reason=str(exc)
        ).to_dict()
    except subprocess.TimeoutExpired as exc:
        return EXIT_FAILED, Report(
            status="FAILED", stage="render/probe/verify",
            reason=f"таймаут subprocess: {exc}",
        ).to_dict()

    # 4. Receipt: провенанс артефакта (sha256 спеки и клипа + параметры).
    receipt = {
        "worker": WORKER_NAME,
        "status": "OK",
        "spec_path": str(spec_path),
        "clip_path": str(clip_path),
        "spec_sha256": sha256_file(spec_path),
        "clip_sha256": sha256_file(clip_path),
        "clip_bytes": clip_path.stat().st_size,
        "ffmpeg_version": ffmpeg_ver,
        "ffprobe_version": ffprobe_ver,
        "params": {
            **params,
            "width": WIDTH,
            "height": HEIGHT,
            "fps": FPS,
            "font_size": FONT_SIZE,
            "font_path": font_path,
            "video_codec": VIDEO_CODEC,
            "audio_codec": AUDIO_CODEC,
            "audio_bitrate": AUDIO_BITRATE,
            "sample_rate": SAMPLE_RATE,
        },
        "probe": probe_summary,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    receipt_path = out_dir / "receipt.json"
    receipt_path.write_text(
        json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return EXIT_OK, Report(status="OK", receipt=receipt).to_dict()


def main(argv: list | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog=WORKER_NAME,
        description="Первый медиаисполнитель GENESIS: спека сцены -> MP4 + receipt.json",
    )
    parser.add_argument("--spec", required=True, help="путь к JSON-спеке сцены")
    parser.add_argument("--out-dir", required=True, help="каталог для hello.mp4 и receipt.json")
    args = parser.parse_args(argv)

    code, report = run_worker(Path(args.spec), Path(args.out_dir))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())
