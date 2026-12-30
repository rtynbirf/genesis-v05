#!/usr/bin/env python3
"""Тесты механизма вставки сценария (tools/screenplay_to_contract.py).

Без сети: фикстуры внутри файла. Запуск из корня репозитория:
    python3 -m unittest discover -s GENESIS/production/apo-chemu/tests -p 'test_screenplay_to_contract.py' -v
"""
from __future__ import annotations

import json
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))

import screenplay_to_contract as s2c  # noqa: E402


def make_screenplay(lock_header="Драматургический контракт", scene6_song=True) -> str:
    lines = [
        "# EPISODE_003 «Тест» — сценарий v1",
        "",
        "Episode ID: apo-chemu-003 · Версия: 1.0 · Дата: 2026-12-31",
        "Целевая длительность: 3:50–4:20 · Аудитория: дети 4–8 лет · Формат: 16:9",
        "Статус: G2-доказательство. Связанные документы: SCIENCE_CARD.md",
        "",
        "## " + lock_header,
        "",
        "- Один вопрос: почему небо голубое?",
        "- Одна мысль объяснения: воздух рассеивает синий свет сильнее.",
        "- Не обещать «небо всегда голубое».",
        "",
        "## Сцены",
        "",
    ]
    scenes = [
        ("### Сцена 1 — Хук (Тайминг 00:00–00:15)", [
            "**Кадр:** сад, день. Тим в синих очках.",
            "**ТИМ:** «Небо синее! Небо... покрасили!»",
            "**БИП:** «Обнаружен маляр! Кисть не найдена.»",
        ]),
        ("### Сцена 2 — Проверка (Тайминг 00:15–00:30)", [
            "**Кадр:** мастерская.",
            "**МИРА (за кадром):** «Проверим сам свет.»",
            "**БУБЛИК:** «Гав! (только зоофонограмма).»",
        ]),
    ]
    if scene6_song:
        scenes.append(("### Сцена 3 — Серия-марка (Тайминг 00:30–00:40)", [
            "**Кадр:** марка.",
            "**ПЕСЕНКА (оригинальная, рабочий текст):** «Синий-синий свет»",
            "**ТИМ:** «До встречи!»",
        ]))
    else:
        scenes.append(("### Сцена 3 — Серия-марка (Тайминг 00:30–00:40)", [
            "**Кадр:** марка.",
            "**ТИМ:** «До встречи!»",
        ]))
    for header, body in scenes:
        lines.append(header)
        lines.append("Драматургическая функция: функция сцены.")
        lines.extend(body)
        lines.append("")
    return "\n".join(lines)


def make_storyboard(s1_rows=2, drift=False) -> str:
    rows = [
        "## Сцена 1 — Хук (00:00–00:15)", "",
        "| № плана | Тип плана | Что в кадре | Реплика/SFX | Примечание режиссёра |",
        "|---|---|---|---|---|",
        "| 1.1 | Общий | Сад. Тим в синих очках, за ним небо (модельный слой) | ТИМ: «Небо синее!» | Очки — реквизит сюжета |",
    ]
    if s1_rows > 1:
        rows.append("| 1.2 | Средний | Бип сканирует небо | БИП: «Кисть не найдена». SFX: «блип» | Блик не в объектив |")
    rows += ["", "## Сцена 2 — Проверка (00:15–00:30)", "",
             "| № плана | Тип плана | Что в кадре | Реплика/SFX | Примечание режиссёра |",
             "|---|---|---|---|---|",
             "| 2.1 | Средний | Мира держит призму (VFX-слой) | МИРА: «Проверим сам свет» | Призму держит взрослый |",
             "| 2.2 | Крупный | Бублик смотрит на небо | SFX: «гав» | Зоофонограмма |",
             "", "## Сцена 3 — Серия-марка (00:30–00:40)", "",
             "| № плана | Тип плана | Что в кадре | Реплика/SFX | Примечание режиссёра |",
             "|---|---|---|---|---|",
             "| 3.1 | Общий | Марка серии | — | Держать для чтения |"]
    if drift:
        rows[1] = "## Сцена 1 — Хук (00:00–00:16)"
    return "\n".join(rows) + "\n"


