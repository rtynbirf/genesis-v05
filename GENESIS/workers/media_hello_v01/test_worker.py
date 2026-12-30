#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Тесты media_hello_v01 — первого реального медиаисполнителя GENESIS.

Три слоя честности:
  1. unit: валидация спеки — битые спеки дают явные SpecError (без ffmpeg);
  2. unit: корректность receipt на моках subprocess (без ffmpeg);
  3. integration: реальная генерация клипа + независимая ffprobe-проверка
     (длительность ~5 c, video+audio стримы). Слой честно пропускается
     (skipUnless), если ffmpeg/ffprobe отсутствуют локально — CI на
     ubuntu-latest гоняет его по-настоящему.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import worker  # noqa: E402

FFMPEG = shutil.which("ffmpeg")
FFPROBE = shutil.which("ffprobe")
FIXTURE = HERE / "fixture_spec.json"

FAKE_CLIP = b"FAKE-MP4-BYTES-FOR-RECEIPT-TEST" * 16
FAKE_FFMPEG_VER = "ffmpeg version 9.9.9-mock Copyright (c) test"
FAKE_FFPROBE_VER = "ffprobe version 9.9.9-mock Copyright (c) test"
FAKE_PROBE_OK = {
    "streams": [
        {"codec_type": "video", "codec_name": "h264", "width": 640, "height": 360},
        {"codec_type": "audio", "codec_name": "aac", "sample_rate": "44100"},
    ],
    "format": {"duration": "5.000000", "format_name": "mov,mp4"},
}


def fake_completed(stdout: str = "", stderr: str = "", returncode: int = 0):
    return subprocess.CompletedProcess(args=[], returncode=returncode,
                                       stdout=stdout, stderr=stderr)


class FakeSubprocess:
    """Мок subprocess.run для полного цикла воркера без реального ffmpeg.

    Различает вызовы по argv: `-version` -> версии, `-show_streams` -> probe
    JSON, иначе -> рендер (пишет фейковый клип в путь последнего аргумента).
    Все реальные argv сохраняются для ассертов (список, без shell).
    """

    def __init__(self, probe_payload=FAKE_PROBE_OK, render_rc=0):
        # probe_payload=None означает «ffprobe падает» (явный отказ, не дефолт).
        self.probe_payload = probe_payload
        self.render_rc = render_rc
        self.calls: list[list[str]] = []

    def __call__(self, cmd, **kwargs):
        self.calls.append(list(cmd))
        joined = " ".join(cmd)
        if "-version" in cmd:
            name = Path(cmd[0]).name
            ver = FAKE_FFMPEG_VER if name == "ffmpeg" else FAKE_FFPROBE_VER
            return fake_completed(stdout=ver + "\n")
        if "-show_streams" in cmd:
            if self.probe_payload is None:
                return fake_completed(stderr="boom", returncode=1)
            return fake_completed(stdout=json.dumps(self.probe_payload))
        # render: выходной путь — последний аргумент argv.
        if self.render_rc == 0:
            Path(cmd[-1]).write_bytes(FAKE_CLIP)
            return fake_completed()
        return fake_completed(stderr="mock render failure", returncode=self.render_rc)


