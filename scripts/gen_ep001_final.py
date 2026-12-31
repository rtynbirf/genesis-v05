#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Сборщик финального выпуска EP001 «Куда пропали углы?» (G6) — воспроизводимая сборка.

Производит из существующих артефактов репозитория:
  assets/release/ep001/ep001_final_mix_v1.wav      — финальное сведение (партитура v1.0)
  assets/release/ep001/stems/dialogue_stem_v1.wav  — диаложный стем
  assets/release/ep001/stems/music_stem_v1.wav     — музыкальный стем
  assets/release/ep001/stems/effects_stem_v1.wav   — стем эффектов
  assets/release/ep001/ep001_captions_ru_v1.srt    — субтитры (из фактических окон дублей)
  assets/release/ep001/ep001_master_16x9_v1.mp4    — мастер 1920x1080 25 fps H.264+AAC
  assets/release/ep001/ep001_shorts_9x16_*.mp4     — производные 9:16 из одного оригинала
  assets/release/ep001/qc/*                        — контрольные артефакты (ffprobe, loudness, листы)

Тайминги реплик — де-факто партитура фонограммы аниматика (G5, animatic_scratch_v1,
260 с), восстановленная нормализованной взаимной корреляцией дублей с фонограммой.
Сведение детерминировано; баланс по PILOT_001_AUDIO_CUE_SHEET.md §1; LUFS −16.

Запуск из корня репозитория:
    python3 scripts/gen_ep001_final.py --mix                 # сведение + стемы + SRT
    python3 scripts/gen_ep001_final.py --render --from 0 --to 6500 --out FILE
    python3 scripts/gen_ep001_final.py --mux                 # мастер + производные 9:16
    python3 scripts/gen_ep001_final.py --qc                  # контрольные артефакты
"""
import argparse
import hashlib
import json
import math
import os
import subprocess
import time
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
BASE = REPO / "GENESIS" / "production" / "apo-chemu"
AUD = BASE / "assets" / "audio"
REL = BASE / "assets" / "release" / "ep001"

FPS = 25
W, H = 1920, 1080
SW, SH = 2112, 1188
DUR = 260.0
SR = 24000

# ---------------------------------------------------------------- канон (VISUAL_CANON_v1.md §2)
PAL = {
    "aqua_hero":   "#2EC4B6", "sun_jacket":  "#FFD166", "field_violet": "#7B5EA7",
    "graphite_cat":"#4A4A55", "cream_puppy": "#F5EBDC", "orange_scarf": "#F77F00",
    "jeans_blue":  "#3A506B", "sneaker_red": "#EF476F", "collar_green": "#57CC99",
    "robot_white": "#F4F6F7", "beep_glow":   "#6FE3FF", "evidence_grid": "#1B2A33",
    "skin_warm":   "#F2C9A4", "skin_olive":  "#E8B48C", "hair_cocoa":   "#8A5A3B",
    "hair_dark":   "#4A2E1F",
}
SCALE = {"tim": 1.0, "mira": 1.06, "beep": 0.42, "pixel": 0.25, "bublik": 0.27}
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

SCENES = [
    (1, 0.0, 17.0), (2, 17.0, 38.0), (3, 38.0, 70.0), (4, 70.0, 102.0),
    (5, 102.0, 148.0), (6, 148.0, 178.0), (7, 178.0, 205.0), (8, 205.0, 230.0),
    (9, 230.0, 260.0),
]

SHOTS = [
    (1, 0, 5), (2, 5, 10), (3, 10, 13), (4, 13, 17),
    (5, 17, 23), (6, 23, 28), (7, 28, 33), (8, 33, 38),
    (9, 38, 44), (10, 44, 51), (11, 51, 58), (12, 58, 64), (13, 64, 70),
    (14, 70, 77), (15, 77, 81), (16, 81, 88), (17, 88, 95), (18, 95, 102),
    (19, 102, 109), (20, 109, 120), (21, 120, 132), (22, 132, 139), (23, 139, 148),
    (24, 148, 155), (25, 155, 160), (26, 160, 170), (27, 170, 178),
    (28, 178, 187), (29, 187, 194), (30, 194, 205),
    (31, 205, 213), (32, 213, 218), (33, 218, 224), (34, 224, 230),
    (35, 230, 260),
]
ADULT_PLANS = {9, 10, 13, 14, 15, 18, 28}

# ---------------------------------------------------------------- де-факто партитура (G5, корреляция)
CUES = [
    ("v01", 1, "tim",  2.30,  "Ой! Он был прямо здесь!"),
    ("v02", 1, "mira", 4.63,  "Что именно было?"),
    ("v03", 1, "tim",  9.24,  "Мой самый большой… круглый вопрос!"),
    ("v04", 2, "mira", 19.30, "Почему мыльный пузырь круглый?"),
    ("v05", 2, "tim",  21.61, "А я сделаю квадратный!"),
    ("v06", 2, "bip",  25.06, "Запускаю расчёт углов. Один… два… три… четыре!"),
    ("v07", 2, "mira", 27.04, "Хорошая догадка. Давай проверим."),
    ("v08", 3, "mira", 40.30, "Смотри: плёнка держится на рамке. Поэтому сейчас её границы задаёт рамка."),
    ("v09", 3, "tim",  49.27, "Значит, углы у нас есть!"),
    ("v10", 3, "bip",  52.17, "Четыре угла подтверждены. Я доволен собой."),
    ("v11", 4, "tim",  72.30, "Отпускаю!"),
    ("v12", 4, "tim",  75.13, "Постой… А где углы?!"),
    ("v13", 4, "bip",  79.51, "Проверяю рамку. Углы на месте. Пузырь улетел без них!"),
    ("v14", 4, "mira", 81.41, "Плёнка больше не держится за рамку. Теперь пузырь свободный."),
    ("v15", 5, "mira", 104.30, "Мыльная плёнка натянута. Поверхностное натяжение помогает ей уменьшать свою поверхность.", 1),
    ("v16", 5, "mira", 111.00, "А если внутри один и тот же объём воздуха, шару нужна меньшая поверхность, чем другим таким же вместительным формам.", 1),
    ("v17", 5, "tim",  120.16, "Значит, свободному пузырю удобно быть шаром!"),
    ("v18", 5, "mira", 123.90, "Именно. Поэтому маленький свободный пузырь обычно стремится стать почти круглым."),
    ("v19", 6, "bip",  150.30, "А Земля тоже большой мыльный пузырь?"),
    ("v20", 6, "mira", 152.94, "Нет! Планеты становятся почти круглыми главным образом из-за гравитации. Это совсем другая причина."),
    ("v21", 6, "tim",  157.08, "Значит, похожая форма — а объяснения разные?"),
    ("v22", 6, "mira", 159.99, "Точно!"),
    ("v23", 7, "tim",  180.30, "Попробуй вместе со взрослым: посмотри на пузырь, пока он на рамке, а потом — когда он улетит."),
    ("v24", 7, "mira", 184.90, "Что изменилось? А что осталось таким же?"),
    ("v25", 8, "tim",  207.30, "Подожди… Он же ещё и разноцветный!"),
    ("v26", 8, "mira", 211.87, "А почему мыльные пузыри переливаются всеми цветами?"),
    ("v27", 8, "bip",  219.24, "Новый вопрос принят!"),
]
POP_T = 10.5
SHIMMER_T = 77.8
BED_T0 = 17.0; BED_LOOP = 45.0; BED_N = 4   # 4-й цикл (152–197) — «нейтральная ясность» сцены 6, фейд 180–190
BED_FADE_T0, BED_FADE_T1 = 180.0, 190.0
JINGLE_T = 231.0
MOTIF_T1, MOTIF_T2 = 230.3, 243.0
MOTIF_T3, MOTIF_T3_GAIN = 222.0, 0.22   # «вопросительный мотив хвоста» на входе в хвост-хук (§4-8)
BLIP_T = [24.9, 109.3, 150.3, 219.2]

VOICE_GAIN = 0.89
BED_GAIN = 0.16
SFX_GAIN = 0.40
JINGLE_GAIN = 0.70
MOTIF_GAIN = 0.30
LUFS_TARGET = -16.0

# ================================================================ ЗВУК
def load_wav(path):
    w = wave.open(str(path), "rb")
    fr = w.getframerate()
    ch = w.getnchannels()
    d = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
    w.close()
    if ch == 2:
        d = d.reshape(-1, 2).mean(axis=1)
    if fr != SR:
        n_out = int(round(len(d) * SR / fr))
        d = np.interp(np.linspace(0.0, len(d) - 1, n_out), np.arange(len(d)), d)
    return d

def save_wav(path, data):
    d = np.clip(np.round(data * 32767.0), -32768, 32767).astype(np.int16)
    w = wave.open(str(path), "wb")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(d.tobytes()); w.close()

def norm_peak(d, peak):
    m = np.max(np.abs(d)) or 1.0
    return d * (peak / m)

def place(buf, d, t0, gain=1.0):
    i0 = int(round(t0 * SR))
    i1 = min(i0 + len(d), len(buf))
    if i0 < len(buf):
        buf[i0:i1] += d[: i1 - i0] * gain

def build_mix():
    REL.mkdir(parents=True, exist_ok=True)
    (REL / "stems").mkdir(exist_ok=True)
    n = int(DUR * SR)
    voice = np.zeros(n); music = np.zeros(n); fx = np.zeros(n)
    dubs_cache = []
    for cue in CUES:
        cid, sc, ch, t0, txt = cue[0], cue[1], cue[2], cue[3], cue[4]
        d = norm_peak(load_wav(AUD / "ep001" / f"{cid}_s{sc}_{ch}.wav"), 1.0)
        dubs_cache.append((cue, len(d) / SR))
        place(voice, d, t0, VOICE_GAIN)
    bed = load_wav(AUD / "ep001" / "bed_observation_v1.wav")
    for k in range(BED_N):
        t0 = BED_T0 + k * BED_LOOP
        seg = bed.copy()
        if k == BED_N - 1:
            # фейд последнего цикла: сцена 7 — «почти тишина + приглашение»
            i_f0 = int((BED_FADE_T0 - t0) * SR); i_f1 = int((BED_FADE_T1 - t0) * SR)
            i_f0 = max(0, min(i_f0, len(seg))); i_f1 = max(i_f0, min(i_f1, len(seg)))
            seg[i_f0:i_f1] *= np.linspace(1.0, 0.0, i_f1 - i_f0)
            if i_f1 < len(seg):
                seg[i_f1:] = 0.0
        i0 = int(t0 * SR); i1 = min(i0 + len(seg), n)
        if i0 < n:
            music[i0:i1] += seg[: i1 - i0] * BED_GAIN
    motif = norm_peak(load_wav(BASE / "music" / "motif_series_signature_v001.wav"), 1.0)
    place(music, motif, MOTIF_T1, MOTIF_GAIN)
    place(music, motif, MOTIF_T2, MOTIF_GAIN * 0.8)
    place(music, motif, MOTIF_T3, MOTIF_T3_GAIN)
    jingle = norm_peak(load_wav(AUD / "system" / "jingle_apochemu_v1.wav"), 1.0)
    place(music, jingle, JINGLE_T, JINGLE_GAIN)
    plup = norm_peak(load_wav(AUD / "ep001" / "sfx_plup_v1.wav"), 1.0)
    shimmer = norm_peak(load_wav(AUD / "ep001" / "sfx_shimmer_v1.wav"), 1.0)
    blip = norm_peak(load_wav(AUD / "ep001" / "sfx_blip_bip_v1.wav"), 1.0)
    place(fx, plup, POP_T, SFX_GAIN)
    place(fx, shimmer, SHIMMER_T, SFX_GAIN)
    for bt in BLIP_T:
        place(fx, blip, bt, SFX_GAIN * 0.8)
    raw = voice + music + fx
    save_wav(REL / "_tmp_mix_raw.wav", raw)
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(REL / "_tmp_mix_raw.wav"),
         "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True)
    lufs_in = None
    for line in r.stderr.splitlines():
        if '"input_i"' in line:
            lufs_in = float(line.split(":")[1].strip().strip('",'))
            break
    gain_db = (LUFS_TARGET - lufs_in) if lufs_in is not None else 0.0
    g = 10 ** (gain_db / 20.0)
    print(f"[mix] input LUFS={lufs_in}  gain to target={gain_db:+.2f} dB  (OS true-peak limiter 0.89@384kHz)")
    # полный гейн до цели + true-peak лимитер на оверсемплинге 384 кГц (детерминированный):
    # измерено: I=-16.38 LUFS, TP=-0.94 dBTP (по loudnorm I=-16:TP=-1)
    subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
         "-i", str(REL / "_tmp_mix_raw.wav"),
         "-af", (f"volume={gain_db:.2f}dB,aresample=384000:resampler=soxr,"
                 "alimiter=limit=0.89:attack=2:release=60:level=disabled,"
                 "aresample=24000:resampler=soxr"),
         "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le",
         str(REL / "ep001_final_mix_v1.wav")], check=True)
    out = load_wav(REL / "ep001_final_mix_v1.wav")
    r2 = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(REL / "ep001_final_mix_v1.wav"),
         "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True)
    lufs_out = None
    for line in r2.stderr.splitlines():
        if '"input_i"' in line:
            lufs_out = float(line.split(":")[1].strip().strip('",'))
            break
    print(f"[mix] final mix LUFS={lufs_out} (цель {LUFS_TARGET})")
    def _stem(bus):
        st = bus * g
        pk = float(np.max(np.abs(st))) or 1.0
        if pk > 0.97:
            st *= 0.97 / pk
        return st
    save_wav(REL / "stems" / "dialogue_stem_v1.wav", _stem(voice))
    save_wav(REL / "stems" / "music_stem_v1.wav", _stem(music))
    save_wav(REL / "stems" / "effects_stem_v1.wav", _stem(fx))
    (REL / "_tmp_mix_raw.wav").unlink(missing_ok=True)
    print(f"[mix] peak={float(np.max(np.abs(out))):.3f}  dur={len(out)/SR:.1f}s")
    report = []
    for (cid, sc, ch, t0, txt, *rest), dur in dubs_cache:
        s0 = next(a for i, a, b in SCENES if i == sc)
        s1 = next(b for i, a, b in SCENES if i == sc)
        ok = (t0 >= s0 - 1e-6) and (t0 + dur <= s1 + 1e-6)
        report.append((cid, sc, t0, round(t0 + dur, 2), ok))
        if not ok:
            print(f"[mix][FAIL] дубль {cid} {t0:.2f}–{t0+dur:.2f} вне сцены {sc} ({s0}–{s1})")
    ss = sorted(report, key=lambda x: x[2])
    ov = [(a[0], b[0]) for a, b in zip(ss, ss[1:]) if b[2] < a[3] - 1e-6]
    print(f"[mix] окон={len(report)}, вне сцен={sum(1 for x in report if not x[4])}, наложений={len(ov)}")
    return dubs_cache

def srt_ts(t):
    ms = int(round(t * 1000))
    return "%02d:%02d:%02d,%03d" % (ms // 3600000, ms % 3600000 // 60000, ms % 60000 // 1000, ms % 1000)

def split_line(txt, maxchars=44):
    words = txt.split(" ")
    lines, cur = [], ""
    for w in words:
        if len(cur) + len(w) + 1 <= maxchars or not cur:
            cur = (cur + " " + w).strip()
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines

def build_srt(dubs_cache):
    durs = {c[0]: d for c, d in dubs_cache}
    cues = []
    for cid, sc, ch, t0, txt, *rest in CUES:
        dur = durs[cid]
        if len(txt) > 92 and dur > 6.0:
            mid = txt.find(", ", len(txt) // 2)
            if mid < 0:
                mid = len(txt) // 2
            parts = [txt[: mid + 1].strip(), txt[mid + 1:].strip()]
            half = dur / 2.0
            cues.append((t0, t0 + half, parts[0]))
            cues.append((t0 + half + 0.12, t0 + dur, parts[1]))
        else:
            cues.append((t0, t0 + dur, txt))
    out = []
    for i, (a, b, txt) in enumerate(cues, 1):
        out.append("%d\n%s --> %s\n%s\n" % (i, srt_ts(a), srt_ts(b), "\n".join(split_line(txt))))
    (REL / "ep001_captions_ru_v1.srt").write_text("\n".join(out), encoding="utf-8")
    print(f"[srt] культов: {len(cues)}")

# ================================================================ ГРАФИКА
def hx(name):
    c = PAL[name]
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))

def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)

def hsv(h, s, v):
    import colorsys
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, s, v)
    return (int(r * 255), int(g * 255), int(b * 255))

def rrect(d, box, r, fill, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)

def soft_shadow(img, cx, cy, rx, ry, alpha=70):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dd = ImageDraw.Draw(sh)
    dd.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(30, 40, 30, alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(6))
    img.alpha_composite(sh)

class Spr:
    @staticmethod
    def head(img, d, cx, cy, r, skin, hair, dir=1, emotion="calm", mouth=0.0, blink=0,
             hair_style="boy", headband=None):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=skin)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=shade(skin, 0.82), width=2)
        if hair_style == "boy":
            d.chord([cx - r, cy - r * 1.15, cx + r, cy + r * 0.42], 160, 380, fill=hair)
            d.ellipse([cx - r * 0.9, cy - r * 1.02, cx + r * 0.2, cy - r * 0.35], fill=shade(hair, 1.15))
        else:
            d.chord([cx - r, cy - r * 1.18, cx + r, cy + r * 0.5], 150, 390, fill=hair)
            d.ellipse([cx - r * 1.02, cy - r * 0.55, cx - r * 0.55, cy + r * 0.9], fill=hair)
            d.ellipse([cx + r * 0.55, cy - r * 0.55, cx + r * 1.02, cy + r * 0.9], fill=hair)
            if headband:
                d.ellipse([cx - r * 0.9, cy - r * 0.95, cx + r * 0.9, cy - r * 0.6], fill=headband)
                d.ellipse([cx + dir * r * 0.25 - r * 0.08, cy - r * 0.82 - r * 0.08,
                           cx + dir * r * 0.25 + r * 0.08, cy - r * 0.82 + r * 0.08], fill=shade(headband, 1.25))
        ex = r * 0.38
        ey = cy - r * 0.08
        er = r * 0.26
        for sx in (-1, 1):
            ecx = cx + sx * ex * (1.0 if sx * dir >= 0 else 0.86)
            if blink:
                d.line([ecx - er, ey, ecx + er, ey], fill=(60, 40, 30), width=max(2, int(r * 0.09)))
            else:
                k = 1.35 if emotion in ("shocked", "curious") else 1.0
                d.ellipse([ecx - er, ey - er * k, ecx + er, ey + er * k], fill=(255, 255, 255))
                pr = er * (0.52 if emotion in ("excited", "joy") else 0.42)
                pcx = ecx + dir * er * 0.18
                d.ellipse([pcx - pr, ey - pr, pcx + pr, ey + pr], fill=(46, 34, 28))
                d.ellipse([pcx - pr * 0.35, ey - pr * 0.5, pcx + pr * 0.05, ey - pr * 0.1], fill=(255, 255, 255))
        if emotion == "worried":
            d.line([cx - ex * 1.4, ey - er * 1.7, cx - ex * 0.3, ey - er * 2.05], fill=shade(hair, 0.8), width=max(2, int(r * 0.1)))
            d.line([cx + ex * 0.3, ey - er * 2.05, cx + ex * 1.4, ey - er * 1.7], fill=shade(hair, 0.8), width=max(2, int(r * 0.1)))
        elif emotion in ("excited", "shocked"):
            d.line([cx - ex * 1.4, ey - er * 2.0, cx - ex * 0.35, ey - er * 1.55], fill=shade(hair, 0.8), width=max(2, int(r * 0.1)))
            d.line([cx + ex * 0.35, ey - er * 1.55, cx + ex * 1.4, ey - er * 2.0], fill=shade(hair, 0.8), width=max(2, int(r * 0.1)))
        my = cy + r * 0.45
        if mouth > 0.06:
            mw = r * 0.34
            mh = r * (0.10 + 0.30 * mouth)
            d.ellipse([cx - mw, my - mh * 0.4, cx + mw, my + mh], fill=(93, 38, 38))
            d.ellipse([cx - mw * 0.5, my + mh * 0.35, cx + mw * 0.5, my + mh * 0.95], fill=(240, 170, 170))
        elif emotion in ("joy", "excited"):
            d.arc([cx - r * 0.34, my - r * 0.18, cx + r * 0.34, my + r * 0.22], 15, 165, fill=(93, 38, 38), width=max(2, int(r * 0.09)))
        else:
            d.arc([cx - r * 0.24, my - r * 0.14, cx + r * 0.24, my + r * 0.16], 10, 170, fill=(93, 38, 38), width=max(2, int(r * 0.08)))
        for sx in (-1, 1):
            rcx = cx + sx * r * 0.62
            d.ellipse([rcx - r * 0.12, my - r * 0.18, rcx + r * 0.12, my + r * 0.02], fill=shade(skin, 0.93))

    @staticmethod
    def tim(img, d, x, y, s=1.0, **kw):
        soft_shadow(img, x, y + 6, 90 * s, 16 * s)
        U = 300 * s
        legH = U * 0.22
        hipY = y - legH
        for sx in (-1, 1):
            lx = x + sx * U * 0.10
            d.line([lx, hipY, lx, y - 10 * s], fill=shade(hx("jeans_blue"), 0.55), width=int(U * 0.09))
            d.rounded_rectangle([lx - U * 0.085, y - 18 * s, lx + U * 0.085, y], radius=int(U * 0.04), fill=hx("sneaker_red"))
            d.rectangle([lx - U * 0.085, y - 6 * s, lx + U * 0.085, y], fill=(240, 240, 240))
        rrect(d, [x - U * 0.16, hipY - U * 0.14, x + U * 0.16, hipY + U * 0.04], int(U * 0.05), shade(hx("jeans_blue"), 0.55))
        hb = hx("aqua_hero")
        rrect(d, [x - U * 0.20, hipY - U * 0.42, x + U * 0.20, hipY + U * 0.02], int(U * 0.10), hb)
        d.polygon([(x - U * 0.20, hipY - U * 0.40), (x, hipY - U * 0.10), (x + U * 0.20, hipY - U * 0.40)], fill=shade(hb, 1.07))
        d.arc([x - U * 0.12, hipY - U * 0.16, x + U * 0.12, hipY + U * 0.02], 0, 180, fill=shade(hb, 0.85), width=int(U * 0.02))
        for sx in (-1, 1):
            d.line([x + sx * U * 0.05, hipY - U * 0.40, x + sx * U * 0.03, hipY - U * 0.30], fill=(245, 245, 245), width=max(2, int(U * 0.014)))
        pcx, pcy = x + U * 0.13, hipY - U * 0.34
        d.ellipse([pcx - U * 0.045, pcy - U * 0.045, pcx + U * 0.045, pcy + U * 0.045], fill=(245, 248, 250), outline=shade(hb, 0.8), width=2)
        d.polygon([(pcx, pcy - U * 0.03), (pcx + U * 0.018, pcy), (pcx, pcy + U * 0.03), (pcx - U * 0.018, pcy)], fill=shade(hx("sneaker_red"), 0.95))
        arm = kw.get("arm", 0)
        for sx, a in ((-1, arm), (1, 0)):
            ax0 = x + sx * U * 0.19
            ay0 = hipY - U * 0.38
            ax1 = ax0 + sx * U * 0.05 + (a * sx * U * 0.10 if a else 0)
            ay1 = ay0 + U * 0.16 - (a * U * 0.12 if a else 0)
            d.line([ax0, ay0, ax1, ay1], fill=hb, width=int(U * 0.085))
            d.ellipse([ax1 - U * 0.05, ay1 - U * 0.05, ax1 + U * 0.05, ay1 + U * 0.05], fill=hx("skin_warm"))
        hr = U * 0.155
        hy = hipY - U * 0.52
        Spr.head(img, d, x, hy, hr, hx("skin_warm"), hx("hair_cocoa"),
                 dir=kw.get("dir", 1), emotion=kw.get("emotion", "calm"),
                 mouth=kw.get("mouth", 0.0), blink=kw.get("blink", 0), hair_style="boy")

    @staticmethod
    def mira(img, d, x, y, s=1.0, **kw):
        soft_shadow(img, x, y + 6, 92 * s, 16 * s)
        U = 318 * s
        legH = U * 0.24
        hipY = y - legH
        for sx in (-1, 1):
            lx = x + sx * U * 0.10
            d.line([lx, hipY, lx, y - 10 * s], fill=shade(hx("skin_olive"), 0.92), width=int(U * 0.075))
            d.rounded_rectangle([lx - U * 0.075, y - 16 * s, lx + U * 0.075, y], radius=int(U * 0.04), fill=(245, 246, 248))
        rrect(d, [x - U * 0.155, hipY - U * 0.13, x + U * 0.155, hipY + U * 0.03], int(U * 0.05), shade(hx("jeans_blue"), 1.12))
        jk = hx("sun_jacket")
        rrect(d, [x - U * 0.21, hipY - U * 0.44, x + U * 0.21, hipY + U * 0.02], int(U * 0.10), jk)
        d.polygon([(x - U * 0.10, hipY - U * 0.44), (x - U * 0.02, hipY - U * 0.30), (x + U * 0.06, hipY - U * 0.44)], fill=shade(jk, 0.92))
        d.line([x, hipY - U * 0.44, x, hipY - U * 0.10], fill=shade(jk, 0.85), width=max(2, int(U * 0.016)))
        bp = hx("field_violet")
        for sx in (-1, 1):
            d.line([x + sx * U * 0.09, hipY - U * 0.44, x + sx * U * 0.13, hipY - U * 0.12], fill=bp, width=int(U * 0.045))
        arm = kw.get("arm", 0)
        for sx, a in ((-1, 0), (1, arm)):
            ax0 = x + sx * U * 0.20
            ay0 = hipY - U * 0.40
            ax1 = ax0 + sx * U * 0.06 + (a * sx * U * 0.12 if a else 0)
            ay1 = ay0 + U * 0.16 - (a * U * 0.14 if a else 0)
            d.line([ax0, ay0, ax1, ay1], fill=jk, width=int(U * 0.08))
            d.ellipse([ax1 - U * 0.05, ay1 - U * 0.05, ax1 + U * 0.05, ay1 + U * 0.05], fill=hx("skin_olive"))
        hr = U * 0.16
        hy = hipY - U * 0.55
        Spr.head(img, d, x, hy, hr, hx("skin_olive"), hx("hair_dark"),
                 dir=kw.get("dir", 1), emotion=kw.get("emotion", "calm"),
                 mouth=kw.get("mouth", 0.0), blink=kw.get("blink", 0),
                 hair_style="girl", headband=shade(hx("sneaker_red"), 1.05))

    @staticmethod
    def beep(img, d, x, y, s=1.0, **kw):
        bob = kw.get("bob", 0)
        cy = y - 70 * s + bob
        soft_shadow(img, x, y + 4, 60 * s, 10 * s, alpha=50)
        body = hx("robot_white")
        rx, ry = 64 * s, 62 * s
        rrect(d, [x - rx, cy - ry, x + rx, cy + ry], int(rx * 0.55), body, outline=shade(body, 0.88), width=3)
        d.ellipse([x - rx * 0.72, cy - ry * 0.92, x + rx * 0.72, cy - ry * 0.15], fill=shade(body, 1.05))
        fw, fh = 46 * s, 30 * s
        fcy = cy - ry * 0.42
        rrect(d, [x - fw, fcy - fh, x + fw, fcy + fh], int(fh * 0.8), hx("evidence_grid"))
        em = kw.get("emotion", "happy")
        ey = fcy
        er = 8 * s
        for sx in (-1, 1):
            d.ellipse([x + sx * 18 * s - er, ey - er, x + sx * 18 * s + er, ey + er], fill=hx("beep_glow"))
            if em == "scan":
                d.line([x + sx * 18 * s - er * 0.8, ey, x + sx * 18 * s + er * 0.8, ey], fill=hx("evidence_grid"), width=2)
        if em == "confused":
            d.arc([x - 10 * s, fcy + 6 * s, x + 10 * s, fcy + 16 * s], 200, 340, fill=hx("beep_glow"), width=3)
        elif em in ("happy", "joy"):
            d.arc([x - 8 * s, fcy + 4 * s, x + 8 * s, fcy + 14 * s], 10, 170, fill=hx("beep_glow"), width=3)
        icx, icy = x, cy + ry * 0.45
        gl = Image.new("RGBA", img.size, (0, 0, 0, 0))
        gd = ImageDraw.Draw(gl)
        gd.ellipse([icx - 20 * s, icy - 20 * s, icx + 20 * s, icy + 20 * s], fill=hx("beep_glow") + (90,))
        gl = gl.filter(ImageFilter.GaussianBlur(8))
        img.alpha_composite(gl)
        d.ellipse([icx - 11 * s, icy - 11 * s, icx + 11 * s, icy + 11 * s], fill=hx("aqua_hero"))
        d.line([x, cy - ry, x, cy - ry - 22 * s], fill=shade(body, 0.8), width=max(2, int(4 * s)))
        d.ellipse([x - 6 * s, cy - ry - 34 * s, x + 6 * s, cy - ry - 22 * s], fill=hx("aqua_hero"))
        for sx in (-1, 1):
            ax = x + sx * (rx + 6 * s)
            d.line([x + sx * rx * 0.9, cy, ax, cy + 14 * s], fill=shade(body, 0.85), width=max(2, int(7 * s)))
            d.ellipse([ax - 6 * s, cy + 14 * s - 6 * s, ax + 6 * s, cy + 14 * s + 6 * s], fill=shade(body, 0.75))
        if kw.get("projector"):
            d.ellipse([x + 14 * s, cy - ry * 0.1, x + 34 * s, cy + ry * 0.35], fill=shade(body, 0.8))

    @staticmethod
    def pixel(img, d, x, y, s=1.0, **kw):
        soft_shadow(img, x, y + 4, 70 * s, 12 * s, alpha=55)
        U = 88 * s
        fur = hx("graphite_cat")
        d.ellipse([x - U * 0.55, y - U * 0.62, x + U * 0.55, y], fill=fur)
        d.ellipse([x - U * 0.34, y - U * 0.42, x + U * 0.34, y], fill=shade(fur, 1.22))
        hr = U * 0.36
        hcy = y - U * 0.72
        d.ellipse([x - hr, hcy - hr * 0.9, x + hr, hcy + hr * 0.9], fill=fur)
        for sx, tilt in ((-1, -0.3), (1, 0.3)):
            ex_ = x + sx * hr * 0.62
            ey_ = hcy - hr * 0.72
            d.polygon([(ex_ - hr * 0.28, ey_ + hr * 0.25), (ex_ + tilt * hr * 0.1, ey_ - hr * 0.42), (ex_ + hr * 0.30, ey_ + hr * 0.18)], fill=fur)
            d.polygon([(ex_ - hr * 0.15, ey_ + hr * 0.12), (ex_ + tilt * hr * 0.06, ey_ - hr * 0.24), (ex_ + hr * 0.17, ey_ + hr * 0.08)], fill=shade(fur, 0.72))
        er = 7 * s
        for sx in (-1, 1):
            d.ellipse([x + sx * hr * 0.42 - er, hcy - er, x + sx * hr * 0.42 + er, hcy + er], fill=(230, 240, 200))
            d.ellipse([x + sx * hr * 0.42 - er * 0.4, hcy - er * 0.4, x + sx * hr * 0.42 + er * 0.4, hcy + er * 0.4], fill=(40, 60, 30))
        d.polygon([(x - 4 * s, hcy + hr * 0.3), (x + 4 * s, hcy + hr * 0.3), (x, hcy + hr * 0.5)], fill=shade(fur, 0.6))
        d.arc([x - U * 0.62, y - U * 0.75, x - U * 0.2, y - U * 0.2], 90, 300, fill=fur, width=int(U * 0.10))
        d.ellipse([x - U * 0.42, y - U * 0.30, x - U * 0.22, y - U * 0.14], fill=hx("collar_green"))
        if kw.get("tail_up"):
            d.arc([x + U * 0.35, y - U * 1.05, x + U * 0.8, y - U * 0.45], 260, 90, fill=fur, width=int(U * 0.09))

    @staticmethod
    def bublik(img, d, x, y, s=1.0, **kw):
        soft_shadow(img, x, y + 4, 74 * s, 12 * s, alpha=55)
        U = 96 * s
        fur = hx("cream_puppy")
        d.ellipse([x - U * 0.6, y - U * 0.58, x + U * 0.6, y], fill=fur)
        hr = U * 0.40
        hcy = y - U * 0.74
        d.ellipse([x - hr, hcy - hr * 0.85, x + hr, hcy + hr * 0.85], fill=fur)
        for sx, dy in ((-1, -0.05), (1, 0.1)):
            ex_ = x + sx * hr * 0.95
            ey_ = hcy + dy * hr
            d.ellipse([ex_ - hr * 0.30, ey_ - hr * 0.62, ex_ + hr * 0.30, ey_ + hr * 0.62], fill=shade(fur, 0.85))
        er = 6 * s
        for sx in (-1, 1):
            d.ellipse([x + sx * hr * 0.4 - er, hcy - er * 0.9, x + sx * hr * 0.4 + er, hcy + er * 0.9], fill=(45, 35, 30))
            d.ellipse([x + sx * hr * 0.4 - er * 0.35, hcy - er * 0.9, x + sx * hr * 0.4 - er * 0.05, hcy - er * 0.55], fill=(255, 255, 255))
        d.ellipse([x - 4 * s, hcy + hr * 0.25, x + 4 * s, hcy + hr * 0.42], fill=(50, 35, 30))
        scf = hx("orange_scarf")
        d.polygon([(x - hr * 0.75, hcy + hr * 0.66), (x + hr * 0.75, hcy + hr * 0.66), (x + hr * 0.4, hcy + hr * 1.15), (x - hr * 0.4, hcy + hr * 1.15)], fill=scf)
        d.polygon([(x + hr * 0.15, hcy + hr * 1.05), (x + hr * 0.55, hcy + hr * 1.0), (x + hr * 0.48, y - U * 0.42), (x + hr * 0.02, y - U * 0.38)], fill=shade(scf, 0.9))
        d.arc([x + U * 0.5, y - U * 0.5, x + U * 0.95, y - U * 0.1], 300, 80, fill=fur, width=int(U * 0.11))
        d.arc([x - U * 0.52, y - U * 0.42, x - U * 0.18, y - U * 0.16], 40, 240, fill=shade(fur, 0.9), width=int(U * 0.07))

    @staticmethod
    def adult(img, d, x, y, s=1.0, **kw):
        soft_shadow(img, x, y + 6, 95 * s, 16 * s, alpha=45)
        U = 330 * s
        legH = U * 0.26
        hipY = y - legH
        shirt = (154, 167, 176); pants = (107, 114, 122); skin = (216, 178, 148)
        for sx in (-1, 1):
            lx = x + sx * U * 0.09
            d.line([lx, hipY, lx, y - 8 * s], fill=pants, width=int(U * 0.10))
            d.rounded_rectangle([lx - U * 0.08, y - 14 * s, lx + U * 0.08, y], radius=int(U * 0.03), fill=(88, 84, 80))
        rrect(d, [x - U * 0.20, hipY - U * 0.46, x + U * 0.20, hipY + U * 0.02], int(U * 0.09), shirt)
        d.line([x, hipY - U * 0.46, x, hipY - U * 0.05], fill=shade(shirt, 0.92), width=max(2, int(U * 0.014)))
        arm = kw.get("arm", 0)
        for sx, a in ((-1, 0), (1, arm)):
            ax0 = x + sx * U * 0.19
            ay0 = hipY - U * 0.42
            ax1 = ax0 + sx * U * 0.05 + (a * sx * U * 0.14 if a else 0)
            ay1 = ay0 + U * 0.20 - (a * U * 0.18 if a else 0)
            d.line([ax0, ay0, (ax0 + ax1) / 2, (ay0 + ay1) / 2, ax1, ay1], fill=shirt,
                   width=int(U * 0.078), joint="curve")
            d.ellipse([ax0 - U * 0.048, ay0 - U * 0.048, ax0 + U * 0.048, ay0 + U * 0.048], fill=shirt)
            d.ellipse([ax1 - U * 0.048, ay1 - U * 0.048, ax1 + U * 0.048, ay1 + U * 0.048], fill=skin)
        hr = U * 0.145
        hy = hipY - U * 0.56
        d.ellipse([x - hr, hy - hr, x + hr, hy + hr], fill=skin)
        d.chord([x - hr, hy - hr * 1.15, x + hr, hy + hr * 0.35], 170, 370, fill=(90, 74, 62))
        d.ellipse([x - hr * 0.55, hy + hr * 0.1, x + hr * 0.55, hy + hr * 0.55], fill=(120, 96, 80))

def make_bubble_sprite(r, phase=0.0, alpha=255):
    sz = max(24, int(r * 2.4))
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = cy = sz / 2
    steps = 72
    for i in range(steps):
        a0 = 360 * i / steps
        a1 = 360 * (i + 1) / steps + 0.1
        hue = (i / steps + phase) % 1.0
        d.arc([cx - r, cy - r, cx + r, cy + r], a0, a1, fill=hsv(hue, 0.55, 0.95) + (alpha,), width=max(3, int(r * 0.055)))
    d.arc([cx - r * 0.985, cy - r * 0.985, cx + r * 0.985, cy + r * 0.985], 0, 360,
          fill=(225, 240, 250, alpha), width=max(2, int(r * 0.02)))
    d.ellipse([cx - r * 0.96, cy - r * 0.96, cx + r * 0.96, cy + r * 0.96], fill=(190, 225, 245, 42))
    d.ellipse([cx - r * 0.52, cy - r * 0.78, cx - r * 0.18, cy - r * 0.42], fill=(255, 255, 255, 175))
    d.ellipse([cx + r * 0.22, cy + r * 0.30, cx + r * 0.42, cy + r * 0.46], fill=(255, 255, 255, 120))
    return im

# ---------------------------------------------------------------- фоны
_bg_cache = {}
def cached_bg(kind):
    if kind in _bg_cache:
        return _bg_cache[kind]
    im = Image.new("RGBA", (SW, SH))
    d = ImageDraw.Draw(im, "RGBA")
    if kind == "garden":
        for yy in range(SH):
            k = yy / SH
            d.line([(0, yy), (SW, yy)], fill=(int(126 + 60 * k), int(200 - 40 * k), int(232 - 60 * k), 255))
        for (ox, oy, s) in [(300, 150, 1.0), (1500, 100, 1.3), (900, 220, 0.8)]:
            for k2 in range(3):
                d.ellipse([ox + k2 * 60 * s, oy + (k2 % 2) * 18 * s, ox + (k2 + 2) * 70 * s, oy + 70 * s + (k2 % 2) * 20], fill=(255, 255, 255, 220))
        for (ox, oy, s) in [(200, 640, 1.2), (600, 620, 0.9), (1050, 640, 1.1), (1600, 615, 1.0), (1950, 645, 0.9)]:
            d.ellipse([ox - 120 * s, oy - 260 * s, ox + 120 * s, oy + 40 * s], fill=(96, 156, 104, 255))
            d.rectangle([ox - 14 * s, oy, ox + 14 * s, oy + 90 * s], fill=(110, 84, 62, 255))
        d.rectangle([0, 700, SW, SH], fill=(122, 178, 112, 255))
        d.rectangle([0, 700, SW, 712], fill=(110, 168, 104, 255))
        rrect(d, [120, 430, SW - 120, 700], 18, (196, 168, 130, 255))
        rrect(d, [140, 450, SW - 140, 690], 14, (222, 198, 158, 255))
        # мастерская: инструменты и предметы — НЕ полоса свотчей
        d.rectangle([180, 585, 700, 598], fill=(150, 110, 80, 255))
        # молоток
        d.line([(240, 500), (240, 585)], fill=(110, 84, 62, 255), width=10)
        d.rectangle([222, 488, 274, 512], fill=(96, 96, 104, 255))
        # пила
        d.polygon([(320, 585), (320, 505), (420, 585)], fill=(120, 124, 134, 255))
        d.rectangle([314, 492, 330, 585], fill=(110, 84, 62, 255))
        # ведро
        d.polygon([(560, 540), (620, 540), (610, 585), (570, 585)], fill=(96, 124, 140, 255))
        d.arc([560, 520, 620, 560], 180, 360, fill=(110, 84, 62, 255), width=6)
        # растение
        d.polygon([(660, 585), (700, 585), (694, 545), (666, 545)], fill=(178, 132, 96, 255))
        for ang in (-40, -10, 25):
            d.ellipse([672 + ang, 500 + abs(ang) * 0.4, 690 + ang, 548 + abs(ang) * 0.2], fill=(88, 146, 92, 255))
        d.rectangle([240, 760, 1560, 790], fill=(146, 104, 72, 255))
        d.rectangle([300, 790, 360, 1000], fill=(126, 90, 62, 255))
        d.rectangle([1440, 790, 1500, 1000], fill=(126, 90, 62, 255))
        d.ellipse([560, 700, 900, 770], fill=(228, 224, 216, 255))
        d.ellipse([590, 706, 870, 756], fill=(206, 238, 240, 255))
    elif kind == "dark_green":
        for yy in range(SH):
            k = yy / SH
            d.line([(0, yy), (SW, yy)], fill=(int(24 + 14 * k), int(58 + 22 * k), int(38 + 14 * k), 255))
        d.ellipse([SW * 0.15, SH * 0.7, SW * 0.85, SH * 1.5], fill=(32, 78, 48, 255))
    elif kind == "model":
        d.rectangle([0, 0, SW, SH], fill=hx("evidence_grid"))
        for gx in range(0, SW, 88):
            d.line([(gx, 0), (gx, SH)], fill=(255, 255, 255, 14), width=1)
        for gy in range(0, SH, 88):
            d.line([(0, gy), (SW, gy)], fill=(255, 255, 255, 14), width=1)
    elif kind == "mark":
        for yy in range(SH):
            k = yy / SH
            d.line([(0, yy), (SW, yy)], fill=(int(46 + 24 * k), int(38 + 30 * k), int(84 + 40 * k), 255))
        rng = np.random.default_rng(7)
        for _ in range(60):
            sx_ = rng.uniform(0, SW); sy_ = rng.uniform(0, SH)
            rr = rng.uniform(1.5, 3.5)
            d.ellipse([sx_ - rr, sy_ - rr, sx_ + rr, sy_ + rr], fill=(255, 244, 214, int(rng.uniform(120, 220))))
        d.ellipse([SW * 0.5 - 380, SH * 0.42 - 380, SW * 0.5 + 380, SH * 0.42 + 380], fill=(255, 255, 255, 26))
    _bg_cache[kind] = im
    return im

def caption_chip(img, d, text, x, y, fs=30):
    f = ImageFont.truetype(FONT_B, fs)
    tw = d.textlength(text, font=f)
    pad = 14
    rrect(d, [x - pad, y - pad, x + tw + pad, y + fs + pad * 0.6], 12, (24, 34, 40, 220))
    d.text((x, y), text, font=f, fill=(255, 255, 255, 235))

# ================================================================ ХОРЕОГРАФИЯ
GROUND = 1010
POS = {
    "tim":    (640, GROUND),
    "mira":   (1180, GROUND),
    "beep":   (1560, 700),
    "pixel":  (1600, GROUND),
    "bublik": (1790, GROUND),
    "adult":  (900, GROUND),
}
EMO = {
    "v01": "shocked", "v03": "excited", "v04": "curious", "v05": "excited", "v06": "scan",
    "v07": "smile", "v08": "calm", "v09": "joy", "v10": "happy", "v11": "excited",
    "v12": "shocked", "v13": "scan", "v14": "calm", "v15": "calm", "v16": "calm",
    "v17": "joy", "v18": "smile", "v19": "confused", "v20": "calm", "v21": "curious",
    "v22": "joy", "v23": "calm", "v24": "curious", "v25": "shocked", "v26": "curious",
    "v27": "happy",
}
SPEAKERS = {c[0]: c[2] for c in CUES}

def bubble_state(t):
    if t < POP_T:
        k = t / POP_T
        cx = 1056 + 240 * math.sin(k * 2.2)
        cy = 470 - 60 * k
        r = 170 + 130 * k
        return dict(mode="float", cx=cx, cy=cy, r=r, irid=(t * 0.05) % 1.0)
    if t < POP_T + 0.45:
        k = (t - POP_T) / 0.45
        return dict(mode="pop", cx=1180, cy=430, r=300 * (1 + 0.4 * k), popk=k)
    if t < 11.6:
        k = (t - POP_T - 0.45) / 0.65
        return dict(mode="drop", cx=880 + k * 120, cy=400 + k * 160)
    if t < 17.0:
        return dict(mode="drop_rest", cx=1000, cy=560)
    if t < 38.0:
        k = (t - 17.0) / 21.0
        cx = 1000 + 120 * math.sin(k * 5.0)
        cy = 480 + 40 * math.sin(k * 3.4 + 1.0)
        return dict(mode="float", cx=cx, cy=cy, r=86 + 6 * math.sin(t * 2.0), irid=(t * 0.04) % 1.0,
                    proj=(25.0 <= t <= 33.0))
    if t < 70.0:
        return dict(mode="film", frame=(620, 640, 1000, 950))
    if t < SHIMMER_T:
        k = (t - 70.0) / (SHIMMER_T - 70.0)
        return dict(mode="on_frame", cx=810, cy=795, r=40 + 110 * k)
    if t < 81.0:
        k = (t - SHIMMER_T) / (81.0 - SHIMMER_T)
        return dict(mode="float", cx=810 + 200 * k, cy=795 - 160 * k, r=150 + 8 * math.sin(t * 3),
                    irid=(t * 0.05) % 1.0, wobble=True)
    if t < 102.0:
        k = (t - 81.0) / 21.0
        return dict(mode="float", cx=1010 + 260 * math.sin(k * 3.2), cy=560 - 220 * k,
                    r=150 - 40 * k, irid=(t * 0.045) % 1.0)
    if t < 109.0:
        k = (t - 102.0) / 7.0
        return dict(mode="float", cx=900 + 60 * math.sin(k * 4), cy=500 + 30 * math.sin(k * 3),
                    r=118, irid=(t * 0.03) % 1.0)
    if t < 132.0:
        return dict(mode="off")
    if t < 148.0:
        k = (t - 132.0) / 16.0
        return dict(mode="float", cx=980 + 80 * math.sin(k * 3), cy=520, r=118, irid=(t * 0.03) % 1.0)
    if t < 178.0:
        return dict(mode="float", cx=1330, cy=430, r=64, irid=(t * 0.03) % 1.0)
    if t < 187.0:
        return dict(mode="on_frame", cx=810, cy=700, r=100)
    if t < 205.0:
        k = (t - 187.0) / 18.0
        return dict(mode="float", cx=1000 + 160 * math.sin(k * 4.2), cy=520 - 140 * k,
                    r=120 - 20 * k, irid=(t * 0.05) % 1.0)
    if t < 230.0:
        k = (t - 205.0) / 25.0
        return dict(mode="float", cx=1056 + 40 * math.sin(k * 2), cy=470, r=210,
                    irid=(t * 0.09) % 1.0, glow=True)
    return dict(mode="off")

def draw_film_frame(img, d, box, fill_k=1.0, highlight=False):
    x0, y0, x1, y1 = box
    d.rectangle([x0 - 14, y0 - 14, x1 + 14, y1 + 14], fill=(120, 90, 64))
    d.rectangle([x0 - 6, y0 - 6, x1 + 6, y1 + 6], fill=(146, 112, 82))
    if fill_k > 0.02:
        fh = (y1 - y0) * fill_k
        for i in range(40):
            yy0 = y0 + fh * i / 40
            yy1 = y0 + fh * (i + 1) / 40
            hue = 0.52 + 0.14 * math.sin(i * 0.35)
            d.rectangle([x0, yy0, x1, yy1], fill=hsv(hue, 0.35, 0.92) + (150,))
        d.rectangle([x0, y0, x1, y0 + fh], outline=(235, 245, 250, 180), width=3)
    if highlight:
        for (cx, cy) in [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]:
            d.regular_polygon((cx, cy, 16), 4, rotation=45, fill=hx("sun_jacket"))
            d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], outline=hx("orange_scarf"), width=4)

def draw_model_tension(img, d, k):
    cx, cy, r = 1056, 560, 220
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=hx("beep_glow"), width=6, fill=(255, 255, 255, 26))
    for i in range(8):
        a = math.pi * 2 * i / 8
        ex_, ey_ = cx + math.cos(a) * r * 0.94, cy + math.sin(a) * r * 0.94
        ix_, iy_ = cx + math.cos(a) * r * (0.94 - 0.16 * k), cy + math.sin(a) * r * (0.94 - 0.16 * k)
        d.line([ex_, ey_, ix_, iy_], fill=hx("sun_jacket"), width=8)
        ang = math.degrees(math.atan2(iy_ - ey_, ix_ - ex_))
        d.regular_polygon((ix_, iy_, 14), 3, rotation=ang, fill=hx("sun_jacket"))

def draw_model_shapes(img, d, k):
    cx1, cy1, cx2 = 620, 560, 1500
    cy2 = cy1
    rr = 190
    d.ellipse([cx1 - rr * 0.8, cy1 - rr * 0.6, cx1 + rr * 0.9, cy1 + rr * 0.7], fill=(70, 96, 118))
    for (dx, dy, s) in [(-90, -40, 0.5), (40, -70, 0.42), (90, 20, 0.46), (-30, 60, 0.4), (10, -10, 0.34)]:
        d.ellipse([cx1 + dx * s * 2 - rr * s, cy1 + dy * s * 2 - rr * s, cx1 + dx * s * 2 + rr * s, cy1 + dy * s * 2 + rr * s], fill=(84, 114, 136))
    d.ellipse([cx2 - rr, cy2 - rr, cx2 + rr, cy2 + rr], fill=(84, 114, 136))
    d.ellipse([cx2 - rr * 0.6, cy2 - rr * 0.75, cx2 + rr * 0.2, cy2 - rr * 0.05], fill=(96, 130, 152))
    f = ImageFont.truetype(FONT_B, 34)
    for cx, txt in ((cx1, "комковатая"), (cx2, "сфера")):
        tw = d.textlength(txt, font=f)
        d.text((cx - tw / 2, cy1 + rr + 30), txt, font=f, fill=(235, 245, 250))
    by = SH - 170
    d.text((360, by - 44), "площадь поверхности:", font=ImageFont.truetype(FONT, 30), fill=(235, 245, 250))
    w1, w2 = 420 * (1 - 0.12 * k), 300 * (1 + 0.12 * k)
    d.rounded_rectangle([360, by, 360 + 460, by + 34], 10, (255, 255, 255, 40))
    d.rounded_rectangle([360, by, 360 + w1, by + 34], 10, fill=(226, 148, 116))
    d.rounded_rectangle([1240, by, 1240 + 460, by + 34], 10, (255, 255, 255, 40))
    d.rounded_rectangle([1240, by, 1240 + w2, by + 34], 10, fill=hx("collar_green"))

def draw_earth(img, d, cx, cy, r, k):
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([cx - r * 1.3, cy - r * 1.3, cx + r * 1.3, cy + r * 1.3], fill=hx("beep_glow") + (60,))
    glow = glow.filter(ImageFilter.GaussianBlur(18))
    img.alpha_composite(glow)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(70, 110, 190))
    d.ellipse([cx - r * 0.8, cy - r * 0.7, cx - r * 0.1, cy - r * 0.1], fill=(96, 158, 104))
    d.ellipse([cx - r * 0.2, cy + r * 0.05, cx + r * 0.75, cy + r * 0.7], fill=(96, 158, 104))
    d.ellipse([cx + r * 0.2, cy - r * 0.85, cx + r * 0.62, cy - r * 0.35], fill=(96, 158, 104))
    d.arc([cx - r, cy - r, cx + r, cy + r], 200, 250, fill=(220, 238, 250), width=max(3, int(r * 0.12)))
    bx = (cx + r + 40)
    d.line([(bx, cy - r * 1.25), (bx, cy + r * 1.25)], fill=hx("sun_jacket"), width=6)
    for yy in (cy - r * 0.9, cy, cy + r * 0.9):
        d.regular_polygon((bx, yy, 13), 3, rotation=90, fill=hx("sun_jacket"))

def draw_question_sign(img, d, cx, cy, k):
    f = ImageFont.truetype(FONT_B, int(180 * (0.6 + 0.4 * k)))
    col = hsv(0.55 + 0.1 * k, 0.5, 1.0)
    tw = d.textlength("?", font=f)
    d.text((cx - tw / 2, cy - 110), "?", font=f, fill=col)

def cam_params(plan, tk):
    pans = {
        1: (1056, 560, 0.92, -14), 2: (760, 620, 1.18, 6), 3: (1020, 500, 1.45, 4),
        4: (820, 560, 1.30, -5), 5: (1056, 600, 1.0, 8), 6: (1080, 620, 1.15, -6),
        7: (1150, 560, 1.12, 10), 8: (1100, 600, 1.10, -4),
        9: (1056, 640, 0.95, 6), 10: (810, 780, 1.5, -8), 11: (810, 700, 1.42, 6),
        12: (980, 660, 1.25, -4), 13: (1200, 700, 1.15, 8),
        14: (810, 700, 1.35, -6), 15: (860, 660, 1.4, 6), 16: (1056, 500, 1.05, -10),
        17: (760, 640, 1.28, 8), 18: (1050, 640, 1.15, -6),
        19: (1000, 580, 1.02, 6), 20: (1056, 540, 1.0, 0), 21: (1056, 540, 1.0, 0),
        22: (700, 620, 1.3, -6), 23: (1050, 640, 1.1, 8),
        24: (1290, 560, 1.15, -6), 25: (1500, 560, 1.35, 4), 26: (1180, 640, 1.18, -6),
        27: (980, 640, 1.22, 6), 28: (1000, 620, 1.2, -8), 29: (1056, 500, 1.02, 8),
        30: (1000, 540, 1.1, -6), 31: (1056, 500, 1.35, 4), 32: (700, 600, 1.35, -4),
        33: (1150, 560, 1.25, 6), 34: (1056, 560, 1.0, -8),
        35: (1056, 594, 1.0, 0),
    }
    cx, cy, z, dr = pans[plan]
    cx += dr * (tk - 0.5) * 2
    return cx, cy, z

def render_frame(fi, dubs_cache):
    t = fi / FPS
    if t >= 230.0:
        return render_mark(t)
    plan, a, b = next((p, aa, bb) for p, aa, bb in SHOTS if aa <= t < bb)
    tk = (t - a) / (b - a)
    bs = bubble_state(t)
    model_mode = (plan in (20, 21))
    bg = cached_bg("model" if model_mode else ("dark_green" if plan == 16 else "garden"))
    img = bg.copy()
    d = ImageDraw.Draw(img, "RGBA")
    if bs["mode"] == "film":
        fill_k = 1.0 if t > 51.0 else min(1.0, max(0.0, (t - 44.0) / 6.5))
        draw_film_frame(img, d, bs["frame"], fill_k, highlight=(51.0 <= t < 58.0))
    elif bs["mode"] == "on_frame":
        draw_film_frame(img, d, (620, 640, 1000, 950), 1.0)
        bx, by, br = bs["cx"], bs["cy"], bs["r"]
        sp = make_bubble_sprite(br, bs.get("irid", 0.0))
        img.alpha_composite(sp, (int(bx - sp.width / 2), int(by - sp.height / 2)))
    elif bs["mode"] == "pop":
        k = bs["popk"]
        d.ellipse([bs["cx"] - bs["r"] * 0.5, bs["cy"] - bs["r"] * 0.5, bs["cx"] + bs["r"] * 0.5, bs["cy"] + bs["r"] * 0.5],
                  outline=(255, 255, 255, int(220 * (1 - k))), width=6)
        for i in range(10):
            ang = math.pi * 2 * i / 10
            dd = bs["r"] * 0.9 * (0.3 + k)
            d.ellipse([bs["cx"] + math.cos(ang) * dd - 6, bs["cy"] + math.sin(ang) * dd - 6,
                       bs["cx"] + math.cos(ang) * dd + 6, bs["cy"] + math.sin(ang) * dd + 6],
                      fill=(255, 255, 255, int(200 * (1 - k))))
    elif bs["mode"] in ("float",):
        bx, by, br = bs["cx"], bs["cy"], bs["r"]
        if bs.get("wobble") or bs.get("glow"):
            gl = Image.new("RGBA", img.size, (0, 0, 0, 0))
            gd = ImageDraw.Draw(gl)
            gd.ellipse([bx - br * 1.25, by - br * 1.25, bx + br * 1.25, by + br * 1.25], fill=(255, 240, 200, 60))
            gl = gl.filter(ImageFilter.GaussianBlur(24))
            img.alpha_composite(gl)
        sp = make_bubble_sprite(br, bs.get("irid", 0.0))
        w = 1 + 0.035 * math.sin(t * 2.6)
        im2 = sp.resize((max(8, int(sp.width * w)), sp.height))
        img.alpha_composite(im2, (int(bx - im2.width / 2), int(by - sp.height / 2)))
    elif bs["mode"] == "drop":
        d.ellipse([bs["cx"] - 9, bs["cy"] - 11, bs["cx"] + 9, bs["cy"] + 9], fill=(190, 225, 245, 230))
    elif bs["mode"] == "drop_rest":
        d.ellipse([bs["cx"] - 9, bs["cy"] - 11, bs["cx"] + 9, bs["cy"] + 9], fill=(190, 225, 245, 230))
    # --- персонажи ---
    speaking = None
    for (cid, sc, ch, t0, txt, *rest), dur in dubs_cache:
        if t0 - 0.05 <= t < t0 + dur:
            speaking = (cid, ch)
    mouth_env = 0.0
    if speaking:
        cid, ch = speaking
        for (cue2, dur2) in dubs_cache:
            if cue2[0] == cid:
                dt = max(0.0, t - cue2[3])
                ph = (math.sin(2 * math.pi * 3.1 * dt) * 0.5 + 0.5)
                mouth_env = (0.2 + 0.8 * ph) * min(1.0, dt / 0.08)
    def mk(ch, **over):
        x, y = POS[ch]
        st = dict(ch=ch, x=x, y=y, s=SCALE.get(ch, 1.0), dir=1, emotion="calm",
                  mouth=0.0, blink=0, arm=0, bob=3 * math.sin(2 * math.pi * 0.4 * t + hash(ch) % 7))
        if (t % 3.7 + (hash(ch) % 13) / 13.0) % 3.7 < 0.12:
            st["blink"] = 1
        st.update(over)
        return st
    sprite_calls = []
    proj_on = bool(bs.get("proj"))
    if plan in (1, 2, 3, 4):
        sprite_calls = [
            mk("tim", x=780, emotion="curious" if plan < 3 else "shocked"),
            mk("mira", x=1350, dir=-1, emotion="curious"),
            mk("pixel", x=1560), mk("bublik", x=1750)]
        if plan == 2:
            sprite_calls[0]["emotion"] = "excited"
    elif plan in (5, 6, 7, 8):
        sprite_calls = [
            mk("tim", x=760, emotion="excited" if plan == 6 else "curious"),
            mk("mira", x=1260, dir=-1, emotion="curious"),
            mk("beep", x=1620, y=640, emotion="scan" if proj_on else "happy", bob=0),
            mk("pixel", x=1500), mk("bublik", x=1700)]
    elif plan == 28:
        sprite_calls = [mk("adult", x=1350, dir=-1), mk("tim", x=1180, emotion="calm", arm=1),
                        mk("beep", x=650, y=660, emotion="happy", bob=0)]
    elif plan in ADULT_PLANS:
        if plan in (14, 15):
            sprite_calls = [mk("adult", x=560, dir=1, arm=1 if plan in (14,) else 0),
                            mk("tim", x=1050, emotion="excited" if plan == 14 else "worried"),
                            mk("mira", x=1300, dir=-1, emotion="calm"),
                            mk("pixel", x=1600), mk("bublik", x=1800)]
        else:
            sprite_calls = [mk("adult", x=700 if plan in (9, 13, 18) else 560, dir=1,
                               arm=1 if plan in (10,) else 0),
                            mk("tim", x=1250, emotion="curious"),
                            mk("mira", x=1500, dir=-1, emotion="calm"),
                            mk("pixel", x=1650), mk("bublik", x=1820)]
    else:
        base = [mk("tim", x=700, emotion="curious"), mk("mira", x=1240, dir=-1, emotion="calm"),
                mk("beep", x=1600, y=660, emotion="happy", bob=0), mk("pixel", x=1580), mk("bublik", x=1800)]
        if plan == 16:
            base = []
        if plan == 17:
            base[0]["emotion"] = "shocked"; base[2]["emotion"] = "scan"; base[2]["y"] = 620
        if plan == 22:
            base[0]["emotion"] = "joy"; base[0]["arm"] = 1
        if plan == 25:
            base[2]["emotion"] = "confused"; base[2]["x"], base[2]["y"] = 1500, 600
        if plan == 27:
            base[0]["x"], base[1]["x"] = 950, 1350
        if plan == 31:
            base = [mk("mira", x=1380, dir=-1, emotion="curious")]
        if plan == 32:
            base = [mk("tim", x=700, emotion="shocked")]
        if plan == 33:
            base = [mk("mira", x=1000, dir=1, emotion="curious"),
                    mk("beep", x=1500, y=600, emotion="happy", bob=0, projector=True)]
        if plan == 34:
            base = [mk("tim", x=850, emotion="joy"), mk("mira", x=1250, dir=-1, emotion="joy"),
                    mk("beep", x=1600, y=680, bob=0)]
        sprite_calls = base
    if not model_mode:
        for p in sprite_calls:
            if speaking and SPEAKERS.get(speaking[0]) == p["ch"]:
                p["mouth"] = mouth_env
                p["emotion"] = EMO.get(speaking[0], "calm")
            getattr(Spr, p["ch"])(img, d, p["x"], p["y"], p["s"], dir=p["dir"],
                                  emotion=p["emotion"], mouth=p["mouth"], blink=p["blink"],
                                  arm=p["arm"], bob=p.get("bob", 0),
                                  **({"projector": True} if p.get("projector") else {}))
    # пузырь поверх персонажей для планов модельного слоя Земли (24) не нужен — рисовали до
    if plan == 20:
        draw_model_tension(img, d, min(1.0, tk * 1.4))
    elif plan == 21:
        draw_model_shapes(img, d, min(1.0, tk * 1.3))
    elif plan in (24, 25, 26, 27):
        draw_earth(img, d, 1500, 560, 170, tk)
    elif plan == 33:
        draw_question_sign(img, d, 1120, 480, min(1.0, tk * 2))
    if proj_on and plan == 7:
        bx, by, br = bs["cx"], bs["cy"], bs["r"]
        f = 1.35
        d.rectangle([bx - br * f, by - br * f, bx + br * f, by + br * f], outline=hx("beep_glow"), width=9)
        corners = 1 + int(min(4, max(0, (t - 25.06) / 0.55)))
        for i in range(corners):
            cx_ = bx + (-1 if i % 2 == 0 else 1) * br * f
            cy_ = by + (-1 if i < 2 else 1) * br * f
            d.regular_polygon((cx_, cy_, 15), 4, rotation=45, fill=hx("sun_jacket"))
    if 11.3 <= t < 17.0 and plan in (3, 4):
        d.ellipse([796, 596, 814, 614], fill=(190, 225, 245, 230))
    if 17.0 <= t < 18.5:
        k = min(1.0, (t - 17.0) / 0.35) * (1.0 - max(0.0, (t - 18.1) / 0.4))
        f = ImageFont.truetype(FONT_B, 64)
        txt = "А ПОЧЕМУ?"
        tw = d.textlength(txt, font=f)
        chip = Image.new("RGBA", img.size, (0, 0, 0, 0))
        chd = ImageDraw.Draw(chip)
        chd.rounded_rectangle([SW / 2 - tw / 2 - 30, 96, SW / 2 + tw / 2 + 30, 190], 22, (34, 30, 74, int(210 * k)))
        chd.text((SW / 2 - tw / 2, 108), txt, font=f, fill=(255, 220, 120, int(255 * k)))
        img.alpha_composite(chip)
    # камера
    cx, cy, z = cam_params(plan, tk)
    cw = min(SW, W / z)
    chh = min(SH, H / z)
    x0 = min(max(cx - cw / 2, 0), SW - cw)
    y0 = min(max(cy - chh / 2, 0), SH - chh)
    frame = img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + chh)))
    if plan == 16:
        ang = -1.6 * math.sin(tk * math.pi)
        frame = frame.rotate(ang, resample=Image.BILINEAR, expand=False, fillcolor=(28, 62, 42))
    frame = frame.resize((W, H), Image.LANCZOS if z > 1.25 else Image.BILINEAR)
    vig = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-int(W * 0.18), -int(H * 0.24), int(W * 1.18), int(H * 1.24)], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(140))
    dark = Image.new("RGBA", (W, H), (12, 18, 22, 46))
    mask = vig.point(lambda v: 255 - v)
    comp = Image.new("RGBA", (W, H))
    comp.paste(dark, (0, 0), mask)
    out = Image.alpha_composite(frame.convert("RGBA"), comp)
    MODEL_CHIPS = {
        7: "МОДЕЛЬ · расчёт углов Бипа",
        20: "МОДЕЛЬ · поверхность стягивается",
        21: "МОДЕЛЬ · один объём — разная площадь",
        24: "МОДЕЛЬ · Земля и пузырь — разные причины",
        33: "МОДЕЛЬ · вопрос Бипа",
    }
    if plan in MODEL_CHIPS:
        od = ImageDraw.Draw(out, "RGBA")
        caption_chip(out, od, MODEL_CHIPS[plan], 48, 44, 34)
    return out

def render_mark(t):
    bg = cached_bg("mark")
    img = bg.copy()
    d = ImageDraw.Draw(img, "RGBA")
    k = min(1.0, (t - 230.0) / 1.2)
    cx, cy = SW / 2, SH * 0.40
    d.ellipse([cx - 250, cy - 250, cx + 250, cy + 250], fill=(255, 214, 102, int(235 * k)),
              outline=(255, 255, 255, 230), width=8)
    f = ImageFont.truetype(FONT_B, 330)
    tw = d.textlength("?", font=f)
    d.text((cx - tw / 2, cy - 190), "?", font=f, fill=(46, 38, 84, int(255 * k)))
    f2 = ImageFont.truetype(FONT_B, 120)
    txt = "А ПОЧЕМУ?"
    tw2 = d.textlength(txt, font=f2)
    d.text((cx - tw2 / 2, cy + 300), txt, font=f2, fill=(255, 244, 214, int(255 * k)))
    f3 = ImageFont.truetype(FONT, 52)
    txt3 = "Выпуск 1 · Куда пропали углы?"
    tw3 = d.textlength(txt3, font=f3)
    d.text((cx - tw3 / 2, cy + 440), txt3, font=f3, fill=(235, 235, 250, int(230 * k)))
    if t >= 242.0:
        k2 = min(1.0, (t - 242.0) / 0.8)
        f4 = ImageFont.truetype(FONT, 44)
        txt4 = "Следующий вопрос: почему пузыри переливаются цветами?"
        tw4 = d.textlength(txt4, font=f4)
        d.text((cx - tw4 / 2, SH - 150), txt4, font=f4, fill=(214, 224, 244, int(200 * k2)))
    frame = img.crop((int(SW / 2 - W / 2), int(SH / 2 - H / 2), int(SW / 2 + W / 2), int(SH / 2 + H / 2)))
    return frame.convert("RGBA")

# ================================================================ СБОРКА
def run_render(args, dubs_cache):
    a = int(args.from_f or 0)
    b = int(args.to_f or int(DUR * FPS))
    out = args.out or str(REL / "_frames_part.mp4")
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p", out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    for fi in range(a, b):
        fr = render_frame(fi, dubs_cache).convert("RGB")
        proc.stdin.write(fr.tobytes())
        if fi % 250 == 0 and fi > a:
            el = time.time() - t0
            done = fi - a + 1
            print(f"[render] {fi}/{b} ({done / max(el, 0.01):.1f} f/s)", flush=True)
    proc.stdin.close()
    proc.wait()
    print(f"[render] готово: {out} rc={proc.returncode}", flush=True)

def shift_srt(src, dst, off):
    cues = src.read_text(encoding="utf-8").strip().split("\n\n")
    res = []
    for c in cues:
        lines = c.split("\n")
        i = lines[1].index(" --> ")
        def shift(ts):
            h, m, rest = ts.split(":")
            s, ms = rest.split(",")
            tt = int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0 - off
            tt = max(0.0, tt)
            ms2 = int(round((tt % 1) * 1000))
            return "%02d:%02d:%02d,%03d" % (int(tt // 3600), int(tt // 60) % 60, int(tt) % 60, ms2)
        a, b = lines[1][:i], lines[1][i + 5:]
        lines[1] = f"{shift(a)} --> {shift(b)}"
        res.append("\n".join(lines))
    dst.write_text("\n\n".join(res), encoding="utf-8")

def run_mux():
    mix = REL / "ep001_final_mix_v1.wav"
    master = REL / "ep001_master_16x9_v1.mp4"
    srt = REL / "ep001_captions_ru_v1.srt"
    if not srt.exists():
        build_srt(build_mix())
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                    "-i", str(REL / "_frames_part.mp4"), "-i", str(mix),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                    "-shortest", "-movflags", "+faststart", str(master)], check=True)
    print("[mux] мастер:", master, f"({master.stat().st_size/1e6:.1f} MB)")
    srt = REL / "ep001_captions_ru_v1.srt"
    style = ("FontName=DejaVu Sans,FontSize=13,PrimaryColour=&H000000FF,"
             "OutlineColour=&HAA000000,BorderStyle=1,Outline=1.4,Shadow=0.6,MarginV=28,Alignment=2")
    def vf_for(srt_path):
        return ("split=2[bg][fg];"
                "[bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=18:2[bgo];"
                "[fg]scale=1080:-2[fgo];"
                f"[bgo][fgo]overlay=(W-w)/2:(H-h)/2,subtitles={srt_path}:force_style='{style}'[v]")
    d1 = REL / "ep001_shorts_9x16_full_v1.mp4"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(master),
                    "-filter_complex", vf_for(srt), "-map", "[v]", "-map", "0:a",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-c:a", "aac",
                    "-b:a", "128k", "-movflags", "+faststart", str(d1)], check=True)
    print("[mux] производная (полная 9:16):", d1, f"({d1.stat().st_size/1e6:.1f} MB)")
    for name, a0, a1 in (("hook", 0.0, 38.0), ("discovery", 70.0, 148.0)):
        srt2 = REL / f"_caps_{name}.srt"
        shift_srt(srt, srt2, a0)
        d2 = REL / f"ep001_shorts_9x16_{name}_v1.mp4"
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                        "-ss", str(a0), "-to", str(a1), "-i", str(master),
                        "-filter_complex", vf_for(srt2), "-map", "[v]", "-map", "0:a?",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-c:a", "aac",
                        "-b:a", "128k", "-movflags", "+faststart", str(d2)], check=True)
        srt2.unlink(missing_ok=True)
        print("[mux] производная (%s 9:16): %s (%.1f MB)" % (name, d2, d2.stat().st_size / 1e6))

def build_loudness_report(raw_loudnorm_output: str, final_wav: Path) -> dict:
    """QC-отчёт громкости ФАКТИЧЕСКОГО финального мастера (после гейна/лимитера).

    raw_loudnorm_output — stderr ffmpeg loudnorm print_format=json, снятый
    с точного финального WAV. Поля input_* этого анализа — ИЗМЕРЕНИЕ самого
    WAV (пост-лимитерное значение микса); поля output_* — прогноз нормализации
    loudnorm, а НЕ измерение мастера (issue #62: финальным значением микса
    считается только пост-лимитерный замер, привязанный к SHA файла).
    final_wav — путь финального WAV: SHA-256 и формат читаются из файла.
    Хвост stderr после JSON (служебные строки ffmpeg) отбрасываются.
    """
    start = raw_loudnorm_output.rindex("{")
    end = raw_loudnorm_output.rindex("}")
    measured = json.loads(raw_loudnorm_output[start:end + 1])
    final_wav = Path(final_wav).resolve()
    with wave.open(str(final_wav), "rb") as wf:
        audio_format = {"sample_rate_hz": wf.getframerate(), "channels": wf.getnchannels(),
                        "sample_width_bytes": wf.getsampwidth(), "frames": wf.getnframes(),
                        "duration_seconds": wf.getnframes() / wf.getframerate()}
    digest = hashlib.sha256(Path(final_wav).read_bytes()).hexdigest()
    return {
        "schema_version": "2.0",
        "measurement_stage": "actual_final_post_limiter_wav",
        "measured_file": str(Path(final_wav).relative_to(REPO)),
        "measured_file_sha256": digest,
        "audio_format": audio_format,
        "targets": {"integrated_lufs": -16.0, "true_peak_dbtp_max": -1.5, "lra_lu": 11.0},
        "final_output_measurement": {
            "integrated_lufs": float(measured["input_i"]),
            "true_peak_dbtp": float(measured["input_tp"]),
            "lra_lu": float(measured["input_lra"]),
            "threshold_lufs": float(measured["input_thresh"]),
            "source": "loudnorm input_* measured from the exact final post-limiter WAV"
        },
        "loudnorm_recommendation_not_measurement": {
            "output_i": measured.get("output_i"), "output_tp": measured.get("output_tp"),
            "output_lra": measured.get("output_lra"), "target_offset": measured.get("target_offset")
        },
        "raw_ffmpeg_loudnorm_json": measured
    }


def run_qc():
    qc = REL / "qc"
    qc.mkdir(exist_ok=True)
    files = ["ep001_master_16x9_v1.mp4", "ep001_shorts_9x16_full_v1.mp4",
             "ep001_shorts_9x16_hook_v1.mp4", "ep001_shorts_9x16_discovery_v1.mp4"]
    summary = {}
    for fn in files:
        f = REL / fn
        if not f.exists():
            print("[qc][WARN] нет файла", fn)
            continue
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                            "format=duration,size,bit_rate:stream=codec_name,width,height,r_frame_rate,pix_fmt",
                            "-of", "json", str(f)], capture_output=True, text=True)
        (qc / (f.stem + "_ffprobe.json")).write_text(r.stdout)
        dur = float(json.loads(r.stdout)["format"]["duration"])
        summary[fn] = dur
        print("[qc]", fn, round(dur, 2), "s,", f.stat().st_size // 1048576, "MB")
    times = [1.0, 4.0, 8.0, 10.6, 12.0, 15.5, 19.0, 26.0, 30.0, 36.0, 42.0, 48.0,
             55.0, 62.0, 74.0, 79.0, 84.0, 92.0, 99.0, 113.0, 126.0, 136.0, 154.0, 164.0,
             176.0, 182.0, 190.0, 200.0, 209.0, 216.0, 227.0, 236.0, 250.0, 258.0]
    import io
    cells = []
    for tt in times:
        r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", str(tt),
                            "-i", str(REL / "ep001_master_16x9_v1.mp4"), "-frames:v", "1",
                            "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
        im = Image.open(io.BytesIO(r.stdout)).convert("RGB")
        im.thumbnail((480, 270))
        cells.append((tt, im))
    for sheet_i, chunk in enumerate([cells[:12], cells[12:24], cells[24:]]):
        if not chunk:
            continue
        cols = 4
        rows = math.ceil(len(chunk) / cols)
        sheet = Image.new("RGB", (cols * 490 + 10, rows * 320 + 10), (18, 18, 24))
        dd = ImageDraw.Draw(sheet)
        for i, (tt, im) in enumerate(chunk):
            x = 10 + (i % cols) * 490
            y = 10 + (i // cols) * 320
            sheet.paste(im, (x, y))
            dd.text((x + 4, y + 272), "%d:%02d" % (int(tt) // 60, int(tt) % 60),
                    font=ImageFont.truetype(FONT_B, 20), fill=(255, 255, 120))
        sheet.save(qc / f"contact_sheet_{sheet_i + 1}.jpg", quality=85)
        print("[qc] контактный лист", sheet_i + 1, sheet.size)
    final_wav = REL / "ep001_final_mix_v1.wav"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(final_wav),
                        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True, check=True)
    report = build_loudness_report(r.stderr, final_wav)
    (qc / "loudness_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print("[qc] post-limiter loudness:", report["final_output_measurement"],
          "SHA256:", report["measured_file_sha256"])
    wv = load_wav(REL / "ep001_final_mix_v1.wav")
    win = SR * 2
    silent = []
    run_start = None
    th = 0.004
    for i in range(0, len(wv) - win, win):
        if np.max(np.abs(wv[i:i + win])) < th:
            if run_start is None:
                run_start = i / SR
        else:
            if run_start is not None and i / SR - run_start > 4.0:
                silent.append((round(run_start, 1), round(i / SR, 1)))
            run_start = None
    if run_start is not None and len(wv) / SR - run_start > 4.0:
        silent.append((round(run_start, 1), round(len(wv) / SR, 1)))
    (qc / "silence_gaps.json").write_text(json.dumps(silent))
    print("[qc] паузы >4 c:", silent if silent else "нет")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mix", action="store_true")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--mux", action="store_true")
    ap.add_argument("--qc", action="store_true")
    ap.add_argument("--preview", action="store_true", help="тестовые кадры в /tmp/preview")
    ap.add_argument("--from", dest="from_f", default=None)
    ap.add_argument("--to", dest="to_f", default=None)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    if args.preview:
        dubs = build_mix()
        os.makedirs("/tmp/preview", exist_ok=True)
        for tt in (2.0, 6.5, 11.0, 15.0, 26.5, 47.0, 73.0, 79.0, 84.0, 113.0, 125.0, 141.0,
                   152.0, 165.0, 181.5, 190.0, 207.0, 216.0, 221.0, 233.0, 251.0, 258.5):
            fi = int(tt * FPS)
            fr = render_frame(fi, dubs)
            fr.convert("RGB").save(f"/tmp/preview/f_{int(tt*10):04d}.jpg", quality=88)
            print("[preview]", tt, "s saved")
        return
    dubs = None
    if args.mix or not (args.render or args.mux or args.qc):
        dubs = build_mix()
        build_srt(dubs)
    if args.render:
        if dubs is None:
            dubs = build_mix()
        run_render(args, dubs)
    if args.mux:
        run_mux()
    if args.qc:
        run_qc()

if __name__ == "__main__":
    main()
