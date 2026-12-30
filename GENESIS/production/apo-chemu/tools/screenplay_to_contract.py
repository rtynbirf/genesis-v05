#!/usr/bin/env python3
"""МЕХАНИЗМ ВСТАВКИ СЦЕНАРИЯ В КОНВЕЙЕР (screenplay → engine contract).

Недостающее звено цепочки «идея → фильм»: движок реального видео
(scripts/real_video_engine.py) ест машинный контракт genesis-episode-contract,
но контракт EP002 был собран агентом ВРУЧНУЮ (РШ-024). Этот инструмент
компилирует контракт ИЗ УТВЕРЖДЁННЫХ ИСТОЧНИКОВ ВОРОТ G2/G3:

    EPISODE_00X_SCREENPLAY_vN.md   (G2: сцены, тайминг, реплики, замок смысла)
  + EPISODE_00X_STORYBOARD.md      (G3: планы, что в кадре, примечания)
  + episodes/apo-chemu-00X.json    (реестр: id, название, аудитория)
  + EP00X_AUDIO_SESSION_MANIFEST.json (G4-подготовка: cue-лист дублей)
  → scripts/episodes/apo-chemu-00X.draft.json (контракт-черновик для движка)

Что выводится механически:
  scenes[]      — номера, названия, тайминги из сценария (сверка со storyboard);
  shots[]       — по строкам раскадровки: img s{n}_{a,b,...}, черновое
                  распределение внутри сцены, zoom по типу плана;
  art[]         — spec.composition = «Что в кадре» + примечание режиссёра,
                  cast по упоминаниям персонажей;
  dubs[]        — каждая реплика сценария: спикер, текст, cue_id из
                  аудио-манифеста; file/at_s/dur_s = null ДО записи G4
                  (связывание — отдельный шаг после G4, поля не выдумываются);
  sfx_pending[] — SFX-упоминания раскадровки (file=null, ждут G4);
  chips[]       — «МОДЕЛЬ»-чип на модельных сценах (правило раскадровки);
  basis[]       — источники и границы: замок смысла сценария переносится
                  в контракт дословно (W7: движок не меняет сценарий).

Fail-closed: расхождение таймингов сценарий↔раскадровка, реплика без cue,
неизвестный спикер, отсутствие замка — вердикт FAIL с перечнем.

Статус контракта — DRAFT: аудио-поля намеренно null; финальный контракт
появляется связыванием после G4. Ничего не выдумывается (правило ТЗ: не
засчитывается того, чего нет).

Выход: JSON в stdout (--out — файл); коды: 0 PASS, 1 FAIL, 3 ошибка входов.
Python stdlib only. Детерминирован: одинаковые входы → байт-в-байт выход.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

TOOL = "screenplay_to_contract 1.0.0"
SCHEMA = "genesis-episode-contract"

SCENE_RE = re.compile(r"^### Сцена (\d+) — (.+?)\s*\(Тайминг\s*(\d{1,2}):(\d{2})\s*[–—-]\s*(\d{1,2}):(\d{2})[^)]*\)\s*$", re.M)
SB_SCENE_RE = re.compile(r"^## Сцена (\d+) — .+?\s*\((\d{1,2}):(\d{2})\s*[–—-]\s*(\d{1,2}):(\d{2})[^)]*\)\s*$", re.M)
SB_ROW_RE = re.compile(r"^\|\s*(\d+)\.(\d+)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*$", re.M)
DIALOG_RE = re.compile(r"^\*\*([А-ЯЁ][А-ЯЁ\- ]+?(?:\s*\([^)]*\))?):\*\*\s*[«\"]?(.+?)[»\"]?\s*$", re.M)
EP_ID_RE = re.compile(r"Episode ID:\s*([A-Za-z0-9\-]+)")
VER_RE = re.compile(r"Версия:\s*([0-9][0-9.\w]*)")
LOCK_FIELDS = ("Один вопрос", "Одно открытие", "Не преувеличивать", "Отдельная аналогия")

SPEAKER_MAP = {"ТИМ": "tim", "МИРА": "mira", "БИП": "beep", "ПИКСЕЛЬ": "pixel", "БУБЛИК": "bublik"}
CAST_HINTS = (("бублик", "bublik"), ("пиксель", "pixel"), ("мира", "mira"), ("бип", "beep"), ("тим", "tim"))
ZOOM_BY_TYPE = (("вставка", "out"), ("общий", "in"), ("средний", "in"), ("крупный", "in"), ("врезка", "in"), ("деталь", "in"))
LABELS = ("Кадр", "SFX", "Режиссёр", "Режиссура", "ПЕСЕНКА")


def _s(m: int, s: int) -> float:
    return float(m * 60 + s)


def _norm_text(t: str) -> str:
    """Нормализация ТОЛЬКО для сопоставления: без скобок, кавычек, регистра
    и хвостовых ./! — «?» значим (дрейф «светит!»/«светит?» — реальный)."""
    t = re.sub(r"\([^)]*\)", " ", t)
    t = t.replace("«", "").replace("»", "").replace('"', "")
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"[.!\s]+$", "", t.casefold())
    return t.strip()


def _clean_output(t: str) -> str:
    """Текст реплики для контракта: без кавычек-ёлочек, пробелы схлопнуты;
    регистр, пунктуация и ремарки сохранены как в сценарии."""
    return re.sub(r"\s+", " ", t.replace("«", "").replace("»", "")).strip()


def _norm_performer(p: str) -> str:
    """«Тим»/«Мира VO» → канонический спикер «ТИМ»/«МИРА»; прочее — как есть."""
    p = re.sub(r"\s+VO$", "", p.strip(), flags=re.I)
    for cap in SPEAKER_MAP:
        if p.casefold() == cap.casefold():
            return cap
    return p.upper()


LOCK_HEADERS = ("editorial lock", "замок смысла", "драматургический контракт")


def _extract_lock(text: str) -> str:
    """Секция замка целиком (оба формата: bold-поля EP001/002 и свободные
    пункты EP003 «Драматургический контракт»). Возврат: текст секции."""
    sections = re.split(r"^##\s+", text, flags=re.M)
    for sec in sections:
        first = sec.splitlines()[0] if sec.splitlines() else ""
        if any(h in first.lower() for h in LOCK_HEADERS):
            body = "\n".join(sec.splitlines()[1:]).strip()
            if "один вопрос" in body.lower():
                return body
    return ""


def parse_screenplay(text: str) -> dict:
    scenes = []
    for m in SCENE_RE.finditer(text):
        scenes.append({"n": int(m.group(1)), "title": m.group(2).strip(),
                       "from_s": _s(int(m.group(3)), int(m.group(4))),
                       "to_s": _s(int(m.group(5)), int(m.group(6)))})
    dialog = []
    blocks = re.split(r"(?=^### Сцена \d+ )", text, flags=re.M)
    for b in blocks:
        hm = re.match(r"### Сцена (\d+) ", b)
        if not hm:
            continue
        for d in DIALOG_RE.finditer(b):
            sp = re.sub(r"\s*\([^)]*\)$", "", d.group(1)).strip()
            if sp in LABELS:
                continue
            # в контракт идёт очищенный ОРИГИНАЛ; нормализация — только для сопоставления
            dialog.append({"scene": int(hm.group(1)), "speaker": sp,
                           "text": _clean_output(d.group(2))})
    lock = _extract_lock(text)
    ep = EP_ID_RE.search(text)
    ver = VER_RE.search(text)
    return {"scenes": scenes, "dialog": dialog, "lock": lock,
            "episode_id": ep.group(1) if ep else None,
            "version": ver.group(1) if ver else None}


def parse_storyboard(text: str) -> dict:
    scenes = {int(m.group(1)): {"from_s": _s(int(m.group(2)), int(m.group(3))),
                                 "to_s": _s(int(m.group(4)), int(m.group(5)))}
              for m in SB_SCENE_RE.finditer(text)}
    rows = []
    for m in SB_ROW_RE.finditer(text):
        rows.append({"scene": int(m.group(1)), "idx": int(m.group(2)),
                     "type": m.group(3).strip(), "frame": m.group(4).strip(),
                     "voice": m.group(5).strip(), "note": m.group(6).strip()})
    return {"scenes": scenes, "rows": rows}


def _zoom(shot_type: str) -> str:
    t = shot_type.lower()
    for needle, z in ZOOM_BY_TYPE:
        if needle in t:
            return z
    return "in"


def _cast(*texts: str) -> list[str]:
    blob = " ".join(texts).lower()
    out = []
    for hint, cid in CAST_HINTS:
        if hint in blob and cid not in out:
            out.append(cid)
    return out


def compile_contract(screenplay: str, storyboard: str, registry: dict,
                     manifest: dict | None) -> tuple[dict, list[str]]:
    errors: list[str] = []
    sp = parse_screenplay(screenplay)
    sb = parse_storyboard(storyboard)

    if not sp["scenes"]:
        return {}, ["сценарий: сцены не распознаны (формат '### Сцена N — … (Тайминг M:SS–M:SS)')"]
    if not sp["episode_id"]:
        errors.append("сценарий: нет Episode ID в шапке")
    if not sp["lock"]:
        errors.append("сценарий: секция замка смысла не найдена (Editorial lock / Драматургический контракт с «Один вопрос»)")

    # сценарий ↔ раскадровка: номера и тайминги
    for sc in sp["scenes"]:
        sbs = sb["scenes"].get(sc["n"])
        if sbs is None:
            errors.append("раскадровка: нет сцены %d" % sc["n"])
        elif (sbs["from_s"], sbs["to_s"]) != (sc["from_s"], sc["to_s"]):
            errors.append("тайминги сцены %d расходятся: сценарий %g–%g, раскадровка %g–%g"
                          % (sc["n"], sc["from_s"], sc["to_s"], sbs["from_s"], sbs["to_s"]))
    for n in sb["scenes"]:
        if n not in {s["n"] for s in sp["scenes"]}:
            errors.append("раскадровка: лишняя сцена %d" % n)

    # cue-покрытие реплик (манифест: любой регистр, «Мира VO» → МИРА;
    # animal_sfx-кью (Бублик «Гав!») участвуют в сопоставлении наравне с dialogue)
    cues, non_dialogue = {}, []
    if manifest:
        for it in manifest.get("items", []):
            text = it.get("text")
            if it.get("event") in ("dialogue", "animal_sfx") and text:
                cues[(int(it["scene"]), _norm_performer(it.get("performer", "")),
                      _norm_text(text))] = (it.get("cue_id"), it.get("event"))
            elif it.get("event") != "dialogue":
                non_dialogue.append({"cue_id": it.get("cue_id"), "event": it.get("event"),
                                     "performer": it.get("performer"), "status": it.get("status")})
    dubs, pending_audio = [], []
    for d in sp["dialog"]:
        if d["speaker"] not in SPEAKER_MAP:
            errors.append("неизвестный спикер: %s (сцена %d)" % (d["speaker"], d["scene"]))
            continue
        key = (d["scene"], d["speaker"], _norm_text(d["text"]))
        hit = cues.get(key)
        if hit is None:
            errors.append("реплика без cue в аудио-манифесте: сцена %d, %s: «%s…»"
                          % (d["scene"], d["speaker"], d["text"][:40]))
            continue
        cue, event = hit
        dub = {"cue_id": cue, "scene": d["scene"], "speaker": d["speaker"],
               "text": d["text"], "file": None, "at_s": None, "dur_s": None}
        if event != "dialogue":
            dub["event"] = event
        dubs.append(dub)
        pending_audio.append(cue)

    # сцены + шоты + арт + sfx + чипы
    scenes_out, art, sfx_pending, chips = [], [], [], []
    rows_by_scene: dict[int, list] = {}
    for r in sb["rows"]:
        rows_by_scene.setdefault(r["scene"], []).append(r)
    for sc in sp["scenes"]:
        rows = sorted(rows_by_scene.get(sc["n"], []), key=lambda r: r["idx"])
        if not rows:
            errors.append("раскадровка: нет планов в сцене %d" % sc["n"])
            continue
        dur = sc["to_s"] - sc["from_s"]
        step = dur / len(rows)
        shots = []
        for i, r in enumerate(rows):
            img = "s%d_%s" % (sc["n"], chr(97 + i))
            t0 = round(sc["from_s"] + i * step, 2)
            t1 = round(sc["from_s"] + (i + 1) * step, 2)
            shots.append({"img": img, "from_s": t0, "to_s": t1, "zoom": _zoom(r["type"])})
            art.append({"file": img, "spec": {
                "shot": "%d.%d" % (sc["n"], r["idx"]), "shot_type": r["type"],
                "composition": r["frame"] + ("; Реж.: " + r["note"] if r["note"] else ""),
                "cast": _cast(r["frame"], r["note"])}})
            if r["voice"].startswith("SFX") or ("SFX:" in r["voice"] and "—" != r["voice"].split("SFX:")[1][:1]):
                desc = r["voice"].split("SFX:")[-1].strip().strip('"«»')
                if desc and desc != "—":
                    sfx_pending.append({"scene": sc["n"], "shot": "%d.%d" % (sc["n"], r["idx"]),
                                        "description": desc, "file": None})
        scenes_out.append({"n": sc["n"], "title": sc["title"], "from_s": sc["from_s"],
                           "to_s": sc["to_s"], "shots": shots})
        blob = " ".join(r["frame"] + " " + r["note"] for r in rows).lower()
        has_model = "модель" in sc["title"].lower() or "модель" in blob or "шариков" in blob
        has_vfx = "vfx" in blob
        if has_model:
            chips.append({"id": "chip_model_s%d" % sc["n"],
                          "text": "МОДЕЛЬ · не увеличенное изображение молекул",
                          "scene": sc["n"]})
        elif has_vfx:
            chips.append({"id": "chip_vfx_s%d" % sc["n"],
                          "text": "VFX-слой · проецируемая графика, не смена корпуса",
                          "scene": sc["n"]})

    if errors:
        return {}, errors

    total = max(s["to_s"] for s in sp["scenes"])
    brand = [s for s in sp["scenes"] if "марка" in s["title"].lower()]
    ep_no = int(re.search(r"(\d+)$", sp["episode_id"]).group(1))
    contract = {
        "schema": SCHEMA,
        "engine": TOOL + " (draft)",
        "status": "DRAFT — аудио-поля null до G4; связывание отдельным шагом",
        "episode": sp["episode_id"],
        "episode_no": ep_no,
        "episode_dir": "ep%03d" % ep_no,
        "title": registry.get("title"),
        "duration_s": total,
        "brand_start_s": (brand[-1]["from_s"] if brand else sp["scenes"][-1]["from_s"]),
        "scenes": scenes_out,
        "art": art,
        "dubs": dubs,
        "sfx_pending": sfx_pending,
        "chips": chips,
        "basis": {
            "screenplay": "EPISODE_%03d_SCREENPLAY v%s (editorial lock, %d сцен, тайминг неизменен)"
                          % (ep_no, sp["version"], len(sp["scenes"])),
            "storyboard": "EPISODE_%03d_STORYBOARD (G3: планы, safe-area 9:16)" % ep_no,
            "registry": "episodes/%s.json (%s)" % (sp["episode_id"], registry.get("canonical_id", "")),
            "visual_canon": "VISUAL_CANON_v1.md (стиль B, палитра, персонажи)",
            "audio_manifest": "EP%03d_AUDIO_SESSION_MANIFEST.json (%d cue, статус TODO → G4)"
                              % (ep_no, len(pending_audio)),
            "editorial_lock": sp["lock"],
            "boundaries": "движок не меняет сценарий, партитуру и реестр — только реализует (W7)",
        },
        "pending": {
            "audio_cues": pending_audio,
            "non_dialogue_cues": non_dialogue,
            "note": "после записи G4: связать cue → файл/тайминги (bind_audio), затем контракт финализируется",
        },
    }
    if registry.get("duration_target_seconds") and abs(registry["duration_target_seconds"] - total) > 1:
        contract["pending"]["registry_duration_discrepancy"] = (
            "реестр target %s с ≠ сумма сцен %g с — сверить паспорт эпизода"
            % (registry["duration_target_seconds"], total))
    return contract, []


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Сценарий+раскадровка → контракт движка (механизм вставки)")
    ap.add_argument("--screenplay", required=True)
    ap.add_argument("--storyboard", required=True)
    ap.add_argument("--registry", required=True)
    ap.add_argument("--audio-manifest")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    try:
        sp_text = Path(a.screenplay).read_text(encoding="utf-8")
        sb_text = Path(a.storyboard).read_text(encoding="utf-8")
        registry = json.loads(Path(a.registry).read_text(encoding="utf-8"))
        manifest = json.loads(Path(a.audio_manifest).read_text(encoding="utf-8")) if a.audio_manifest else None
    except (OSError, json.JSONDecodeError) as e:
        print(json.dumps({"verdict": "FAIL", "errors": ["входы не читаются: %s" % e]}, ensure_ascii=False))
        return 3
    contract, errors = compile_contract(sp_text, sb_text, registry, manifest)
    if errors:
        print(json.dumps({"tool": TOOL, "verdict": "FAIL", "errors": errors}, ensure_ascii=False, indent=1))
        return 1
    payload = json.dumps(contract, ensure_ascii=False, indent=1) + "\n"
    if a.out:
        Path(a.out).write_text(payload, encoding="utf-8")
    print(payload)
    return 0


if __name__ == "__main__":
    sys.exit(main())
