#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
МЕХАНИЗМ РЕАЛЬНОГО ВИДЕО «А ПОЧЕМУ?» (Real Video Engine) v1.0.0
================================================================

Самоходный производственный конвейер: от контрактного JSON эпизода до
проверенного мастер-файла с изображениями, голосами, звуком, монтажом и
доказанной продолжительностью. Ничего не изобретается заново: все практики
уже утверждены в репозитории и встроены сюда как код.

Интегрированные практики (не изобретать в каждом запуске — здесь они всегда):
  WBL v1.0 (Global Benchmark Layer)              — постоянный слой среды:
    W1 Disney-12 как базовая грамматика движения: только плавные медленные
       зумы, никакой дрожи (zoompan с фиксированным шагом).
    W2 Детская читаемость: главный объект крупный; чипы в зоне 9:16.
    W3 Никакого мерцания/стробоскопа: переходы только через xfade 0.5 c,
       затемнения мягкие; luma-flash-check обязателен на VERIFY.
    W4 Модель ≠ реальность: чип «МОДЕЛЬ» постоянен на модельных сценах.
    W5 dailies-QC культура: ни один файл не считается готовым без проверки;
       VERIFY производит машиночитаемые доказательства (QC-JSON).
    W6 Детерминированная сборка: параметры монтажа фиксированы в контракте,
       арт-кэш версионируется с sha256 (арт-манифест).
    W7 Границы неизменны: движок не переписывает сценарий, партитуру и
       реестр; он только реализует утверждённые контракты.
  AAPS границы циклов (F28–F38):
    ART  = ключевые кадры (layout/блокинг) по визуальному канону;
    ASSEMBLE = монтаж без смены контента (кроссфейды, чипы, марка);
    MIX  = только утверждённые G4-фонограммы, без пересинтеза;
    VERIFY = приёмка реальными проверками, не «файл существует».
  Правила ворот (PRODUCTION_GATES_G0_G7.md):
    PASS ставится только по доказательствам; незаписанные ролики не
    засчитываются; VERIFY пишет ffprobe/QC-отчёты в qc/.

CLI:
  python3 real_video_engine.py episodes/apo-chemu-002.json --stage art
  python3 real_video_engine.py episodes/apo-chemu-002.json --stage assemble --mode animatic
  python3 real_video_engine.py episodes/apo-chemu-002.json --stage assemble --mode master
  python3 real_video_engine.py episodes/apo-chemu-002.json --stage verify  --mode master
  python3 real_video_engine.py episodes/apo-chemu-002.json --stage package --mode master

Всё идемпотентно: повторный запуск не пересоздаёт существующие артефакты
(арт-кэш), кроме явного --force.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import time
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

APO = Path(__file__).resolve().parent.parent          # GENESIS/production/apo-chemu
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_BOOK = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# ---------------------------------------------------------------- канон (VISUAL_CANON_v1.md)
STYLE_PREFIX = (
    "Детский обучающий мультсериал: объёмная стилизованная 3D-мультипликация "
    "с мягкими материалами, тёплая студийная палитра, дневной сад и мастерская, "
    "мягкие округлые формы, мягкий рассеянный свет без резких теней, крупная "
    "читаемая композиция. Без текста, без надписей, без букв и цифр в кадре."
)
SAFETY_SUFFIX = (
    " Настроение спокойное и доброжелательное; ничего пугающего; без вспышек."
)
CHAR_PROMPTS = {
    "tim": "мальчик 7 лет, растрёпанные светло-каштановые волосы, большие карие глаза, бирюзовое худи с белой нашивкой-компасом, синие джинсы, красные кроссовки",
    "mira": "девочка 8 лет, тёмно-каштановые волосы в два пучка по бокам, жёлтая куртка-ветровка со светоотражающими полосами, фиолетовый рюкзак",
    "beep": "маленький робот-капсула с белым корпусом, бирюзовый светящийся индикатор, экран-лицо с двумя овальными глазами, парит над землёй",
    "pixel": "кот с графитовой серой шерстью и зелёным ошейником",
    "bublik": "щенок с кремовой шерстью и оранжевым платком",
    "adult": "взрослый помощник в нейтральной серой рабочей одежде",
}

