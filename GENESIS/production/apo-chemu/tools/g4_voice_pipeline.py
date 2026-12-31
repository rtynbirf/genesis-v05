#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""G4 ГОЛОСОВОЙ КОНВЕЙЕР «А ПОЧЕМУ?» — запись дублей по паспортам голосов.

Исполняет производственный контур РШ-016 (EP001/EP002) для новых эпизодов:
TTS по паспортам VOICE_CARDS_v1.md / PILOT_001_VOICE_DIRECTION.md →
пост-обработка → QC → обновление аудио-манифеста с SHA-256.

Паспорта (фиксированы; изменение — только через DECISIONS_LOG.md):
  Тим      chuichui  speed 1.1   («Импульс»: живой, торопливый)
  Мира     tongtong  speed 0.95   («Наблюдение»: тепло, ровно)
  Мира VO  tongtong  speed 0.92   (закадровые объясняющие реплики)
  Бип      xiaochen  speed 1.0    + пост-обработка: подъём тона ×1.25
           (kazi — паспортный голос EP003 — отклонён по факту замера:
           растяжение темпа ~6× (12.8 с на реплику 2.0 с); разрешённая
           альтернатива паспорта: xiaochen + тон ×1.25, РШ-016)
  Пиксель/Бублик — невербальные: зоофонограммы/SFX, НЕ TTS (VOICE_CARDS §правило).

Технический стандарт EP001/EP002 (сверен по assets/audio/ep001):
  WAV 24 кГц моно 16 бит; нормализация пика 0.89 (−1.01 dB);
  тишина краёв обрезана (порог −45 dB); внутренние паузы ≤ 0.45 с.

Подкоманды:
  record      — синтез (локально, нужен z-ai CLI) + пост-обработка + манифест
  postprocess — пост-обработка уже снятых raw-файлов
  verify      — QC без сети (для CI): формат/длительность/пик/SHA/манифест

Выход: JSON-отчёт; коды 0 PASS / 1 FAIL / 3 ошибка входов. stdlib + ffmpeg.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

PIPELINE = "g4_voice_pipeline 1.0.0"
PEAK_TARGET = 0.89          # линейный пик (−1.01 dB), стандарт EP001
SIL_THR_DB = -45.0          # порог тишины
PAUSE_MAX_S = 0.45          # внутренние паузы ≤ 0.45 с
SR = 24000

VOICE_PASSPORTS = {          # speaker → (voice, speed, pitch)
    "Тим": {"voice": "chuichui", "speed": 1.1, "pitch": 1.0},
    "Мира": {"voice": "tongtong", "speed": 0.95, "pitch": 1.0},
    "Мира VO": {"voice": "tongtong", "speed": 0.92, "pitch": 1.0},
    "Бип": {"voice": "xiaochen", "speed": 1.0, "pitch": 1.25},
}
SPEAKER_STEM = {"Тим": "tim", "Мира": "mira", "Мира VO": "mira", "Бип": "bip"}
NON_VERBAL = {"Бублик": "зоофонограмма (SFX-источник с provenance, не TTS)",
              "Пиксель": "невербальные реакции (SFX)",
              "Ансамбль": "песня: требуется вокальная запись (TTS не поёт)"}
CPS_MIN, CPS_MAX = 4.0, 25.0   # знаков в секунду: санити темпа русской речи


def ff(args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-y", *args],
                          capture_output=True, text=True, timeout=180)


def probe(path: Path) -> dict:
    p = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration,size", "-show_entries",
                        "stream=sample_rate,channels,bits_per_sample",
                        "-of", "json", str(path)], capture_output=True, text=True, timeout=60)
    d = json.loads(p.stdout)
    st = d["streams"][0]
    return {"duration_s": round(float(d["format"]["duration"]), 3),
            "sample_rate": int(st["sample_rate"]), "channels": int(st["channels"]),
            "bits": int(st.get("bits_per_sample") or 0), "bytes": int(d["format"]["size"])}


def peak_linear(path: Path) -> float:
    p = ff(["-i", str(path), "-af", "volumedetect", "-f", "null", "-"])
    m = re.search(r"max_volume:\s*(-?[\d.]+)\s*dB", p.stderr)
    if not m:
        raise RuntimeError("volumedetect: пик не найден")
    db = float(m.group(1))
    return 10 ** (db / 20.0)