class SpecValidationTests(unittest.TestCase):
    """Битые спеки -> явные ошибки с именем поля. Хорошая спека проходит."""

    def test_fixture_spec_is_valid(self):
        params = worker.validate_spec(json.loads(FIXTURE.read_text(encoding="utf-8")))
        self.assertEqual(params["title"], "HELLO, MEDIA! (media_hello_v01)")
        self.assertEqual(params["duration_s"], 5.0)
        self.assertEqual(params["bg_color"], "0x101b33")
        self.assertEqual(params["text_color"], "0xf2e8c9")
        self.assertEqual(params["tone_hz"], 440.0)

    def test_non_object_spec_rejected(self):
        with self.assertRaises(worker.SpecError):
            worker.validate_spec(["not", "a", "dict"])

    def test_missing_keys_listed(self):
        with self.assertRaises(worker.SpecError) as ctx:
            worker.validate_spec({"title": "X"})
        self.assertIn("duration_s", str(ctx.exception))
        self.assertIn("bg_color", str(ctx.exception))
        self.assertIn("text_color", str(ctx.exception))
        self.assertIn("tone_hz", str(ctx.exception))

    def test_unknown_keys_rejected(self):
        spec = json.loads(FIXTURE.read_text(encoding="utf-8"))
        spec["episode_script"] = "секретный сценарий"
        with self.assertRaises(worker.SpecError) as ctx:
            worker.validate_spec(spec)
        self.assertIn("episode_script", str(ctx.exception))

    def test_bad_titles_rejected(self):
        base = json.loads(FIXTURE.read_text(encoding="utf-8"))
        bad_titles = [
            "", "   ", 123, None,
            "x" * (worker.TITLE_MAX_LEN + 1),
            "title: with colon",
            "quote'in'title",
            "back\\slash",
            "semi;colon",
            "brack[et]",
            "percent%s",
        ]
        for bad in bad_titles:
            with self.subTest(bad=bad):
                spec = dict(base, title=bad)
                with self.assertRaises(worker.SpecError):
                    worker.validate_spec(spec)

    def test_safe_titles_accepted(self):
        base = json.loads(FIXTURE.read_text(encoding="utf-8"))
        for good in ["А ПОЧЕМУ? — нет, просто HELLO", "Кириллица и Latin 123",
                     "точка, запятая! дефис-тире (скобки) «ёлочки» ·&+/"]:
            spec = dict(base, title=good)
            params = worker.validate_spec(spec)
            self.assertTrue(params["title"])

    def test_bad_durations_rejected(self):
        base = json.loads(FIXTURE.read_text(encoding="utf-8"))
        for bad in ["5", None, True, 0, -1, 61, 1e9]:
            with self.subTest(bad=bad):
                spec = dict(base, duration_s=bad)
                with self.assertRaises(worker.SpecError):
                    worker.validate_spec(spec)

    def test_duration_bounds_inclusive(self):
        base = json.loads(FIXTURE.read_text(encoding="utf-8"))
        for good in (worker.DURATION_MIN_S, 5, worker.DURATION_MAX_S):
            spec = dict(base, duration_s=good)
            self.assertEqual(worker.validate_spec(spec)["duration_s"], float(good))

    def test_bad_tones_rejected(self):
        base = json.loads(FIXTURE.read_text(encoding="utf-8"))
        for bad in ["440", None, True, 19.9, 20001, 0]:
            with self.subTest(bad=bad):
                spec = dict(base, tone_hz=bad)
                with self.assertRaises(worker.SpecError):
                    worker.validate_spec(spec)

    def test_bad_colors_rejected(self):
        base = json.loads(FIXTURE.read_text(encoding="utf-8"))
        bad_colors = ["", "red; rm -rf /", "steel blue", "0x1b2b3", "0xZZGGEE",
                      "#ffffff", 123, None, "red'", "a=b"]
        for bad in bad_colors:
            with self.subTest(bad=bad):
                for key in ("bg_color", "text_color"):
                    spec = dict(base, **{key: bad})
                    with self.assertRaises(worker.SpecError):
                        worker.validate_spec(spec)

    def test_named_and_hex_colors_accepted(self):
        base = json.loads(FIXTURE.read_text(encoding="utf-8"))
        for good in ["steelblue", "VioletRed", "0x000000", "0xF2E8C9", "a1b2c3"]:
            spec = dict(base, bg_color=good, text_color=good)
            params = worker.validate_spec(spec)
            self.assertEqual(params["bg_color"], good)