# W3/W1: фиксированные параметры монтажа (детерминизм)
FPS = 25
XF = 0.5                       # длительность кроссфейда
ZOOM_RATE = 0.00045            # шаг зума за кадр (медленно)
ZOOM_MAX = 1.10
FADE_IN = 0.6
FADE_OUT = 1.6
SR = 24000                     # рабочая частота микса (дубли G4 — 24 кГц)
PEAK = 0.88                    # целевой пик мастера (практика G4/G6 EP001)


# ================================================================ утилиты

def sh(cmd: list[str], timeout: int = 600) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def ff(*args: str, timeout: int = 900) -> subprocess.CompletedProcess:
    return sh(["ffmpeg", "-nostdin", "-v", "error", "-y", *args], timeout=timeout)


def run_ok(p: subprocess.CompletedProcess, what: str) -> None:
    if p.returncode != 0:
        sys.exit(f"[engine] FAIL: {what}\n{p.stderr[-2000:]}")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def episode_prefix(cfg: dict) -> str:
    episode_no = cfg.get("episode_no", 2)
    if not isinstance(episode_no, int) or isinstance(episode_no, bool) or episode_no < 1:
        raise ValueError("episode_no must be a positive integer")
    return f"ep{episode_no:03d}"


def master_filename(cfg: dict) -> str:
    """Derive the master name from the episode contract, not an EP002 constant."""
    name = cfg.get("master_filename", f"{episode_prefix(cfg)}_master_16x9_v1.mp4")
    if not isinstance(name, str) or Path(name).name != name or not name.endswith(".mp4"):
        raise ValueError("master_filename must be a safe .mp4 filename")
    return name


def z_ai_image(prompt: str, out: Path, size: str = "1344x768", retries: int = 3) -> None:
    """Генерация ключевого кадра через платформенный T2I. W6: фикс. ретраи."""
    out.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(1, retries + 1):
        p = sh(["z-ai", "image", "-p", prompt, "-o", str(out), "-s", size], timeout=300)
        if p.returncode == 0 and out.exists() and out.stat().st_size > 40000:
            try:  # изображение не пустое и не «серый лист»
                im = Image.open(out).convert("RGB")
                colors = im.resize((64, 64)).getcolors(maxcolors=4096)
                if colors and len(colors) > 300:
                    return
            except Exception:
                pass
        time.sleep(6 * attempt)
        if out.exists():
            out.unlink()
    sys.exit(f"[engine] FAIL: ар-генерация не удалась после {retries} попыток: {out.name}")


def load_wav(path: Path) -> np.ndarray:
    """WAV → float32 mono @ SR (линейный ресемплинг при расхождении)."""
    with wave.open(str(path), "rb") as w:
        rate, nch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(w.getnframes())
    assert sw == 2, f"16-bit PCM ожидается: {path}"
    data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if nch > 1:
        data = data.reshape(-1, nch).mean(axis=1)
    if rate != SR:
        t_old = np.arange(len(data), dtype=np.float64) / rate
        t_new = np.arange(int(len(data) * SR / rate), dtype=np.float64) / SR
        data = np.interp(t_new, t_old, data).astype(np.float32)
    return data


def save_wav(path: Path, data: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = (np.clip(data, -1.0, 1.0) * 32767).astype("<i2").tobytes()
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm)


def place(buf: np.ndarray, d: np.ndarray, t0: float, gain: float = 1.0,
          fade_in: float = 0.012, fade_out: float = 0.012) -> None:
    """Класть дубль/SFX в буфер с микро-фейдами (анти-щёлчок)."""
    i0 = int(round(t0 * SR))
    if i0 >= len(buf):
        return
    n = min(len(d), len(buf) - i0)
    seg = d[:n].copy() * gain
    fi, fo = max(int(fade_in * SR), 1), max(int(fade_out * SR), 1)
    k = min(fi, n)
    seg[:k] *= np.linspace(0, 1, k, dtype=np.float32)
    k = min(fo, n)
    seg[n - k:] *= np.linspace(1, 0, k, dtype=np.float32)
    buf[i0:i0 + n] += seg


