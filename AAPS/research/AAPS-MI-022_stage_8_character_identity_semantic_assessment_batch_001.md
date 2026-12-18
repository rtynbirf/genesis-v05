# AAPS-MI-022 — Семантическая оценка Stage 8: идентичность и дизайн персонажей

**Дата:** 2026-12-18  
**Статус:** FIRST-PASS ASSESSMENT / PROPOSAL ONLY / NOT IMPLEMENTED  
**Проверенная ветка на момент партии:** 7e0839f7e0bd2ed6a6a0a6749109e91e16b8fddf  
**Исходные позиции:** SRC-POS-0171..SRC-POS-0212, Stage 8, строки 217–258  
**Общий результат:** 117/1,585 source positions assessed; 1,468 remain unassessed.

## 1. Результат

Оценены все 42 позиции Stage 8: состав персонажей, биографии, мотивация, поведение, движение, визуальная идентичность, модельные листы, выражения, позы, жесты, отношения, проверка анимационной реализуемости и утверждение дизайна.

- 42 assessment records: AAPS-SRC-ASSESS-0076..0117.
- 42/42 source IDs сопоставлены с исходными номерами, строками и Stage 8.
- Накопительный ledger: 117/1,585; 1,468 остаются без semantic assessment.
- Source registry не изменён и остаётся UNASSESSED/UNASSIGNED.
- Все оценки proposal-only; реализация и production authority не заявлены.

## 2. Сводка Stage 8

| Disposition | Count |
|---|---:|
| retain | 21 |
| transform | 9 |
| combine | 2 |
| test | 9 |
| defer | 1 |

| Applicability | Count |
|---|---:|
| CORE | 27 |
| CONDITIONAL | 13 |
| OPTIONAL | 2 |

| Ownership/reuse state | Count |
|---|---:|
| EXISTING_OWNER | 15 |
| PARTIAL | 21 |
| GAP_UNVERIFIED | 6 |

## 3. Найденные GENESIS-возможности

В GENESIS уже существуют:
- CHARACTER_BIBLE с ролью, характером, визуальными якорями и правилами узнаваемости;
- per-character metadata для пяти персонажей;
- CHARACTER_MODEL_SHEETS_SPEC и MODEL_SHEETS_INDEX;
- VISUAL_BIBLE / VISUAL_CANON;
- CHARACTER_WARDROBE_SYSTEM и wardrobe bible/matrix;
- cast lineup и относительные масштабы;
- voice references, сценарий и проектные character relationships.

В AAPS уже существуют исследовательские направления ACT-020 (acting/behavior), MO-013 (motion), CA-019 (rigging/performance), FE-014 (facial animation) и NAR-022 (story/relationships). Это исследовательские модели и предложения, а не доказательство работающего character-animation runtime.

## 4. Существенное противоречие статуса канона

В проверенных GENESIS-артефактах обнаружены несовпадающие статусы:
- CHARACTER_BIBLE описывает visual canon как утверждённый;
- per-character metadata для Tim, Mira, Beep, Pixel и Bublik указывает approved;
- MODEL_SHEETS_INDEX одновременно маркирует пять model sheets как PROPOSED.

AAPS не выбирает, какой документ «правильный», и не меняет GENESIS canon. Позиции SRC-POS-0200 и SRC-POS-0212 сохраняют конфликт и откладывают решение до явной записи GENESIS owner decision с точными asset hashes. До этого нельзя считать статус всех model sheets однозначно подтверждённым.

Отдельно metadata указывает, что в v002 ещё ожидаются rear/back views, expression rows, action poses и mouth/phoneme sheets. Model-sheet spec содержит требования и примеры, но это не доказывает наличие завершённых production assets.

## 5. Практические пробелы для анимационного пилота

- Полный turnaround: front/three-quarter references не доказывают side/rear consistency.
- Expression sheets: в metadata ряда персонажей отмечены как pending.
- Pose/gesture sheets: отдельные завершённые артефакты не обнаружены.
- Mouth/phoneme shapes: отмечены как pending; требуются только персонажам с речью.
- Character lineup: есть утверждённые scale references, но зафиксирован Beep legs/hover drift.
- Proportion/recognition tests: статические листы не доказывают сохранение пропорций в движении.
- Animation feasibility: модельный лист и исследование rigging не доказывают работающий rig или полноценную анимацию. Текущий GENESIS video path собирает keyframes/stills; он не доказывает continuous character acting/contact.

## 6. Архитектурные решения

1. GENESIS остаётся владельцем character canon, character bible, metadata, model sheets и wardrobe.
2. AAPS связывает эти артефакты через identity package manifest, но не создаёт вторую character bible.
3. Identity anchors отделяются от scene state, outfit, accessories, props и performance choices.
4. Movement style, acting intention, key poses, trajectory, contacts, facial performance and gaze должны быть связаны одним route-specific Motion/Performance contract, а не разнесены по нескольким дублирующим подсистемам.
5. Static design approval, rig feasibility, expression readability and animated performance are different checks.
6. Два визуальных направления и конфликт статусов сохраняются до owner decision; никакого автоматического слияния.

## 7. Следующая партия

Следующая прямая связка для character-interaction pilot:
- Stage 28 — character intention, SRC-POS-0629..0645 (17 позиций);
- Stage 29 — key poses, SRC-POS-0646..0668 (23);
- Stage 30 — in-between poses, SRC-POS-0669..0705 (37);
- Stage 31 — audio track analysis, SRC-POS-0706..0726 (21);
- Stage 32 — relative character positioning, SRC-POS-0727..0744 (18).

Stage 28 сначала связывает мотивацию и поведение с конкретным действием сцены; 29–32 проверяют движение, время, звук, контакт и пространственное взаимодействие. Это приоритет исследования и пилота, не обязательная линейная производственная фаза.

---
**Authority boundary:** this batch does not approve character assets, alter GENESIS canon, create a rig, implement a Motion Blueprint or authorize production execution.


## Progress addendum (2026-12-18)

Stage 28 acting-intent positions SRC-POS-0629..0645 have now been assessed (17 records). The cumulative ledger is 153/1,585, with 1,432 remaining. The assessment separates ACT-020 CAB (dramatic/behavioral intent) from MO-013 MBP (motion design/execution), with CA-019 and FE-014 retaining their rig and facial-performance boundaries. The generic Animation Brief is treated as a linked package, not a third subsystem. See [AAPS-MI-023](AAPS-MI-023_stage_28_acting_intent_semantic_assessment_batch_001.md).