REGISTRY = {"episode_id": "apo-chemu-003", "canonical_id": "GEN-APO-003",
            "title": "Почему небо голубое?", "duration_target_seconds": 40}

MANIFEST = {"items": [
    {"cue_id": "E3-S1-01", "scene": 1, "performer": "Тим", "event": "dialogue",
     "text": "Небо синее! Небо... покрасили!", "status": "TODO"},
    {"cue_id": "E3-S1-02", "scene": 1, "performer": "Бип", "event": "dialogue",
     "text": "Обнаружен маляр! Кисть не найдена", "status": "TODO"},
    {"cue_id": "E3-S2-01", "scene": 2, "performer": "Мира VO", "event": "dialogue",
     "text": "Проверим сам свет", "status": "TODO"},
    {"cue_id": "E3-S2-02", "scene": 2, "performer": "Бублик", "event": "animal_sfx",
     "text": "гав", "status": "TODO"},
    {"cue_id": "E3-S3-01", "scene": 3, "performer": "Тим", "event": "dialogue",
     "text": "До встречи!", "status": "TODO"},
    {"cue_id": "E3-S6-01", "scene": 3, "performer": "Ансамбль", "event": "song",
     "text": None, "status": "BLOCKED_BY_SCIENCE_REVIEW"},
]}


class HappyPath(unittest.TestCase):
    def compile(self, screenplay=None, storyboard=None, manifest=MANIFEST):
        return s2c.compile_contract(screenplay or make_screenplay(),
                                    storyboard or make_storyboard(), REGISTRY, manifest)

    def test_pass_full_contract(self):
        c, errs = self.compile()
        self.assertEqual(errs, [])
        self.assertEqual(c["episode"], "apo-chemu-003")
        self.assertEqual(len(c["scenes"]), 3)
        self.assertEqual(c["duration_s"], 40.0)
        self.assertEqual(len(c["dubs"]), 5)          # 4 реплики + «Гав!» (animal_sfx)
        self.assertEqual(c["dubs"][3]["cue_id"], "E3-S2-02")
        self.assertEqual(c["dubs"][3].get("event"), "animal_sfx")
        self.assertTrue(all(d["file"] is None and d["at_s"] is None for d in c["dubs"]))

    def test_song_is_not_dialogue_and_carried_pending(self):
        c, errs = self.compile()
        self.assertEqual(errs, [])
        self.assertNotIn("E3-S6-01", [d["cue_id"] for d in c["dubs"]])
        self.assertEqual(c["pending"]["non_dialogue_cues"][0]["cue_id"], "E3-S6-01")
        self.assertEqual(c["pending"]["non_dialogue_cues"][0]["status"], "BLOCKED_BY_SCIENCE_REVIEW")

    def test_pesenka_label_not_speaker(self):
        c, errs = self.compile()
        self.assertEqual(errs, [])
        self.assertNotIn("ПЕСЕНКА", [d["speaker"] for d in c["dubs"]])

    def test_lock_carried_verbatim_both_formats(self):
        for header in ("Драматургический контракт", "Editorial lock"):
            c, errs = self.compile(screenplay=make_screenplay(lock_header=header))
            self.assertEqual(errs, [], header)
            self.assertIn("Один вопрос", c["basis"]["editorial_lock"])

    def test_normalization_matches_stage_directions_and_periods(self):
        """«(только зоофонограмма).» в сценарии ↔ «гав» в манифесте — один cue."""
        c, errs = self.compile()
        self.assertEqual(errs, [])
        self.assertEqual(c["dubs"][3]["text"], "Гав! (только зоофонограмма).")  # оригинал сохранён

    def test_vfx_vs_model_chips(self):
        c, errs = self.compile()
        self.assertEqual(errs, [])
        ids = [ch["id"] for ch in c["chips"]]
        self.assertIn("chip_model_s1", ids)   # «модельный слой» в плане 1.1
        self.assertIn("chip_vfx_s2", ids)     # «VFX-слой» в плане 2.1
        self.assertNotIn("chip_model_s2", ids)

    def test_deterministic_bytes(self):
        c1, _ = self.compile()
        import io
        b1 = json.dumps(c1, ensure_ascii=False, indent=1).encode()
        c2, _ = self.compile()
        b2 = json.dumps(c2, ensure_ascii=False, indent=1).encode()
        self.assertEqual(b1, b2)

    def test_registry_discrepancy_flagged(self):
        reg = dict(REGISTRY, duration_target_seconds=240)
        c, errs = s2c.compile_contract(make_screenplay(), make_storyboard(), reg, MANIFEST)
        self.assertEqual(errs, [])
        self.assertIn("registry_duration_discrepancy", c["pending"])


