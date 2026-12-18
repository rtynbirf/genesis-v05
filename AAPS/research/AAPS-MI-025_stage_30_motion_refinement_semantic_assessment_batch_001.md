# AAPS-MI-025 — Семантическая оценка Stage 30: in-between и motion refinement

**Дата:** 2026-12-18  
**Статус:** FIRST-PASS ASSESSMENT / PROPOSAL ONLY / NOT IMPLEMENTED  
**Проверенная ветка на момент партии:** 52416a01590dd27bea422be8c60bd9cde2d87b31  
**Исходные позиции:** SRC-POS-0669..SRC-POS-0705, Stage 30, строки 790–826  
**Общий результат:** 213/1,585 source positions assessed; 1,372 remain unassessed.

## 1. Результат

Оценены 37 позиций Stage 30: in-betweening, connecting motion, interpolation, curves, timing, spacing, 12 principles, body-part channels, walk/run/jump/fall/turn, gestures/reactions/emotional transitions, physical plausibility, character specificity, smoothness, mechanical motion and polish.

| Disposition | Count |
|---|---:|
| retain | 11 |
| transform | 19 |
| combine | 1 |
| test | 6 |

| Applicability | Count |
|---|---:|
| CORE | 19 |
| CONDITIONAL | 18 |

| Ownership/reuse state | Count |
|---|---:|
| PARTIAL | 31 |
| GAP_UNVERIFIED | 5 |
| EXISTING_OWNER | 1 |

## 2. Главный вывод

12 принципов анимации — не обязательный checklist и не универсальная последовательность. Squash/stretch, anticipation, follow-through, overlapping action, arcs, slow-in/slow-out, secondary action, exaggeration, staging and appeal are tools selected for a character, action, style and audience. Some may be deliberately omitted or contradicted.

Likewise, body, arms, legs, head, eyes, face, fingers, hair and attached elements are channels/capabilities within the selected rig or animation route, not separate AAPS subsystems.

## 3. Повторное использование и пробелы

- GENESIS owns character identity, visual style, staging and composition.
- AAPS MO-013 proposes motion generation/refinement/validation; CA-019 researches rig/deformation/IK; FE-014 facial performance; ACT-020 behavioral intent.
- GENESIS has still/keyframe animatic, scene timing and storyboard. These do not demonstrate in-between frames, interpolation curves, body-part controls or action cycles.
- No verified walk/run/jump/fall/turn cycles, finger rig, hair/cloth simulation, animated facial pass or blocking-to-polish runtime were found in the inspected tree.
- Physical believability is conditional on style and intent. Hovering, abstract or deliberately exaggerated characters need different constraints.
- Smoothness is not always correct; holds, sharp beats, deliberate mechanical movement and discontinuities can be authored choices.
- Polish is a revisable refinement state and may return to blocking or design; it is not an irreversible final phase.

## 4. Pilot implications

A useful proof should begin with one small action and compare at least two routes where feasible. It should test:
- in-between generation or hand-authored transitions;
- timing and spacing;
- body/face coordination;
- contact and weight where applicable;
- character-specific movement;
- readable staging and silhouette;
- temporal continuity without suppressing intentional holds or sharp timing.

Do not attempt to implement every principle or animate every body channel before the chosen scene demonstrates a need.

## 5. Следующая партия

Stage 31 — audio track analysis, SRC-POS-0706..SRC-POS-0726 (21 positions), followed by Stage 32 — relative character positioning, SRC-POS-0727..SRC-POS-0744 (18). These are required to test dialogue/voice timing and spatial interaction, not merely to complete a linear checklist.

---
**Authority boundary:** this batch does not implement motion refinement, approve an animation route or authorize production execution.
