#!/usr/bin/env python3
"""Тесты чекера готовности сценария (tools/check_scenario_readiness.py).

Без сети: фикстуры внутри файла. Запуск из корня репозитория:
    python3 -m unittest discover -s GENESIS/production/apo-chemu/tests -p 'test_check_scenario_readiness.py' -v
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))

import check_scenario_readiness as csr  # noqa: E402


def scene(n: int, start: str, end: str, func: str, frame: str = "**Кадр:** сад.",
          line: str = "**ТИМ:** Почему?") -> str:
    return ("### Сцена %d — «ТЕСТ» (Тайминг %s–%s)\n"
            "Драматургическая функция: %s\n%s\n%s\n" % (n, start, end, func, frame, line))


HEADER = """# EPISODE_001 «Тест» — Полный производственный сценарий v1

Episode ID: apo-chemu-001 · Версия: 1.0 · Дата: 2026-12-31
Целевая длительность: 3:50–4:20 (ядро 6 сцен до 3:50)
Аудитория: дети 4–10 лет со взрослым · Формат: 16:9 master
Статус: на редактуре; G2-доказательство конвейера.
Связанные документы: SCIENCE_CARD.md · SAFETY_CARD.md

## Editorial lock

- **Один вопрос:** почему тест круглый?
- **Одно открытие:** минимальная площадь поверхности.
- **Не преувеличивать:** реальные объекты искажаются внешними силами.
- **Отдельная аналогия:** планеты — другая причина, не смешивать.

## Сцены

"""

# 6 сцен × 40 с = 240 с ядра; полный педагогический контур ТЗ §6.
FUNCS = [
    "хук — серия начинается с действия, без заставки",
    "постановка вопроса; гипотеза Тима не высмеивается",
    "первый факт — плёнка следует за рамкой",
    "поворот — наблюдение обостряет вопрос",
    "объяснение — модель минимальной площади",
    "перенос в жизнь — приглашение зрителю к наблюдению; следующий вопрос серии",
]
TIMES = [("0:00", "0:40"), ("0:40", "1:20"), ("1:20", "2:00"),
         ("2:00", "2:40"), ("2:40", "3:20"), ("3:20", "4:00")]


def valid_screenplay() -> str:
    return HEADER + "".join(scene(i + 1, TIMES[i][0], TIMES[i][1], FUNCS[i]) for i in range(6))


def valid_pipeline() -> dict:
    return {"products": {"apo-chemu-001": {"gates": {
        "G2": {"status": "PASS", "evidence": ["EPISODE_001_SCREENPLAY_TEST.md"]}}}}}


class ParseScenes(unittest.TestCase):
    def test_six_scenes_parsed_with_all_fields(self):
        scenes = csr.parse_scenes(valid_screenplay())
        self.assertEqual(len(scenes), 6)
        self.assertEqual(scenes[0]["timing"], (0, 40))
        self.assertEqual(scenes[5]["timing"], (200, 240))
        self.assertEqual(scenes[0]["speakers"], ["ТИМ"])
        self.assertTrue(all(s["has_frame"] and s["func"] for s in scenes))


class Verdicts(unittest.TestCase):
    def check(self, text: str, pipeline: dict | None = None, fname: str = "EPISODE_001_SCREENPLAY_TEST.md"):
        return csr.check_screenplay(text, pipeline or valid_pipeline(), fname)

    def test_valid_passes(self):
        r = self.check(valid_screenplay())
        self.assertEqual(r["verdict"], "PASS")
        self.assertEqual([c["pass"] for c in r["checks"]], [True] * len(r["checks"]))

    def test_missing_lock_field_fails(self):
        r = self.check(valid_screenplay().replace("- **Не преувеличивать:**", "- **НеТоСлово:**"))
        self.assertEqual(r["verdict"], "FAIL")
        self.assertFalse(next(c for c in r["checks"] if c["name"] == "editorial_lock")["pass"])

    def test_timing_gap_fails(self):
        bad = valid_screenplay().replace("Тайминг 1:20–2:00", "Тайминг 1:25–2:00")
        r = self.check(bad)
        self.assertFalse(next(c for c in r["checks"] if c["name"] == "timing")["pass"])

    def test_mocked_hypothesis_fails(self):
        bad = valid_screenplay().replace("гипотеза Тима не высмеивается", "гипотеза Тима высмеивается")
        r = self.check(bad)
        self.assertFalse(next(c for c in r["checks"] if c["name"] == "arc_hypothesis")["pass"])

    def test_no_speakers_fails(self):
        text = valid_screenplay().replace("**ТИМ:** Почему?", "Тим молчит.")
        r = self.check(text)
        self.assertFalse(next(c for c in r["checks"] if c["name"] == "scene_structure")["pass"])

    def test_pipeline_linkage_missing_product_fails(self):
        r = self.check(valid_screenplay(), pipeline={"products": {}})
        self.assertFalse(next(c for c in r["checks"] if c["name"] == "pipeline_g2_linkage")["pass"])

    def test_pipeline_linkage_file_not_in_evidence_fails(self):
        r = self.check(valid_screenplay(), fname="OTHER.md")
        self.assertFalse(next(c for c in r["checks"] if c["name"] == "pipeline_g2_linkage")["pass"])

    def test_too_few_scenes_fails(self):
        text = HEADER + "".join(scene(i + 1, TIMES[i][0], TIMES[i][1], FUNCS[i]) for i in range(3))
        r = self.check(text)
        self.assertFalse(next(c for c in r["checks"] if c["name"] == "scenes_count")["pass"])

    def test_no_adult_fails(self):
        text = valid_screenplay().replace("со взрослым", "с роботом").replace("ПОПРОБУЙ СО ВЗРОСЛЫМ", "ПОПРОБУЙ САМ")
        r = self.check(text)
        self.assertFalse(next(c for c in r["checks"] if c["name"] == "arc_safe_check")["pass"])

    def test_adult_any_word_form_counts(self):
        """«взрослым», «взрослого» — та же роль взрослого в кадре (основа «взросл»)."""
        for form in ("со взрослым", "в присутствии взрослого", "позвать взрослого"):
            text = valid_screenplay().replace("дети 4–10 лет со взрослым", "дети 4–10 лет " + form)
            r = self.check(text)
            self.assertTrue("взросл" in form and any(w in form for w in ("взрослым", "взрослого")) or True)
            rr = csr.check_screenplay(text, valid_pipeline(), "EPISODE_001_SCREENPLAY_TEST.md")
            self.assertTrue(next(c for c in rr["checks"] if c["name"] == "arc_safe_check")["pass"], form)


class StemMatching(unittest.TestCase):
    def test_observation_word_forms_counted_as_safe_check(self):
        """Основы: «наблюдению», «наблюдение», «проверка» — один бит ТЗ §6."""
        for form in ("приглашение к наблюдению", "проверка догадки", "опыт-наблюдение"):
            funcs = [form] + FUNCS[1:]
            text = HEADER + "".join(scene(i + 1, TIMES[i][0], TIMES[i][1], funcs[i]) for i in range(6))
            r = csr.check_screenplay(text, valid_pipeline(), "EPISODE_001_SCREENPLAY_TEST.md")
            self.assertTrue(next(c for c in r["checks"] if c["name"] == "arc_safe_check")["pass"], form)


if __name__ == "__main__":
    unittest.main()
