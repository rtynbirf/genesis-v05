"""Unit-тесты QC-отчёта пост-лимитерной громкости EP001 (issue #62).

Проверяет `build_loudness_report()` из scripts/gen_ep001_final.py: полный набор
полей второго прохода loudnorm (integrated LUFS, true peak, LRA, threshold) не
теряется при парсинге; измерение привязано к SHA-256 и формату точного финального
WAV; прогнозные поля loudnorm (output_*) отделены от измерения мастера.

REAL_SECOND_PASS_STDERR — фактическая форма stderr ffmpeg loudnorm,
записанная при анализе закоммиченного ep001_final_mix_v1.wav (совпадает с
input-полями исторического assets/release/ep001/qc/loudness_report.json):
после JSON идут служебные строки ffmpeg, которые парсер обязан отбрасывать.
"""
import hashlib
import json
import sys
import tempfile
import unittest
import wave
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "scripts"))

import gen_ep001_final  # noqa: E402

REAL_SECOND_PASS_STDERR = """[Parsed_loudnorm_0 @ 0x7f9ffc001d80]
{
\t"input_i" : "-16.38",
\t"input_tp" : "-0.94",
\t"input_lra" : "25.40",
\t"input_thresh" : "-30.12",
\t"output_i" : "-16.22",
\t"output_tp" : "-1.50",
\t"output_lra" : "22.20",
\t"output_thresh" : "-29.87",
\t"normalization_type" : "dynamic",
\t"target_offset" : "0.22"
}
[out#0/null @ 0x560dd351a700] video:0KiB audio:97500KiB subtitle:0KiB other streams:0KiB global headers:0KiB muxing overhead: unknown
size=N/A time=00:04:20.00 bitrate=N/A speed=82.8x
"""

FRAMES = 6000  # 0.25 с при 24 кГц — формат реального мастера EP001


def make_wav(path: Path) -> bytes:
    """Мини-WAV в формате финального мастера EP001: 24 кГц, mono, s16le."""
    with wave.open(str(path), "wb") as wf:
        wf.setframerate(24000)
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.writeframes(b"\x01\x00" * FRAMES)
    return path.read_bytes()


class BuildLoudnessReportTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(dir=REPO)
        self.addCleanup(self._tmp.cleanup)
        self.final_wav = Path(self._tmp.name) / "ep001_final_mix_v1.wav"
        self.wav_bytes = make_wav(self.final_wav)
        self.report = gen_ep001_final.build_loudness_report(
            REAL_SECOND_PASS_STDERR, self.final_wav)

    def test_full_second_pass_field_set_not_lost(self):
        """Полный набор полей второго прохода; true peak не теряется."""
        m = self.report["final_output_measurement"]
        self.assertEqual(m["integrated_lufs"], -16.38)
        self.assertEqual(m["true_peak_dbtp"], -0.94)
        self.assertEqual(m["lra_lu"], 25.40)
        self.assertEqual(m["threshold_lufs"], -30.12)
        self.assertIn("source", m)

    def test_sha_bound_to_exact_final_wav(self):
        digest = hashlib.sha256(self.wav_bytes).hexdigest()
        self.assertEqual(self.report["measured_file_sha256"], digest)
        self.assertRegex(digest, r"^[0-9a-f]{64}$")

    def test_audio_format_recorded(self):
        fmt = self.report["audio_format"]
        self.assertEqual(fmt["sample_rate_hz"], 24000)
        self.assertEqual(fmt["channels"], 1)
        self.assertEqual(fmt["sample_width_bytes"], 2)
        self.assertEqual(fmt["frames"], FRAMES)
        self.assertEqual(fmt["duration_seconds"], FRAMES / 24000)

    def test_measured_file_is_repo_relative(self):
        self.assertEqual(
            self.report["measured_file"],
            str(self.final_wav.relative_to(REPO)))

    def test_input_measurement_vs_loudnorm_recommendation_separated(self):
        """Прогноз нормализации (output_*) не смешивается с измерением мастера."""
        m = self.report["final_output_measurement"]
        rec = self.report["loudnorm_recommendation_not_measurement"]
        self.assertEqual(rec["output_i"], "-16.22")
        self.assertEqual(rec["output_tp"], "-1.50")
        self.assertNotEqual(m["true_peak_dbtp"], float(rec["output_tp"]))
        # измерение мастера живёт в final_output_measurement, не в прогнозе
        self.assertNotIn("output_tp", m)
        self.assertNotIn("integrated_lufs", rec)

    def test_trailing_ffmpeg_log_lines_tolerated(self):
        """Служебные строки ffmpeg после JSON не ломают парсинг."""
        noisy = REAL_SECOND_PASS_STDERR + "extra line without braces\n"
        report = gen_ep001_final.build_loudness_report(noisy, self.final_wav)
        self.assertEqual(
            report["final_output_measurement"]["true_peak_dbtp"], -0.94)

    def test_raw_loudnorm_json_preserved(self):
        raw = self.report["raw_ffmpeg_loudnorm_json"]
        self.assertEqual(raw["input_tp"], "-0.94")
        self.assertEqual(raw["target_offset"], "0.22")
        self.assertEqual(raw["normalization_type"], "dynamic")

    def test_report_schema_and_json_serializable(self):
        self.assertEqual(self.report["schema_version"], "2.0")
        self.assertEqual(self.report["measurement_stage"],
                         "actual_final_post_limiter_wav")
        self.assertEqual(self.report["targets"],
                         {"integrated_lufs": -16.0,
                          "true_peak_dbtp_max": -1.5,
                          "lra_lu": 11.0})
        text = json.dumps(self.report, ensure_ascii=False, indent=2) + "\n"
        self.assertEqual(json.loads(text), self.report)


if __name__ == "__main__":
    unittest.main()