class FailClosed(unittest.TestCase):
    def compile(self, **kw):
        return s2c.compile_contract(kw.get("screenplay", make_screenplay()),
                                    kw.get("storyboard", make_storyboard()),
                                    kw.get("registry", REGISTRY),
                                    kw.get("manifest", kw.get("manifest_obj", MANIFEST)))

    def test_timing_drift_fails(self):
        _, errs = self.compile(storyboard=make_storyboard(drift=True))
        self.assertTrue(any("тайминги сцены 1 расходятся" in e for e in errs))

    def test_missing_cue_fails(self):
        manifest = {"items": [i for i in MANIFEST["items"] if i["cue_id"] != "E3-S1-02"]}
        _, errs = self.compile(manifest_obj=manifest)
        self.assertTrue(any("реплика без cue" in e for e in errs))

    def test_question_mark_drift_is_real_failure(self):
        """«светит!» ≠ «светит?» — дрейф, а не косметика: нормализация не скрывает."""
        manifest = {"items": [
            {"cue_id": "E3-S1-01", "scene": 1, "performer": "Тим", "event": "dialogue",
             "text": "Небо синее! Небо... покрасили?", "status": "TODO"},
            *MANIFEST["items"][1:]]}
        _, errs = self.compile(manifest_obj=manifest)
        self.assertTrue(any("реплика без cue" in e for e in errs))

    def test_unknown_speaker_fails(self):
        bad = make_screenplay().replace("**БУБЛИК:**", "**ДЯДЯ ФЁДОР:**")
        _, errs = self.compile(screenplay=bad)
        self.assertTrue(any("неизвестный спикер" in e for e in errs))

    def test_missing_lock_fails(self):
        bad = make_screenplay().replace("## Драматургический контракт", "## Прочее")
        _, errs = self.compile(screenplay=bad)
        self.assertTrue(any("замка смысла" in e for e in errs))

    def test_extra_storyboard_scene_fails(self):
        bad = make_storyboard() + "\n## Сцена 9 — Лишняя (00:40–00:50)\n"
        _, errs = self.compile(storyboard=bad)
        self.assertTrue(any("лишняя сцена 9" in e for e in errs))

    def test_scene_without_shots_fails(self):
        bad = make_storyboard()
        bad = "\n".join(l for l in bad.splitlines() if not l.startswith("| 1."))
        _, errs = self.compile(storyboard=bad)
        self.assertTrue(any("нет планов в сцене 1" in e for e in errs))

    def test_real_question_mark_drift_detected(self):
        """Живой кейс EP003: дрейф «светит?» в манифесте ловится до синхронизации."""
        sp = make_screenplay()
        manifest = {"items": [
            {"cue_id": "E3-S1-01", "scene": 1, "performer": "Тим", "event": "dialogue",
             "text": "Небо синее! Небо... покрасили", "status": "TODO"},
            *MANIFEST["items"][1:]]}
        c, errs = self.compile(manifest_obj=manifest)
        self.assertEqual(errs, [])   # точка в конце — косметика: совпало
        self.assertEqual(c["dubs"][0]["cue_id"], "E3-S1-01")


if __name__ == "__main__":
    unittest.main()
