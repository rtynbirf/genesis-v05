# AAPS-MI-021 — Семантическая оценка Stage 2: исследование и подготовка evidence

**Дата:** 2026-12-18  
**Статус:** FIRST-PASS ASSESSMENT / PROPOSAL ONLY / NOT IMPLEMENTED  
**Проверенная ветка на момент партии:** f5a011498449d05ba81225eaca7c436ecccacda7  
**Исходные позиции:** SRC-POS-0031..SRC-POS-0050, Stage 2, строки 57–76  
**Общий результат:** 75/1,585 source positions assessed; 1,510 remain unassessed.

## 1. Результат

Оценены все 20 позиций Stage 2: от исследования темы и контекста до передачи проверенных материалов в творческую разработку.

- 20 уникальных assessment records: AAPS-SRC-ASSESS-0056..0075.
- 20/20 source IDs сопоставлены с исходными номерами, строками и Stage 2.
- Накопительный source-position ledger: 75/1,585; 1,510 остаются без semantic assessment.
- Исходный source registry не изменён и остаётся UNASSESSED/UNASSIGNED.
- Все оценки остаются NOT_IMPLEMENTED_BY_THIS_ASSESSMENT / ASSESSMENT_PROPOSAL_ONLY.

## 2. Сводка Stage 2

| Disposition | Count |
|---|---:|
| retain | 10 |
| transform | 7 |
| test | 3 |

| Applicability | Count |
|---|---:|
| CORE | 9 |
| CONDITIONAL | 8 |
| OPTIONAL | 3 |

| Ownership/reuse state | Count |
|---|---:|
| PARTIAL | 9 |
| EXISTING_OWNER | 6 |
| GAP_UNVERIFIED | 5 |

## 3. Существующее покрытие

### Уже существующие research/artifact owners

- GENESIS EP001–EP003 science cards и science-safety review содержат проектные факты, источники, оговорки и safety context.
- GENESIS VISUAL_BIBLE, VISUAL_CANON, IMAGE_INVENTORY и source-caption artifacts покрывают часть визуальных references.
- GENESIS MUSIC_PASSPORT, music manifest, MUSIC_SONG_SOUND_SYSTEM и audio cue sheets покрывают звуковые/музыкальные references.
- AAPS RI-011 описывает research intelligence; RI-017, MO-013, ACT-020, CA-019, FE-014, WM-012, WLD-023, VFX-018 и AU-015 содержат специализированные исследования по rendering, motion, acting, rigging, facial animation, world, compositing и audio.
- GENESIS G0/G1 и AAPS G01 дают project/research handoff context; это не доказывает наличие общего Research Package runtime.

Эти документы — research/specification/artifact evidence. Наличие исследования не означает, что соответствующая capability уже исполняется в production.

### Пробелы и условные функции

- Эмпирическое исследование аудитории не подтверждено; audience profile и screenplay assumptions не равны реальному audience study.
- Анализ аналогов/конкурентов/трендов должен отвечать на конкретный вопрос, а не превращаться в обязательное ранжирование или копирование чужих производственных моделей.
- Copyright и per-asset license clearance не подтверждены как полноценный workflow/ledger.
- Reference library должна связывать source attribution, rights, intended use и asset identity; простое наличие изображения/аудиофайла не означает разрешённое использование.
- Research Package и research-to-creative handoff пока не имеют единого межсистемного schema/validator. Нужен пакет ссылок на authoritative owner records, а не копирование файлов в новый реестр.

## 4. Решения по архитектуре

1. Исследование — capability, вызываемая по неопределённости, риску и решению, которое может изменить. Это не обязательная линейная фаза каждого проекта.
2. Исторический/научный/культурный контекст применяется по содержанию и риску.
3. Факты, спорные гипотезы, допущения и художественный вымысел должны быть различимы и иметь provenance.
4. Audience study, trend analysis и competitor research — условные эксперименты, а не универсальные gates.
5. Визуальные и звуковые references должны повторно использовать GENESIS inventory/bibles/manifests; rights metadata остаётся отдельной проверкой.
6. Исследования движения, acting, biomechanics и физических процессов могут направлять пилот, но должны проверяться реальным animated output.
7. Research-to-creative transfer должен быть двунаправленным: творческая разработка может возвращать вопросы, противоречия и новые гипотезы в исследование.

## 5. Следующий приоритет — доказательства для реальной анимационной сцены

Следующие source clusters напрямую связаны с пилотом персонажного взаимодействия:
- Stage 8 — character definition, SRC-POS-0171..0212 (42 позиции);
- Stage 28 — character intention, SRC-POS-0629..0645 (17);
- Stage 29 — key poses, SRC-POS-0646..0668 (23);
- Stage 30 — in-between poses, SRC-POS-0669..0705 (37);
- Stage 31 — audio track analysis, SRC-POS-0706..0726 (21);
- Stage 32 — relative character positioning, SRC-POS-0727..0744 (18).

Эти группы следует оценивать в связке с существующими ACT-020, MO-013, CA-019, FE-014, WLD-023 и GENESIS character/audio artifacts. Это исследовательский приоритет для реального пилота, а не обязательный production sequence.

---
**Authority boundary:** this batch assesses source items only. It does not create a mandatory research phase, grant rights, approve factual claims, alter GENESIS ownership or authorize production execution.


## Progress addendum (2026-12-18)

Stage 8 character identity/design positions SRC-POS-0171..0212 have now been assessed (42 records). The cumulative ledger is 117/1,585, with 1,468 remaining. The review found an unresolved GENESIS status conflict: CHARACTER_BIBLE and per-character metadata describe the model sheets as approved/canon, while MODEL_SHEETS_INDEX marks them PROPOSED. AAPS preserves this conflict for GENESIS owner resolution; it does not select or modify canon. See [AAPS-MI-022](AAPS-MI-022_stage_8_character_identity_semantic_assessment_batch_001.md).