def norm_peak(d: np.ndarray, peak: float = PEAK) -> np.ndarray:
    m = float(np.max(np.abs(d))) or 1.0
    return (d / m * peak).astype(np.float32)


def ffprobe_json(path: Path) -> dict:
    p = sh(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)])
    return json.loads(p.stdout or "{}")


# ================================================================ СТАДИЯ ART (ключевые кадры по канону)

def stage_art(cfg: dict, force: bool = False) -> Path:
    art_dir = APO / "assets/video" / cfg["episode_dir"] / "art"
    art_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = art_dir / "art_manifest.json"
    if manifest_path.exists():
        old = json.loads(manifest_path.read_text(encoding="utf-8"))
        have = {i["file"]: i for i in old.get("images", [])}
    else:
        have = {}
    manifest = {"schema": "genesis-art-cache", "engine": "real_video_engine 1.0.0",
                "cached_at": time.strftime("%Y-%m-%d %H:%M:%S"), "images": []}
    for img in cfg["art"]:
        name, spec = img["file"], img["spec"]
        out = art_dir / f"{name}.png"
        cast = " ".join(CHAR_PROMPTS[c] for c in spec.get("cast", []))
        prompt = f"{STYLE_PREFIX} {spec['composition']} {cast}.{SAFETY_SUFFIX}"
        if out.exists() and not force:
            status = "cache"
        else:
            z_ai_image(prompt, out)
            status = "generated"
        # upscale под детерминированный зумпэн (сглаживание дрожи, W1)
        big = art_dir / f"{name}_3840.png"
        if not big.exists() or force:
            run_ok(ff("-i", str(out), "-vf", "scale=3840:2194:flags=lanczos,crop=3840:2160", str(big)),
                   f"upscale {name}")
        manifest["images"].append({"file": out.name, "prompt": prompt, "status": status,
                                   "sha256": sha256(out), "upscaled": big.name})
        print(f"[art] {name}: {status} ({out.stat().st_size // 1024} KiB)")
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[art] манифест: {manifest_path}")
    return art_dir


# ================================================================ СТАДИЯ MIX (только утверждённые G4-фонограммы)

def stage_mix(cfg: dict, mode: str) -> Path:
    total = int(round(cfg["duration_s"] * SR))
    tracks = {k: np.zeros(total, dtype=np.float32) for k in ("dialogue", "effects", "music")}

    for d in cfg["dubs"]:
        data = load_wav(APO / d["file"])
        place(tracks["dialogue"], data, d["at_s"], d.get("gain", 1.0))
        print(f"[mix] {Path(d['file']).name} @ {d['at_s']:.2f}s ({len(data)/SR:.2f}s)")
    for s in cfg["sfx"]:
        data = load_wav(APO / s["file"])
        if s.get("fade_out"):
            k = int(s["fade_out"] * SR)
            if k < len(data):
                data = data.copy()
                data[-k:] *= np.linspace(1, 0, k, dtype=np.float32)
        place(tracks["effects"], data, s["at_s"], s.get("gain", 0.6))
        print(f"[mix] sfx {Path(s['file']).name} @ {s['at_s']:.2f}s g={s.get('gain', 0.6)}")
    for b in cfg.get("beds", []):
        data = load_wav(APO / b["file"])
        t = b["from_s"]
        while t < b["to_s"] - 0.5:
            span = min(len(data) / SR, b["to_s"] - t)
            place(tracks["music"], data[:int(span * SR)], t, b.get("gain", 0.28),
                  fade_in=1.2 if t == b["from_s"] else 0.4,
                  fade_out=1.5 if t + len(data) / SR >= b["to_s"] else 0.4)
            t += len(data) / SR
        print(f"[mix] bed {Path(b['file']).name} {b['from_s']}-{b['to_s']}s g={b.get('gain')}")
    j = cfg.get("jingle")
    if j:
        place(tracks["effects"], load_wav(APO / j["file"]), j["at_s"], j.get("gain", 0.85))
        print(f"[mix] jingle @ {j['at_s']}s")

    mix = norm_peak(tracks["dialogue"] + tracks["effects"] + tracks["music"])
    if mode == "animatic":
        out = APO / "assets/audio" / cfg["episode_dir"] / f"{cfg['episode_dir']}_animatic_audio_v1.wav"
        save_wav(out, mix)
        return out
    rel = APO / "assets/release" / cfg["episode_dir"]
    out = rel / f"{episode_prefix(cfg)}_final_mix_v1.wav"
    save_wav(out, mix)
    stems = rel / "stems"
    stems.mkdir(parents=True, exist_ok=True)
    save_wav(stems / "dialogue_stem_v1.wav", tracks["dialogue"])
    save_wav(stems / "effects_stem_v1.wav", tracks["effects"])
    save_wav(stems / "music_stem_v1.wav", tracks["music"])
    print(f"[mix] мастер-микс: {out} ({len(mix)/SR:.2f}s), стемы: {stems}")
    return out