class ReceiptOnMocksTests(unittest.TestCase):
    """Полный цикл на моках subprocess: receipt обязан быть корректным."""

    def run_mocked(self, tmp, probe_payload=FAKE_PROBE_OK, render_rc=0):
        fake = FakeSubprocess(probe_payload=probe_payload, render_rc=render_rc)
        with mock.patch.object(worker, "find_tool", side_effect=lambda n: f"/fake/bin/{n}"), \
             mock.patch.object(worker.subprocess, "run", side_effect=fake), \
             mock.patch.object(worker, "find_font", return_value="/fake/font.ttf"):
            code, report = worker.run_worker(FIXTURE, Path(tmp))
        return code, report, fake

    def test_ok_receipt_binds_spec_and_clip_by_sha256(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, report, fake = self.run_mocked(tmp)
            self.assertEqual(code, worker.EXIT_OK)
            self.assertEqual(report["status"], "OK")
            receipt = report["receipt"]
            # receipt.json записан на диск и идентичен отчёту.
            on_disk = json.loads(
                (Path(tmp) / "receipt.json").read_text(encoding="utf-8"))
            self.assertEqual(on_disk, receipt)
            # Обязательные поля провенанса.
            for key in ("spec_sha256", "clip_sha256", "ffmpeg_version",
                        "params", "created_at"):
                self.assertIn(key, receipt)
            self.assertEqual(
                receipt["spec_sha256"],
                hashlib.sha256(FIXTURE.read_bytes()).hexdigest())
            self.assertEqual(
                receipt["clip_sha256"], hashlib.sha256(FAKE_CLIP).hexdigest())
            self.assertEqual(receipt["ffmpeg_version"], FAKE_FFMPEG_VER)
            self.assertEqual(receipt["ffprobe_version"], FAKE_FFPROBE_VER)
            # params отражают спеку и параметры рендера.
            self.assertEqual(receipt["params"]["title"],
                             "HELLO, MEDIA! (media_hello_v01)")
            self.assertEqual(receipt["params"]["duration_s"], 5.0)
            self.assertEqual(receipt["params"]["tone_hz"], 440.0)
            self.assertEqual(receipt["params"]["bg_color"], "0x101b33")
            self.assertEqual(receipt["params"]["video_codec"], "libx264")
            self.assertEqual(receipt["params"]["audio_codec"], "aac")
            # created_at — валидный UTC ISO-timestamp.
            ts = datetime.fromisoformat(receipt["created_at"])
            self.assertEqual(ts.utcoffset().total_seconds(), 0)
            # Самопроверка из мока ffprobe попала в receipt.
            self.assertEqual(receipt["probe"]["duration_s"], 5.0)
            self.assertEqual(receipt["probe"]["video_codec"], "h264")
            self.assertEqual(receipt["probe"]["audio_codec"], "aac")
            self.assertEqual(receipt["clip_bytes"], len(FAKE_CLIP))

    def test_ffmpeg_argv_is_list_with_expected_filter(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, report, fake = self.run_mocked(tmp)
            self.assertEqual(code, worker.EXIT_OK)
            render_calls = [c for c in fake.calls if "-show_streams" not in c
                            and "-version" not in c]
            self.assertEqual(len(render_calls), 1)
            cmd = render_calls[0]
            # argv — список (без shell), с флагами fail-безопасности.
            self.assertIsInstance(cmd, list)
            self.assertIn("-nostdin", cmd)
            self.assertIn("-y", cmd)
            self.assertEqual(cmd[0], "/fake/bin/ffmpeg")
            # Титул и параметры спеки дошли до фильтра.
            vf = cmd[cmd.index("-vf") + 1]
            self.assertIn("drawtext=fontfile=/fake/font.ttf:", vf)
            self.assertIn("text='HELLO, MEDIA! (media_hello_v01)'", vf)
            self.assertIn("fontcolor=0xf2e8c9", vf)
            self.assertIn("x=(w-text_w)/2", vf)
            joined = " ".join(cmd)
            self.assertIn("color=c=0x101b33:s=640x360:r=25:d=5", joined)
            self.assertIn("sine=frequency=440:duration=5", joined)
            self.assertIn("libx264", joined)
            self.assertIn("aac", joined)

    def test_render_failure_is_failed_exit_code_with_reason(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, report, _fake = self.run_mocked(tmp, render_rc=1)
            self.assertEqual(code, worker.EXIT_FAILED)
            self.assertEqual(report["status"], "FAILED")
            self.assertEqual(report["stage"], "render")
            self.assertIn("mock render failure", report["reason"])
            # fail-closed: receipt об успехе не пишется.
            self.assertFalse((Path(tmp) / "receipt.json").exists())

    def test_probe_failure_is_failed_with_stage_probe(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, report, _fake = self.run_mocked(tmp, probe_payload=None)
            self.assertEqual(code, worker.EXIT_FAILED)
            self.assertEqual(report["stage"], "probe")
            self.assertFalse((Path(tmp) / "receipt.json").exists())

    def test_duration_mismatch_is_failed_with_stage_verify(self):
        wrong = json.loads(json.dumps(FAKE_PROBE_OK))
        wrong["format"]["duration"] = "3.000000"
        with tempfile.TemporaryDirectory() as tmp:
            code, report, _fake = self.run_mocked(tmp, probe_payload=wrong)
            self.assertEqual(code, worker.EXIT_FAILED)
            self.assertEqual(report["stage"], "verify")
            self.assertIn("расходится", report["reason"])

    def test_missing_audio_stream_is_failed_verify(self):
        wrong = {
            "streams": [{"codec_type": "video", "codec_name": "h264"}],
            "format": {"duration": "5.000000"},
        }
        with tempfile.TemporaryDirectory() as tmp:
            code, report, _fake = self.run_mocked(tmp, probe_payload=wrong)
            self.assertEqual(code, worker.EXIT_FAILED)
            self.assertIn("audio", report["reason"])


class FailClosedUnknownTests(unittest.TestCase):
    """Нет ffmpeg/ffprobe в PATH -> явный UNKNOWN, не успех и не тихий падёж."""

    def test_no_ffmpeg_reports_unknown_exit_3(self):
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(worker, "find_tool", return_value=None):
                code, report = worker.run_worker(FIXTURE, Path(tmp))
            self.assertEqual(code, worker.EXIT_UNKNOWN)
            self.assertEqual(report["status"], "UNKNOWN")
            self.assertIn("ffmpeg", report["reason"])
            self.assertNotIn("receipt", report)
            self.assertFalse((Path(tmp) / "receipt.json").exists())

    def test_no_ffprobe_reports_unknown_exit_3(self):
        def fake_which(name):
            return "/fake/bin/ffmpeg" if name == "ffmpeg" else None

        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(worker, "find_tool", side_effect=fake_which):
                code, report = worker.run_worker(FIXTURE, Path(tmp))
            self.assertEqual(code, worker.EXIT_UNKNOWN)
            self.assertIn("ffprobe", report["reason"])

    def test_invalid_spec_reports_explicit_errors_exit_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            bad.write_text('{"title": "x"}', encoding="utf-8")
            code, report = worker.run_worker(bad, Path(tmp) / "out")
            self.assertEqual(code, worker.EXIT_INVALID_SPEC)
            self.assertEqual(report["status"], "INVALID_SPEC")
            self.assertTrue(report["errors"])

    def test_missing_spec_file_exit_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, report = worker.run_worker(Path(tmp) / "nope.json", Path(tmp) / "out")
            self.assertEqual(code, worker.EXIT_INVALID_SPEC)
            self.assertIn("не читается", report["reason"])

    def test_malformed_json_exit_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            bad.write_text("{not json", encoding="utf-8")
            code, report = worker.run_worker(bad, Path(tmp) / "out")
            self.assertEqual(code, worker.EXIT_INVALID_SPEC)
            self.assertIn("JSON", report["reason"])


@unittest.skipUnless(FFMPEG and FFPROBE,
                     "нужны реальные ffmpeg/ffprobe; локально их нет — проверит CI")
class RealMediaIntegrationTests(unittest.TestCase):
    """Настоящий рендер из фикстуры + независимая ffprobe-проверка."""

    def test_real_clip_five_seconds_with_video_and_audio(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "out"
            code, report = worker.run_worker(FIXTURE, out_dir)
            self.assertEqual(code, worker.EXIT_OK, msg=json.dumps(report, ensure_ascii=False))
            clip = out_dir / "hello.mp4"
            receipt = json.loads((out_dir / "receipt.json").read_text(encoding="utf-8"))
            # Клип реален и ненулевой.
            self.assertTrue(clip.is_file())
            self.assertGreater(clip.stat().st_size, 10000)
            # Receipt связывает артефакт с содержимым.
            self.assertEqual(receipt["clip_sha256"], worker.sha256_file(clip))
            self.assertEqual(receipt["spec_sha256"],
                             hashlib.sha256(FIXTURE.read_bytes()).hexdigest())
            self.assertTrue(receipt["ffmpeg_version"].startswith("ffmpeg version"))
            # Независимая проверка ffprobe (не через код воркера).
            proc = subprocess.run(
                [FFPROBE, "-v", "error", "-show_streams", "-show_format",
                 "-of", "json", str(clip)],
                capture_output=True, text=True, timeout=60, check=True)
            data = json.loads(proc.stdout)
            codecs = {s["codec_type"]: s.get("codec_name") for s in data["streams"]}
            self.assertEqual(codecs.get("video"), "h264")
            self.assertEqual(codecs.get("audio"), "aac")
            duration = float(data["format"]["duration"])
            self.assertAlmostEqual(duration, 5.0, delta=worker.DURATION_TOLERANCE_S)
            # Видеопоток — заявленного размера.
            video = [s for s in data["streams"] if s["codec_type"] == "video"][0]
            self.assertEqual((video["width"], video["height"]), (640, 360))

    def test_cli_entrypoint_end_to_end(self):
        """Тот же вызов, что в CI: python3 worker.py --spec ... --out-dir ..."""
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "cli_out"
            proc = subprocess.run(
                [sys.executable, str(HERE / "worker.py"),
                 "--spec", str(FIXTURE), "--out-dir", str(out_dir)],
                capture_output=True, text=True, timeout=300)
            self.assertEqual(proc.returncode, worker.EXIT_OK,
                             msg=proc.stdout + proc.stderr)
            report = json.loads(proc.stdout)
            self.assertEqual(report["status"], "OK")
            self.assertTrue((out_dir / "hello.mp4").is_file())
            self.assertTrue((out_dir / "receipt.json").is_file())


if __name__ == "__main__":
    unittest.main(verbosity=2)