def postprocess(raw: Path, out: Path, pitch: float) -> dict:
    """Обрезка краёв → сжатие пауз → тон → нормализация пика 0.89."""
    trim = ("silenceremove=start_periods=1:start_threshold=%gdB,"
            "areverse,silenceremove=start_periods=1:start_threshold=%gdB,areverse"
            % (SIL_THR_DB, SIL_THR_DB))
    pauses = ("silenceremove=stop_periods=-1:stop_duration=%g:stop_threshold=%gdB:stop_silence=0.35"
              % (PAUSE_MAX_S, SIL_THR_DB))
    pitch_af = "" if abs(pitch - 1.0) < 1e-6 else ",asetrate=%d,aresample=%d" % (
        round(SR * pitch), SR)
    # проход 1: форма (без нормализации)
    tmp = out.with_suffix(".pre.wav")
    r = ff(["-i", str(raw), "-af", trim + "," + pauses + pitch_af,
            "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(tmp)])
    if r.returncode != 0:
        return {"error": "ffmpeg form: " + r.stderr[-300:]}
    # проход 2: нормализация пика (детерминированная, по замеру)
    pk = peak_linear(tmp)
    if pk <= 0:
        return {"error": "тишина после обработки"}
    import math
    gain_db = 20.0 * math.log10(PEAK_TARGET / pk)
    r = ff(["-i", str(tmp), "-af", "volume=%gdB" % gain_db,
            "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(out)])
    tmp.unlink(missing_ok=True)
    if r.returncode != 0:
        return {"error": "ffmpeg norm: " + r.stderr[-300:]}
    return {"ok": True, "gain_db": round(gain_db, 2)}


def tts(text: str, voice: str, speed: float, out: Path) -> bool:
    r = subprocess.run(["z-ai", "tts", "-i", text, "-o", str(out),
                        "--voice", voice, "--speed", str(speed), "--format", "wav"],
                       capture_output=True, text=True, timeout=300)
    return r.returncode == 0 and out.exists() and out.stat().st_size > 400


def qc_dub(path: Path, text: str) -> list[str]:
    errs = []
    info = probe(path)
    if info["sample_rate"] != SR:
        errs.append("sample_rate %d != %d" % (info["sample_rate"], SR))
    if info["channels"] != 1:
        errs.append("channels %d != 1" % info["channels"])
    if info["bits"] != 16:
        errs.append("bits %d != 16" % info["bits"])
    if not (0.4 <= info["duration_s"] <= 30.0):
        errs.append("длительность %g с вне окна" % info["duration_s"])
    cps = len(text) / info["duration_s"] if info["duration_s"] > 0 else 0
    if not (CPS_MIN <= cps <= CPS_MAX):
        errs.append("темп %.1f зн/с вне [%g, %g] — проверить синтез" % (cps, CPS_MIN, CPS_MAX))
    pk = peak_linear(path)
    if pk > PEAK_TARGET + 0.02:
        errs.append("пик %.3f > %.2f (клиппинг-риск)" % (pk, PEAK_TARGET))
    if pk < 0.5 * PEAK_TARGET:
        errs.append("пик %.3f аномально низкий" % pk)
    return errs


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def load_manifest(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def cue_targets(manifest: dict) -> list[dict]:
    """Диалоговые cue к записи: TODO или разблокированные ревью (событие dialogue)."""
    out = []
    for it in manifest["items"]:
        if it.get("event") != "dialogue":
            continue
        if it.get("performer") in NON_VERBAL:
            continue
        if it.get("status") == "TODO":
            out.append(it)
        elif it.get("status") == "RECORD_AFTER_REVIEW" and it.get("review_pass"):
            out.append(it)
    return out


def do_record(mf_path: Path, out_dir: Path, raw_dir: Path, apply: bool) -> int:
    manifest = load_manifest(mf_path)
    targets = cue_targets(manifest)
    if not targets:
        print(json.dumps({"verdict": "FAIL", "errors": ["нет диалоговых cue со статусом TODO"]},
                         ensure_ascii=False))
        return 1
    out_dir.mkdir(parents=True, exist_ok=True)
    raw_dir.mkdir(parents=True, exist_ok=True)
    report, n = {"tool": PIPELINE, "dubs": []}, 0
    for i, it in enumerate(targets, 1):
        speaker = it["performer"]
        pp = VOICE_PASSPORTS.get(speaker)
        if pp is None:
            report["dubs"].append({"cue_id": it["cue_id"], "error": "нет паспорта: %s" % speaker})
            continue
        stem = SPEAKER_STEM[speaker]
        fname = "v%02d_s%d_%s.wav" % (i, it["scene"], stem)
        out, raw = out_dir / fname, raw_dir / (fname + ".raw.wav")
        rel = str(out.relative_to(out_dir))                       # vNN_sX_stem.wav
        rec = {"cue_id": it["cue_id"], "file": "assets/audio/ep003/" + rel,
               "speaker": speaker, "voice": pp["voice"], "speed": pp["speed"], "pitch": pp["pitch"]}
        if apply:
            if not tts(it["text"], pp["voice"], pp["speed"], raw):
                report["dubs"].append({**rec, "error": "TTS не удался"})
                continue
        elif not raw.exists():
            report["dubs"].append({**rec, "error": "нет raw (record --apply)"})
            continue
        post = postprocess(raw, out, pp["pitch"])
        if "error" in post:
            report["dubs"].append({**rec, **post})
            continue
        errs = qc_dub(out, it["text"])
        info = probe(out)
        rec.update({**post, "duration_s": info["duration_s"], "sha256": sha256(out),
                    "qc": "PASS" if not errs else errs})
        # манифест: cue → файл
        for m in manifest["items"]:
            if m["cue_id"] == it["cue_id"]:
                m["audio_asset"] = rec["file"]
                m["takes"] = 1
                m["status"] = "RECORDED"
        n += 1
        report["dubs"].append(rec)
    ok = all(not d.get("error") and d.get("qc") == "PASS" for d in report["dubs"])
    report["verdict"] = "PASS" if ok and n == len(targets) else "FAIL"
    report["recorded"] = n
    report["total"] = len(targets)
    if apply and ok:
        mf_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                           encoding="utf-8")
        (out_dir / "voice_manifest_g4.json").write_text(
            json.dumps({"tool": PIPELINE, "standard": "WAV 24kHz mono 16-bit, peak 0.89, "
                        "edge-silence trimmed (-45dB), pauses <=0.45s, Beep pitch x1.25 "
                        "(kazi rejected: ~6x tempo stretch, measured 12.8s vs 2.0s)",
                        "dubs": report["dubs"]}, ensure_ascii=False, indent=1) + "\n",
            encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1))
    return 0 if report["verdict"] == "PASS" else 1


def do_verify(mf_path: Path, out_dir: Path) -> int:
    """QC без сети и без записи: для CI. Сверяет RECORDED-кью с файлами."""
    manifest = load_manifest(mf_path)
    errs = []
    for it in manifest["items"]:
        if it.get("status") != "RECORDED":
            continue
        p = out_dir / Path(it["audio_asset"]).name
        if not p.exists():
            errs.append("%s: файла нет" % it["cue_id"])
            continue
        e = qc_dub(p, it.get("text") or "")
        if e:
            errs.append("%s: %s" % (it["cue_id"], "; ".join(e)))
        elif sha256(p) != next((d.get("sha256") for d in
                                json.loads((out_dir / "voice_manifest_g4.json").read_text(encoding="utf-8"))["dubs"]
                                if d.get("cue_id") == it["cue_id"]), None):
            errs.append("%s: SHA-256 разошёлся с voice_manifest" % it["cue_id"])
    print(json.dumps({"tool": PIPELINE, "mode": "verify",
                      "verdict": "PASS" if not errs else "FAIL", "errors": errs},
                     ensure_ascii=False, indent=1))
    return 0 if not errs else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="G4 голосовой конвейер")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("record")
    r.add_argument("--manifest", required=True, type=Path)
    r.add_argument("--out-dir", required=True, type=Path)
    r.add_argument("--raw-dir", default="/tmp/g4_raw", type=Path)
    r.add_argument("--apply", action="store_true", help="синтезировать (иначе только пост-обработка raw)")
    v = sub.add_parser("verify")
    v.add_argument("--manifest", required=True, type=Path)
    v.add_argument("--out-dir", required=True, type=Path)
    a = ap.parse_args(argv)
    if a.cmd == "record":
        return do_record(a.manifest, a.out_dir, a.raw_dir, a.apply)
    return do_verify(a.manifest, a.out_dir)


if __name__ == "__main__":
    sys.exit(main())