# ================================================================ PIL-графика оверлеев (чипы, марка, обложка)

def _chip_img(text: str, fs: int = 34) -> Image.Image:
    font = ImageFont.truetype(FONT_BOLD, fs)
    tmp = Image.new("RGBA", (10, 10))
    box = ImageDraw.Draw(tmp).textbbox((0, 0), text, font=font)
    w, h = box[2] - box[0] + 44, box[3] - box[1] + 30
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, h - 1], radius=16, fill=(27, 42, 51, 216))
    ImageDraw.Draw(im).text((22 - box[0], 15 - box[1]), text, font=font, fill=(255, 255, 255, 255))
    return im


def stage_overlays(cfg: dict, art_dir: Path, mode: str) -> Path:
    """Чипы «МОДЕЛЬ» (W4) + тег аниматика. Чипы — в зоне 9:16 (W2)."""
    ov_dir = art_dir / "overlays"
    ov_dir.mkdir(parents=True, exist_ok=True)
    for c in cfg.get("chips", []):
        _chip_img(c["text"]).save(ov_dir / f"{c['id']}.png")
    if mode == "animatic":
        _chip_img("АНИМАТИК v1 · скретч", 30).save(ov_dir / "_animatic_tag.png")
    return ov_dir


def make_brand_card(cfg: dict, art_dir: Path) -> Path:
    """Карта серии-марки: текст рисуем мы (PIL), не генерацией — без искажённых букв."""
    ov_dir = art_dir / "overlays"
    ov_dir.mkdir(parents=True, exist_ok=True)
    W, H = 1920, 1080
    im = Image.new("RGBA", (W, H), (27, 42, 51, 255))
    # мягкое свечение фона
    for r, a, col in ((820, 24, (46, 196, 182)), (600, 26, (46, 196, 182)), (400, 30, (111, 227, 255))):
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(gl).ellipse([W // 2 - r, H // 2 - r, W // 2 + r, H // 2 + r], fill=col + (a,))
        im = Image.alpha_composite(im, gl.filter(ImageFilter.GaussianBlur(80)))
    d = ImageDraw.Draw(im)
    # пузырь-логотип: мягкий радиальный градиент + переливчатый обод + блики
    cx, cy, r = W // 2, 400, 200
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gx = np.zeros((H, W, 4), dtype=np.uint8)
    yy, xx = np.mgrid[0:H, 0:W]
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
    inside = np.clip(1.0 - dist, 0, 1)
    gx[..., 0] = (111 + 60 * inside).astype(np.uint8)   # teal→lighter
    gx[..., 1] = (227 - 40 * inside).astype(np.uint8)
    gx[..., 2] = 255
    gx[..., 3] = (60 + 90 * inside ** 0.6).astype(np.uint8)
    grad = Image.fromarray(gx, "RGBA")
    im = Image.composite(Image.alpha_composite(im, grad), im, mask)
    rim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(rim)
    for a0, a1, col in ((200, 340, (111, 227, 255, 200)), (340, 80, (255, 160, 220, 180)), (80, 200, (255, 209, 102, 180))):
        dr.arc([cx - r, cy - r, cx + r, cy + r], start=a0, end=a1, fill=col, width=9)
    im = Image.alpha_composite(im, rim)
    d = ImageDraw.Draw(im)
    d.ellipse([cx - 120, cy - 140, cx - 40, cy - 80], fill=(255, 255, 255, 90))
    d.ellipse([cx + 60, cy + 40, cx + 110, cy + 90], fill=(255, 255, 255, 55))
    d.ellipse([cx - 40, cy + 90, cx + 10, cy + 130], fill=(255, 255, 255, 40))
    f_big = ImageFont.truetype(FONT_BOLD, 112)
    f_mid = ImageFont.truetype(FONT_BOOK, 42)
    f_sm = ImageFont.truetype(FONT_BOOK, 34)
    for t, font, y, col in (("А ПОЧЕМУ?", f_big, 660, (255, 255, 255)),
                            (cfg["title"], f_mid, 836, (255, 209, 102)),
                            (f"Выпуск {cfg['episode_no']} · серия «А ПОЧЕМУ?»", f_sm, 906, (200, 214, 222))):
        b = d.textbbox((0, 0), t, font=font)
        d.text(((W - b[2] + b[0]) / 2, y), t, font=font, fill=col)
    out = ov_dir / "brand_card.png"
    im.convert("RGB").save(out, quality=95)
    big = ov_dir / "brand_card_3840.png"
    run_ok(ff("-i", str(out), "-vf", "scale=3840:2160:flags=lanczos", str(big)), "brand upscale")
    return big


def make_thumb(cfg: dict, art_dir: Path) -> Path:
    src = Image.open(art_dir / f"{cfg['thumb']['base']}.png").convert("RGB")
    im = src.resize((1280, 731), Image.LANCZOS).crop((0, 0, 1280, 720))
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle([40, 500, 1240, 686], radius=24, fill=(27, 42, 51, 200))
    d.text((66, 512), "А ПОЧЕМУ?", font=ImageFont.truetype(FONT_BOLD, 58), fill=(111, 227, 255))
    d.text((66, 586), cfg["thumb"]["caption"], font=ImageFont.truetype(FONT_BOLD, 40), fill=(255, 209, 102))
    out = APO / "assets/release" / cfg["episode_dir"] / cfg["thumb"]["file"]
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, quality=90)
    return out


# ================================================================ СТАДИЯ ASSEMBLE (детерминированный монтаж)

def _zoom_filter(direction: str) -> str:
    """W1: фиксированный медленный зум по центру; выход 1920x1080@25."""
    if direction == "in":
        z = f"min(1+{ZOOM_RATE}*on,{ZOOM_MAX})"
    elif direction == "out":
        z = f"max({ZOOM_MAX}-{ZOOM_RATE}*on,1.001)"
    else:
        z = "min(1+0.0002*on,1.05)"
    return (f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
            f":d={FPS * 45}:s=1920x1080:fps={FPS}")


def _over(seg: Path, png: Path, x: int, y: int, tag: str) -> None:
    tmp = Path(str(seg) + f".{tag}.mp4")
    run_ok(ff("-i", str(seg), "-i", str(png),
              "-filter_complex", f"[0:v][1:v]overlay={x}:{y}:eof_action=repeat[v]",
              "-map", "[v]", "-an", "-c:v", "libx264", "-preset", "medium",
              "-crf", "20", "-pix_fmt", "yuv420p", str(tmp)), f"overlay {tag}")
    seg.unlink()
    tmp.rename(seg)


def stage_assemble(cfg: dict, mode: str) -> Path:
    art_dir = APO / "assets/video" / cfg["episode_dir"] / "art"
    ov_dir = stage_overlays(cfg, art_dir, mode)
    brand = make_brand_card(cfg, art_dir)
    vdir = APO / "assets/video" / cfg["episode_dir"]
    vdir.mkdir(parents=True, exist_ok=True)

    segs: list[dict] = []
    for sc in cfg["scenes"]:
        for shot in sc["shots"]:
            segs.append({"art": shot["img"], "span": shot["to_s"] - shot["from_s"],
                         "zoom": shot.get("zoom", "in"), "chip": shot.get("chip"),
                         "name": f"s{sc['n']:02d}_{shot['img']}"})
    segs.append({"art": "brand_card", "span": cfg["duration_s"] - cfg["brand_start_s"],
                 "zoom": "subtle", "chip": None, "name": "brand"})

    tmp = vdir / (".segs" if mode == "animatic" else ".segs_master")  # кэш по режимам: у аниматика свой тег
    tmp.mkdir(exist_ok=True)
    paths: list[Path] = []
    for i, s in enumerate(segs):
        raw = s["span"] + (XF if i < len(segs) - 1 else 0)
        seg = tmp / f"{i:02d}_{s['name']}.mp4"
        if not (seg.exists() and seg.stat().st_size > 100000):  # возобновляемость: готовые сегменты не перекодируем
            src = brand if s["art"] == "brand_card" else (art_dir / f"{s['art']}_3840.png")
            run_ok(ff("-loop", "1", "-framerate", str(FPS), "-i", str(src),
                      "-filter_complex", f"[0:v]{_zoom_filter(s['zoom'])},trim=duration={raw:.3f},setpts=PTS-STARTPTS[v]",
                      "-map", "[v]", "-an", "-c:v", "libx264", "-preset", "medium",
                      "-crf", "20", "-pix_fmt", "yuv420p", str(seg)), f"segment {s['name']}")
            if s["chip"]:  # чип поверх, постоянный, в зоне 9:16 (W4/W2)
                _over(seg, ov_dir / f"{s['chip']}.png", 660, 985, f"chip{i}")
            if mode == "animatic":
                _over(seg, ov_dir / "_animatic_tag.png", 1556, 34, f"tag{i}")
            print(f"[assemble] сегмент {i:02d} {s['name']}: {raw:.2f}s (encoded)")
        else:
            print(f"[assemble] сегмент {i:02d} {s['name']}: cache")
        paths.append(seg)

    # xfade-цепочка: плавные кроссфейды (W3), затемнения только начало/конец
    inputs: list[str] = []
    for p in paths:
        inputs += ["-i", str(p)]
    flt, prev, off_acc = [], "[0:v]", 0.0
    for i in range(len(paths) - 1):
        off_acc += segs[i]["span"]
        flt.append(f"{prev}[{i + 1}:v]xfade=transition=fade:duration={XF}:offset={off_acc:.3f}[x{i}]")
        prev = f"[x{i}]"
    flt.append(f"{prev}fade=t=in:st=0:d={FADE_IN},"
               f"fade=t=out:st={cfg['duration_s'] - FADE_OUT:.3f}:d={FADE_OUT}[vout]")
    silent = tmp / "video_only.mp4"
    run_ok(ff(*inputs, "-filter_complex", ";".join(flt), "-map", "[vout]",
              "-c:v", "libx264", "-preset", "medium", "-crf", "20",
              "-pix_fmt", "yuv420p", str(silent), "-t", f"{cfg['duration_s']:.3f}"), "xfade chain")

    mix = stage_mix(cfg, mode)
    if mode == "animatic":
        out = vdir / "animatic_scratch_v1.mp4"
    else:
        out = APO / "assets/release" / cfg["episode_dir"] / master_filename(cfg)
    run_ok(ff("-i", str(silent), "-i", str(mix),
              "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
              "-b:a", "112k", "-ar", "48000", "-movflags", "+faststart", str(out)), f"mux {out.name}")
    shutil.rmtree(tmp)
    print(f"[assemble] готово: {out} ({out.stat().st_size // 1048576} MiB)")
    return out


# ================================================================ СТАДИЯ PACKAGE (шорты, SRT, обложка)

def srt_ts(t: float) -> str:
    ms = int(round((t - int(t)) * 1000))
    if ms == 1000:
        t, ms = t + 1, 0
    h, m, s = int(t // 3600), int(t % 3600 // 60), int(t % 60)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def stage_package(cfg: dict) -> dict:
    rel = APO / "assets/release" / cfg["episode_dir"]
    sub = APO / "assets/subtitles" / cfg["episode_dir"]
    sub.mkdir(parents=True, exist_ok=True)
    master = rel / master_filename(cfg)
    verify_path = rel / "qc" / f"{master.stem}_verify.json"
    if not verify_path.is_file():
        raise RuntimeError("package blocked: final master has no VERIFY evidence")
    verify_report = json.loads(verify_path.read_text(encoding="utf-8"))
    if (not master.is_file()
            or verify_report.get("status") != "PASS"
            or verify_report.get("master_sha256") != sha256(master)
            or verify_report.get("master_size_bytes") != master.stat().st_size):
        raise RuntimeError("package blocked: final master is not the exact verified PASS artifact")
    independent_qa_path = rel / "qc" / "runtime_final_master_qa.json"
    if not independent_qa_path.is_file():
        raise RuntimeError("package blocked: independent Runtime final-master QA evidence is missing")
    independent_qa = json.loads(independent_qa_path.read_text(encoding="utf-8"))
    if (independent_qa.get("status") != "PASS"
            or independent_qa.get("sha256") != sha256(master)
            or independent_qa.get("size_bytes") != master.stat().st_size):
        raise RuntimeError("package blocked: independent QA does not bind to the exact master bytes")
    made: dict[str, Path] = {}

    lines = []
    for d in cfg["dubs"]:
        txt = d["text"]
        parts = [txt[:44], txt[44:]] if len(txt) > 44 else [txt]
        lines.append(f"{len(lines) + 1}\n{srt_ts(d['at_s'])} --> {srt_ts(d['at_s'] + d['dur_s'])}\n" + "\n".join(parts))
    srt = sub / f"{episode_prefix(cfg)}_captions_ru_v1.srt"
    srt.write_text("\n\n".join(lines) + "\n", encoding="utf-8")
    made["srt"] = srt

    crops = {"hook": (0, cfg["shorts"]["hook_s"]),
             "discovery": (cfg["shorts"]["discovery_from_s"], cfg["shorts"]["discovery_s"]),
             "full": (0, cfg["duration_s"])}
    for name, (frm, dur) in crops.items():
        out = rel / f"{episode_prefix(cfg)}_shorts_9x16_{name}_v1.mp4"
        run_ok(ff("-ss", f"{frm:.2f}", "-t", f"{dur:.2f}", "-i", str(master),
                  "-vf", "crop=608:1080:656:0,scale=1080:1920:flags=lanczos",
                  "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p",
                  "-c:a", "aac", "-b:a", "96k", "-ar", "48000", "-movflags", "+faststart",
                  str(out)), f"short {name}")
        made[f"short_{name}"] = out

    made["thumb"] = make_thumb(cfg, APO / "assets/video" / cfg["episode_dir"] / "art")
    print("[package] " + json.dumps({k: str(v) for k, v in made.items()}, ensure_ascii=False))
    return made


# ================================================================ СТАДИЯ VERIFY (только реальные проверки)

def stage_verify(cfg: dict, mode: str) -> dict:
    qc_dir = APO / "assets/release" / cfg["episode_dir"] / "qc"
    qc_dir.mkdir(parents=True, exist_ok=True)
    vid = ((APO / "assets/video" / cfg["episode_dir"] / "animatic_scratch_v1.mp4") if mode == "animatic"
           else (APO / "assets/release" / cfg["episode_dir"] / master_filename(cfg)))
    report: dict = {"video": str(vid), "mode": mode, "checks": {}}

    # 1) продолжительность — проверенная, не заявленная
    info = ffprobe_json(vid)
    dur = float(info["format"]["duration"])
    report["checks"]["duration"] = {"duration_s": dur, "target_s": cfg["duration_s"],
                                    "ok": abs(dur - cfg["duration_s"]) <= 1.0}
    (qc_dir / f"{vid.stem}_ffprobe.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")

    # 2) чёрные/пустые кадры + 3) мерцание (W3)
    fr_dir = qc_dir / "_frames"
    if fr_dir.exists():
        shutil.rmtree(fr_dir)
    fr_dir.mkdir(parents=True)
    ff("-i", str(vid), "-vf", "fps=10,scale=320:180", str(fr_dir / "f%05d.jpg"), timeout=1800)
    frames = sorted(fr_dir.glob("f*.jpg"))
    luma, blank = [], 0
    for f in frames:
        g = np.asarray(Image.open(f).convert("L"), dtype=np.float32) / 255.0
        m = float(g.mean())
        luma.append(m)
        if m < 0.06 and float(g.std()) < 0.05:
            blank += 1
    luma = np.array(luma)
    jumps = np.abs(np.diff(luma))
    flash_frames = int((jumps > 0.30).sum())
    blank_pct = 100.0 * blank / max(len(frames), 1)
    report["checks"]["frames"] = {"sampled": len(frames), "blank_pct": round(blank_pct, 2),
                                  "ok_blank": blank_pct < 6.0,
                                  "flash_jumps_gt_0.30": flash_frames, "ok_flash": flash_frames <= 3}
    (qc_dir / f"{vid.stem}_luma_flash_check.json").write_text(
        json.dumps({"max_jump": float(jumps.max()) if len(jumps) else 0.0,
                    "flash_jumps": flash_frames}, ensure_ascii=False), encoding="utf-8")
    shutil.rmtree(fr_dir)

    # 4) аудио присутствует и не тише тишины
    ainfo = ffprobe_json(vid)
    astream = next((s for s in ainfo.get("streams", []) if s.get("codec_type") == "audio"), None)
    report["checks"]["audio_stream"] = bool(astream)

    # 5) громкость (EBU R128)
    p = sh(["ffmpeg", "-nostdin", "-i", str(vid), "-af", "loudnorm=print_format=json", "-f", "null", "-"], timeout=900)
    if p.returncode != 0:
        raise RuntimeError(f"ffmpeg loudnorm failed ({p.returncode}): {p.stderr[-1200:]}")
    tail = p.stderr[-1200:]
    try:
        j = json.loads(tail[tail.index("{"):tail.rindex("}") + 1])
        ok_l = -21.0 <= float(j.get("input_i", -99.0)) <= -13.0
        report["checks"]["loudness"] = {"input_i": j.get("input_i"), "input_tp": j.get("input_tp"),
                                        "ok": ok_l}
    except Exception as exc:
        report["checks"]["loudness"] = {
            "note": "loudnorm parse fail", "ok": False,
            "status": "UNKNOWN", "error": f"{type(exc).__name__}: {exc}",
        }

    # Bind the verdict to the exact master bytes, not merely its pathname.
    report["master_sha256"] = sha256(vid)
    report["master_size_bytes"] = vid.stat().st_size
    required_checks = (
        report["checks"].get("duration", {}).get("ok") is True
        and report["checks"].get("frames", {}).get("sampled", 0) > 0
        and report["checks"].get("frames", {}).get("ok_blank") is True
        and report["checks"].get("frames", {}).get("ok_flash") is True
        and report["checks"].get("audio_stream") is True
        and report["checks"].get("loudness", {}).get("ok") is True
    )
    report["status"] = "PASS" if required_checks else "FAIL"
    qc_out = qc_dir / f"{vid.stem}_verify.json"
    qc_out.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verify] status={report['status']} {json.dumps(report['checks'], ensure_ascii=False, indent=1)}")
    return report


def main() -> None:
    ap = argparse.ArgumentParser(description="Real Video Engine «А ПОЧЕМУ?»")
    ap.add_argument("config", type=Path)
    ap.add_argument("--stage", required=True, choices=["art", "mix", "assemble", "package", "verify", "all"])
    ap.add_argument("--mode", default="master", choices=["animatic", "master"])
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    cfg = json.loads(a.config.read_text(encoding="utf-8"))
    if a.stage in ("art", "all"):
        stage_art(cfg, a.force)
    if a.stage in ("assemble", "all"):
        stage_assemble(cfg, a.mode)   # mix вызывается внутри assemble
    elif a.stage == "mix":
        stage_mix(cfg, a.mode)
    if a.stage in ("verify", "all"):
        verification = stage_verify(cfg, a.mode)
        if verification.get("status") != "PASS":
            sys.exit("[engine] FAIL: VERIFY did not produce PASS; packaging is blocked")
    if a.stage == "package" and a.mode == "master":
        stage_package(cfg)
    elif a.stage == "all" and a.mode == "master":
        stage_package(cfg)


if __name__ == "__main__":
    main()
