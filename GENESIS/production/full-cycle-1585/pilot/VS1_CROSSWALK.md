# VS1 CROSSWALK — full-cycle pilot E01 <-> canonical apo-chemu

**Дата:** 2026-12-20 · **Автор:** INT (по полномочию владельца rtynbirf) · **Статус:** каноническая карта соответствия первого вертикального среза
**Закрывает требование JR-0032:** явный crosswalk full-cycle pilot E01 «Почему небо голубое?» vs canonical apo-chemu EP001 «Куда пропали углы?» / EP003 «Почему небо голубое?».

## 1. Карта соответствия

| Пилот full-cycle (pilot/) | Канонический источник (production/apo-chemu/) | Соответствие |
|---|---|---|
| E01 «Почему небо голубое?» (E01_RELEASE_PACKAGE.md, E01_EPISODE_530s.mp4, E01_Animatic_330s.mp4, E01_PoC_60s.mp4, E01_PRODUCTION_REPORT.md, Animatic_REPORT.md, PoC_REPORT.md) | **apo-chemu-003 «Почему небо голубое?»** (`production/apo-chemu/episodes/apo-chemu-003.json`, `scripts/episodes/`, reviews G4–G7) | ПОЛНОЕ: пилот Э01 — заводская реконструкция канонического EP003 (контент, тема, канон персонажей) |
| (нет пилота) | apo-chemu-001 «Куда пропали углы?» | ОТДЕЛЬНЫЙ канонический эпизод серии; НЕ является источником пилота Э01; используется как образец эпизодного уровня в примерах GEN-PROD-001 (episode brief) |
| (нет пилота) | apo-chemu-002 «Почему мыльный пузырь переливается цветами?» | Канонический эпизод серии; вне среза №1 |
| (нет пилота) | apo-chemu-004… (план сезона: 8 тем) | Вне среза №1 |

## 2. Классификация GEN-PROD-001 (тип произведения)

- Проект: `project_id=apo-chemu`, `entity_scope=SERIES`, `work_type=ANIMATED_SERIES` — серия, 8 тем сезона (AP-S1).
- Пилот Э01 = эпизод: `entity_scope=EPISODE`, `work_type=SERIES_EPISODE`, `series_id=apo-chemu`, `episode_id=apo-chemu-003` (канонический номер контента).
- Примеры в evidence используют `episode_id=apo-chemu-001` как sample эпизода — это пример схемы, а не привязка среза; каноническая привязка среза №1 — **apo-chemu-003**.

## 3. Точный scope Vertical Slice #1 (фиксация)

**Идея -> минимальный релизный пакет, канал YouTube, детская линейка «А ПОЧЕМУ?»:**

1. Канонический источник: apo-chemu-003 «Почему небо голубое?» (эпизод JSON, сценарий, раскадровка, science/safety карты, G4–G7 ревью).
2. Заводская цепочка среза: G05 outline -> G06 script -> breakdown -> visual (character-sheet canon, style-lock) -> animatic 330s -> PoC 60s -> episode 530s master -> release package.
3. Классификация формата (GEN-PROD-001): SERIES/EPISODE, DONE (ACCEPTED 2026-12-20, QA PASS).
4. Lesson-артефакт: `pilot/E01_LESSON_SLICE1.md` (Rule C satisfied).
5. Вне среза №1: EP001, EP002, EP004+, платформенные метрики, движок издания, WП02+ фронты (Operating Board v1.4 §2, §3).

## 4. Ссылки

- QUALITY_OVER_QUANTITY_PROTOCOL_v1.md §2 Rule B/C; VERTICAL_SLICE_ROADMAP_v1.md §3-4
- `pilot/E01_LESSON_SLICE1.md` (SHA-256 episode: cad54dd2f78f0956…)
- registry decisions JR-0001…JR-0033
