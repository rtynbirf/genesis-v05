# AAPS-MI-024 — Семантическая оценка Stage 29: ключевые позы и blocking

**Дата:** 2026-12-18  
**Статус:** FIRST-PASS ASSESSMENT / PROPOSAL ONLY / NOT IMPLEMENTED  
**Проверенная ветка на момент партии:** 181ce37d972e1edde59cdfa852964212cca56f12  
**Исходные позиции:** SRC-POS-0646..SRC-POS-0668, Stage 29, строки 767–789  
**Общий результат:** 176/1,585 source positions assessed; 1,409 remain unassessed.

## 1. Результат

Оценены все 23 позиции Stage 29: основные key poses, временная расстановка, начало/кульминация/завершение действия, траектории, конечности, голова, взгляд, facial keys, timing, spacing, pauses, accents, blocking playblast, драматургическая и визуальная проверка, director review, корректировка и approval.

| Disposition | Count |
|---|---:|
| retain | 12 |
| transform | 6 |
| test | 5 |

| Applicability | Count |
|---|---:|
| CORE | 21 |
| CONDITIONAL | 2 |

| Ownership/reuse state | Count |
|---|---:|
| PARTIAL | 14 |
| GAP_UNVERIFIED | 5 |
| EXISTING_OWNER | 4 |

## 2. Существующее покрытие

GENESIS уже владеет:
- storyboard и shot composition;
- screenplay beats и dialogue;
- scene-level animatic timing;
- character silhouette/identity rules;
- visual composition and art direction;
- director review and human approval through G0–G7.

MO-013 предлагает MBP с start/key/end poses, trajectory, timing, phases, easing, root motion, joint constraints, contacts, facial performance, gaze and validation. CA-019 исследует rig/IK/deformation; FE-014 — facial keys and gaze; ACT-020 — intention and readability.

Но текущий animatic — это scratch track из карточек/изображений и звука. Он не является scene-based character blocking playblast. В проверенном production tree не подтверждены:
- rig/puppet с исполняемыми limb constraints;
- character-level keyframe tracks;
- animated spacing curves;
- gaze targets;
- facial key poses in motion;
- полноценный blocking playblast.

## 3. Архитектурные решения

1. Key poses, timing, spacing, pauses and accents — части одного route-specific MBP, а не отдельные подсистемы.
2. Start/peak/end — семантические beats, а не требование, чтобы кульминация была самой экстремальной физической позой.
3. Limb, head and gaze constraints связываются с identity and acting intent; не создаётся универсальный skeleton schema до выбора и теста route.
4. Existing GENESIS silhouette/composition checks повторно используются; добавляется проверка в движении, а не второй визуальный стандарт.
5. Dialogue timing, lip sync and emotional facial performance остаются различными, но связанными доказательствами.
6. Blocking approval принадлежит GENESIS human review; технический PASS и наличие файла не равны утверждению.

## 4. Следующий тест

После появления хотя бы одного rig/puppet и короткого действия сравнить:
- два варианта key-pose/blocking решения;
- timing и spacing;
- читаемость силуэта в целевом размере;
- gaze/attention;
- contact и continuity;
- драматургическую читаемость без диалога.

Только реальный playblast может подтвердить blocking. До этого можно готовить pose thumbnails и scene boards, но называть их полноценной анимацией нельзя.

## 5. Следующая партия

Stage 30 — in-between poses, SRC-POS-0669..SRC-POS-0705 (37 позиций). Затем Stage 31 audio track analysis и Stage 32 relative character positioning. Эти позиции проверят временную непрерывность, звук и пространственную механику взаимодействия.

---
**Authority boundary:** this batch does not implement a rig, create a blocking runtime, approve a playblast or authorize production execution.
