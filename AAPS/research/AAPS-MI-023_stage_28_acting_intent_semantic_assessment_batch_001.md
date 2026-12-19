# AAPS-MI-023 — Семантическая оценка Stage 28: актёрское намерение и постановка действия

**Дата:** 2026-12-18  
**Статус:** FIRST-PASS ASSESSMENT / PROPOSAL ONLY / NOT IMPLEMENTED  
**Проверенная ветка на момент партии:** da550e49c398a0d69b965da1a961f62e55d537ef  
**Исходные позиции:** SRC-POS-0629..SRC-POS-0645, Stage 28, строки 747–763  
**Общий результат:** 153/1,585 source positions assessed; 1,432 remain unassessed.

## 1. Результат

Оценены все 17 позиций Stage 28: намерение, эмоциональное состояние, цель действия, последовательность движений, acting reference, key poses, характер движения, центр тяжести, взгляд, жесты, мимика, темп реакции, anticipation/delay, взаимодействие персонажей, контакт с реквизитом, Animation Brief и утверждение актёрской концепции.

- 17 assessment records: AAPS-SRC-ASSESS-0137..0153.
- Накопительный ledger: 153/1,585; 1,432 остаются без semantic assessment.
- Source registry не изменён; все исходные записи остаются UNASSESSED/UNASSIGNED.
- Оценки proposal-only; CAB/MBP не объявлены реализованными.

## 2. Сводка Stage 28

| Disposition | Count |
|---|---:|
| retain | 6 |
| transform | 7 |
| test | 3 |
| combine | 1 |

| Applicability | Count |
|---|---:|
| CORE | 14 |
| CONDITIONAL | 3 |

| Ownership/reuse state | Count |
|---|---:|
| PARTIAL | 12 |
| GAP_UNVERIFIED | 4 |
| EXISTING_OWNER | 1 |

## 3. Главное архитектурное решение: CAB и MBP, а не три параллельных brief-системы

В AAPS уже существуют два исследовательских направления:

- **ACT-020 / Character Acting Blueprint (CAB):** драматургическое намерение, objective, obstacle, thought, emotion, behavioral choice, reaction, rhythm, interaction и режиссёрская оценка.
- **MO-013 / Motion Blueprint (MBP):** action, start/key/end poses, trajectory, timing, phases, root/joint constraints, contacts, interaction targets, facial performance, gaze, hand gestures, continuity и validation.

Их границы нужно сохранить:
- CAB отвечает на вопрос, что персонаж хочет, почему и как выбирает действовать;
- MBP описывает, как действие проектируется и исполняется во времени;
- CA-019 исследует rig/deformation/IK-FK;
- FE-014 исследует facial performance, speech, gaze and visemes.

Исходный пункт «Animation Brief» не должен порождать третий конкурирующий контракт. Предлагается один связанный performance package: CAB и MBP с общими project/sequence/shot/character IDs и раздельным владением полями. Это архитектурное предложение, не утверждённая runtime-система.

## 4. Что уже есть и чего пока нет

GENESIS screenplay и character bible дают story context, характеры и действия. Animatic report подтверждает длительность, порядок сцен и review findings. Но он прямо описывает scratch/animatic track, а не continuous character acting.

AAPS ACT-020/MO-013/FE-014/CA-019 описывают исследовательские модели, но не доказывают, что CAB, MBP, gaze controls, gesture controls, contact solver или rigged character scene уже исполняются.

Не подтверждены production artifacts для:
- полноценного acting reference capture;
- scene-level intention/emotional-state track;
- gaze target and timing;
- gesture performance;
- per-character reaction timing;
- animated prop-contact continuity;
- полного body/facial acting pass.

## 5. Практический тест для пилота

Вместо отдельного универсального acting workflow проверить короткое действие с двумя персонажами и одним объектом:

1. CAB: намерение каждого персонажа, цель, препятствие, эмоциональный переход и ожидаемая реакция.
2. MBP: start/key/end poses, timing, trajectory, gaze, gesture and contact targets.
3. Исполнение: сначала blocking/body acting, затем facial performance и детали.
4. Проверка: читается ли намерение без диалога; сохраняются ли identity, gaze, timing, contact и object ownership; можно ли объяснить расхождения.
5. Сравнение альтернативных routes: ручной/rig-based и один иной подход, если он доступен и безопасен для проверки.

Это не означает, что физическая реалистичность обязательна. Поза, вес, anticipation и реакция должны обслуживать намерение и выбранный стиль.

## 6. Следующая партия

Следующий набор — Stage 29 key poses, SRC-POS-0646..0668 (23 позиции). Затем Stage 30 in-betweens, Stage 31 audio track analysis и Stage 32 relative character positioning. Эти группы вместе проверят временную непрерывность, звук, пространство и взаимодействие.

---
**Authority boundary:** this batch does not approve an acting concept, implement CAB/MBP, create a rig or authorize production execution.


## Progress addendum (2026-12-18)

Stage 29 key-pose/blocking positions SRC-POS-0646..0668 have now been assessed (23 records). The cumulative ledger is 176/1,585, with 1,409 remaining. Existing GENESIS storyboard/composition/silhouette/review ownership is reused; MO-013 MBP owns proposed key-pose/timing/spacing fields. The current animatic is not treated as a character blocking playblast. See [AAPS-MI-024](AAPS-MI-024_stage_29_key_pose_blocking_semantic_assessment_batch_001.md).
