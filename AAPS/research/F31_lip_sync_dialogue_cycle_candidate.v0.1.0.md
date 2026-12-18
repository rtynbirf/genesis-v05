# F31 — Lip Sync & Dialogue Engine

**Версия кандидата:** 0.1.0  
**Статус:** PROPOSED_CYCLE_CANDIDATE / NON_CANONICAL / NO_EXECUTION_AUTHORITY  
**Область:** AAPS · Main Production candidate  
**Основание:** предоставленная производственная спецификация F31; исследовательские досье FE-014, AU-015, ACT-020 и CA-019.  
**Важно:** реконструированный MCR не является каноническим; в нём F29 ещё PROPOSED, F30/F31 не зарегистрированы. Этот документ уточняет кандидат, но не утверждает цикл, не выдаёт production permissions и не меняет реестр.

## 1. Идентификация

| Поле | Значение |
|---|---|
| ID-кандидат | F31 |
| Название | Lip Sync & Dialogue Engine |
| Выход | Approved Lip Sync & Dialogue Package |
| Профиль | CORE / STANDARD / FULL — по применимости проекта |
| Автономность | Предложение: L2–L3 с обязательным human approval |
| Следующие потребители | F32, F33 и downstream image/continuity/QC systems — после сверки MCR |
| Владелец артефакта | GENESIS / конкретный production project; AAPS — orchestration candidate only |

## 2. Назначение и граница ответственности

Преобразовать утверждённое лицевое исполнение и диалоговые/аудиоданные в синхронизированную речевую анимацию: артикуляцию губ и челюсти, язык — если поддержан ригом, речевые переходы, паузы и невербальные вокализации.

F31 отвечает за:
- временную разметку речи и фонем;
- contextual phoneme-to-viseme mapping;
- коартикуляцию и артикуляционные переходы;
- jaw/lip/tongue motion в пределах доступного рига;
- синхронизацию с исходным аудио;
- дыхание, смех, вздохи и другие non-speech vocalizations, если они присутствуют в утверждённой дорожке;
- передачу confidence, provenance и validation evidence.

**Граница:** F31 добавляет артикуляционный слой поверх утверждённого facial performance. Он не переопределяет эмоциональное намерение, взгляд, базовую мимику, body animation, blocking, камеру, Character Identity или Style Identity. При конфликте артикуляции с выразительным исполнением F30/FЕ-014 — не затирать один слой другим, а сформировать варианты и эскалировать конфликт.

## 3. Входы

### Обязательные
| ID | Вход | Источник / владелец |
|---|---|---|
| IN-01 | Approved Facial Performance Package / facial animation | F30 candidate / FE-014 owner |
| IN-02 | Approved Body Animation / head-motion constraints | F29 candidate / MO-013 / CA-019 |
| IN-03 | Dialogue script with speaker IDs | approved screenplay / production |
| IN-04 | Source dialogue audio, unmodified | Audio production / AU-015 |
| IN-05 | Audio timebase, sample rate, frame rate, shot offsets | Audio/editing pipeline |
| IN-06 | Character Identity Package | I74 |
| IN-07 | Style Identity Package | I75 |
| IN-08 | Facial Rig Profile and supported controls | CA-019 / character rig owner |
| IN-09 | Visual Bible and shot manifest | C17 / production |
| IN-10 | Technical and delivery constraints | project pipeline |

### Дополнительные
- pronunciation lexicon, language and locale;
- approved phonetic transcription;
- speaker diarization/voice assignment where multiple speakers overlap;
- emotion/performance curve from FE-014 or director-approved brief;
- breaths, pauses, laughter, cries and other vocal event labels;
- prior approved dialogue shots for continuity.

## 4. Выходные артефакты

| ID | Артефакт | Назначение |
|---|---|---|
| OUT-01 | Lip Sync & Dialogue Package | Основной версионируемый пакет |
| OUT-02 | Phoneme/Word Alignment | Таймкоды слов и фонем с confidence |
| OUT-03 | Viseme Sequence | Контекстная последовательность визуальных форм |
| OUT-04 | Coarticulation Curves | Переходы, anticipation, hold, release |
| OUT-05 | Jaw/Lip/Tongue Curves | Каналы рига, которые реально поддерживаются |
| OUT-06 | Non-Speech Vocalization Events | Смех, вздохи, вдохи и прочие события |
| OUT-07 | Audio-to-Animation Sync Report | Измеренные расхождения и допуски |
| OUT-08 | Identity/Style Compliance Report | Сохранение формы и характера персонажа |
| OUT-09 | Continuity Report | Согласование между кадрами и шотами |
| OUT-10 | Technical Validation Report | Целостность кривых, таймбазы и экспорта |
| OUT-11 | Preview | Синхронный просмотр аудио и анимации |
| OUT-12 | Approval & Provenance Record | Версия, источники, reviewer, evidence |

## 5. Зависимости и reuse

F31 не создаёт собственные дубли следующих механизмов:
- **FE-014** — facial performance, эмоции, речь, взгляд, visemes и identity-aware facial quality;
- **AU-015** — аудиодорожки, диалоговая запись, временная структура и sound quality;
- **ACT-020** — поведенческое и драматургическое намерение персонажа;
- **CA-019** — facial rig interface, поддерживаемые деформации и rig diagnostics;
- **I74/I75** — идентичность и визуальный стиль.

F31 — кандидат на производственную orchestration/integration boundary между этими владельцами. Он не присваивает себе их функции и не копирует их внутренние модели.

## 6. Операции

1. Validate Inputs & Versions.
2. Verify Audio Integrity and Timebase.
3. Dialogue Segmentation and Speaker Assignment.
4. Language/Locale and Pronunciation Resolution.
5. Forced Alignment / Phoneme Timing.
6. Confidence and Ambiguity Assessment.
7. Phoneme-to-Viseme Mapping.
8. Contextual Coarticulation Planning.
9. Jaw/Lip/Tongue Curve Generation.
10. Blend with Approved Facial Performance.
11. Non-Speech Vocalization Alignment.
12. Continuity and Identity Validation.
13. Human Review and Correction.
14. Package, Version and Handoff.

## 7. Инструменты и технологические варианты

- DCC facial rigs: Blender, Maya, Unreal/Control Rig — по реальному rig contract.
- Audio waveform/spectrogram and sample-accurate timeline tools.
- ASR and forced-alignment systems for candidate transcripts and timestamps.
- Language-specific phoneme inventories and pronunciation dictionaries.
- FACS/viseme dictionaries as descriptive interfaces, not universal stylized output.
- Blendshape/shape-key and curve editors.
- Python pipeline adapters and deterministic export validators.

Ни один поставщик или генератор не становится обязательным. Для каждого кандидата проверяются доступность, лицензия, коммерческие права, языковое покрытие, reproducibility, privacy, latency и стоимость.

## 8. Алгоритм F31

1. **Audio truth lock:** сохранить исходную аудиодорожку неизменной; вычислить hash; все производные данные ссылаются на её точную версию.
2. **Timebase normalization:** использовать sample time как первичную шкалу; перевод в кадры делать через rational frame rate и shot offset. Не накапливать округление по каждому сегменту.
3. **Dialogue segmentation:** определить реплики, говорящих, overlap, паузы и границы шотов.
4. **Transcript reconciliation:** сравнить утверждённый текст, ASR hypothesis и ручные правки. ASR не переписывает сценарий автоматически.
5. **Phoneme alignment:** получить временные интервалы фонем; хранить confidence и альтернативы для неоднозначных участков.
6. **Viseme reduction:** сгруппировать фонемы в визуально различимые формы с учётом языка и конкретного рига. Не использовать правило «одна буква — одна форма рта».
7. **Coarticulation:** учитывать соседние звуки, anticipatory shaping, переходы, удержания и release; не создавать механическую последовательность дискретных открываний рта.
8. **Performance blending:** артикуляция накладывается на утверждённую эмоциональную кривую; быстрые артикуляционные изменения и более медленная эмоция управляются раздельно.
9. **Rig adaptation:** преобразовать нейтральные viseme/performance controls в поддерживаемые контроллеры конкретного рига через версионируемый adapter.
10. **Non-speech events:** отдельные события для смеха, вздоха, вдоха, плача и других вокализаций; не подменять их обычными viseme.
11. **Validation:** проверить синхронизацию, читаемость, деформацию, temporal stability, identity/style и continuity.
12. **Human correction:** неоднозначные или критические участки направлять аниматору/режиссёру; правки сохранять как provenance-linked overrides.
13. **Impact propagation:** изменение аудио пересчитывает только зависимые сегменты; изменение эмоции, рига или identity вызывает проверку соответствующих зависимостей.

## 9. Промпты

### 9.1 Master Lip Sync Prompt
```text
ROLE:
AAPS F31 candidate — Lip Sync & Dialogue.

INPUT:
Approved facial performance, body/head constraints, approved dialogue,
immutable source audio, language/locale, character identity, style identity,
facial rig profile and shot timebase.

TASK:
Create sample-accurate, rig-compatible dialogue articulation.

REQUIREMENTS:
- Preserve source audio and approved dialogue.
- Align phonemes and visemes contextually.
- Model coarticulation, pauses and non-speech vocalizations.
- Preserve the approved emotional performance.
- Use only controls supported by the rig profile.
- Preserve identity, style, head motion and continuity.
- Return confidence, alternatives and provenance.

OUTPUT:
Alignment, viseme sequence, animation curves, sync report,
technical report and review preview.

Never silently rewrite dialogue, audio, upstream performance or identity.
```

### 9.2 Validation Prompt
```text
Validate the dialogue animation against the exact source audio and timebase.

Check:
- sample/frame offset and accumulated drift;
- word/phoneme alignment;
- viseme readability and coarticulation;
- jaw/lip/tongue rig limits;
- overlap with approved facial emotion;
- non-speech vocal events;
- identity/style preservation;
- shot continuity and reproducibility.

Return exact timestamps, affected controls, confidence and evidence.
Do not collapse critical defects into one average score.
```

### 9.3 Recovery Prompt
```text
Classify each defect as:
audio integrity, transcript, speaker assignment, timebase,
phoneme alignment, viseme mapping, coarticulation, rig limitation,
facial-performance conflict, identity/style conflict or continuity.

Repair only locally authorized data.
Do not alter source audio or approved upstream performance.
Escalate ownership conflicts and revalidate impacted segments.
```

## 10. Приёмка

| Проверка | Условие |
|---|---|
| Source audio integrity | Exact hash and unchanged source |
| Timebase | Sample-accurate mapping; no cumulative drift |
| Dialogue/transcript | Approved text preserved; corrections traceable |
| Phoneme alignment | Confidence and manual correction path available |
| Viseme readability | Human review PASS |
| Coarticulation | No mechanical or popping transitions |
| Facial performance | Emotion and acting intent preserved |
| Rig integrity | No unsupported controls or invalid deformation |
| Identity/style | PASS |
| Non-speech events | Correctly aligned or explicitly N/A |
| Continuity | PASS across shot boundaries |
| Provenance | Complete |
| Human approval | Required before downstream Approved handoff |

Critical sync, identity, rig or source-integrity defects block approval regardless of aggregate score.

## 11. Условия запуска и повторного запуска

Запуск разрешён только при наличии approved dialogue, immutable audio, timebase, rig profile, identity/style references and upstream facial performance.

Повторный запуск:
- audio or transcript revision;
- speaker reassignment;
- changed timebase, edit or shot offset;
- facial performance or head-motion revision;
- rig/profile version change;
- identity/style revision;
- continuity defect.

Локальная правка должна сохранять связь с исходным аудиосегментом и повторно проверять все затронутые интервалы.

## 12. Эскалация

| Проблема | Владелец |
|---|---|
| Эмоциональное/лицевое исполнение | FE-014 / F30 owner |
| Body/head motion | MO-013 / F29 owner |
| Rig controls/deformation | CA-019 |
| Character identity | I74 |
| Style identity | I75 |
| Dialogue wording | Story/script owner |
| Audio recording/mix | AU-015 |
| Language/pronunciation | Language/editorial specialist |
| Timing/edit/shot offset | Editorial/animatic owner |
| Critical technical defect | Pipeline/quality owner |

## 13. Машина состояний

`REGISTERED → INPUT_VALIDATION → AUDIO_LOCK → DIALOGUE_SEGMENTATION → PHONEME_ALIGNMENT → VISEME_PLANNING → CURVE_GENERATION → PERFORMANCE_BLEND → VALIDATION → HUMAN_REVIEW → APPROVED → HANDOFF`

Дополнительные состояния: `BLOCKED`, `AMBIGUOUS_INPUT`, `REVISION_REQUIRED`, `RECOVERY`, `ESCALATED`, `REJECTED`.

## 14. Intelligence Loop

Собирать с provenance:
- ошибки aligner по языкам и типам произношения;
- типичные viseme/coarticulation failures;
- частоты конфликтов артикуляции и эмоционального исполнения;
- rig-specific limits;
- human correction patterns;
- latency, render cost and reproducibility;
- межшотовые continuity defects.

Обучение и улучшение алгоритмов не меняют автоматически утверждённые аудио, сценарий, identity, style или facial performance. Улучшения сначала проходят сравнительный тест на зафиксированном benchmark set.

## 15. Машинный контракт кандидата

```json
{
  "cycle_id": "F31",
  "name": "Lip Sync & Dialogue Engine",
  "version": "0.1.0",
  "status": "PROPOSED_CYCLE_CANDIDATE",
  "canonical": false,
  "execution_authority": false,
  "production_write_authority": false,
  "inputs": {
    "facial_performance_package_id": null,
    "body_animation_package_id": null,
    "dialogue_script_id": null,
    "source_audio_id": null,
    "source_audio_sha256": null,
    "language_locale": null,
    "timebase_id": null,
    "character_identity_version": null,
    "style_identity_version": null,
    "facial_rig_profile_id": null,
    "shot_manifest_id": null
  },
  "outputs": {
    "lip_sync_dialogue_package_id": null,
    "phoneme_alignment_id": null,
    "viseme_sequence_id": null,
    "coarticulation_curves_id": null,
    "jaw_lip_tongue_curves_id": null,
    "non_speech_events_id": null,
    "sync_validation_report_id": null,
    "identity_style_report_id": null,
    "continuity_report_id": null,
    "approval_record_id": null
  },
  "validation": {
    "audio_integrity": "NOT_CHECKED",
    "timebase_accuracy": "NOT_CHECKED",
    "phoneme_alignment": "NOT_CHECKED",
    "viseme_readability": "NOT_CHECKED",
    "coarticulation": "NOT_CHECKED",
    "facial_performance_preservation": "NOT_CHECKED",
    "rig_integrity": "NOT_CHECKED",
    "identity_style": "NOT_CHECKED",
    "continuity": "NOT_CHECKED"
  },
  "approval": {
    "status": "PENDING",
    "reviewer": null,
    "evidence_refs": []
  },
  "reuse_dependencies": ["FE-014", "AU-015", "ACT-020", "CA-019", "I74", "I75"],
  "change_management": {
    "impact_analysis_required": true,
    "source_audio_immutable": true,
    "upstream_changes_require_revalidation": true,
    "human_approval_required": true
  }
}
```

## 16. Архитектурные законы кандидата

1. Source audio is immutable and hash-bound.
2. Timebase is sample-accurate; frame conversion must not accumulate drift.
3. Phoneme is not letter; viseme is not phoneme.
4. Viseme mapping is language-, context- and rig-aware.
5. Coarticulation is mandatory for connected speech.
6. Emotional performance and articulation are separate but coordinated layers.
7. Non-speech vocalizations are first-class events.
8. Rig adapters are versioned and do not redefine identity.
9. Confidence and alternatives remain visible; ambiguous input is not silently guessed.
10. Critical sync/identity/rig defects cannot be averaged away.
11. Human performance approval is required.
12. F31 does not modify F28–F30 upstream artifacts.
13. A candidate specification does not grant execution or release authority.
14. Every output is versioned, provenance-linked and reproducible.

## Контрольная фиксация

F31 v0.1.0 — кандидатная спецификация подготовлена на основе исходного производственного пункта и исследований FE-014/AU-015/ACT-020/CA-019. Это не каноническая регистрация цикла.

**Следующий корректный шаг:** сверить F31 candidate с первичным Master Cycle Registry и контрактами владельцев, затем провести offline benchmark на одном персонаже и короткой многоязычной реплике. До этого не объявлять F31 registered, implemented или production-approved.
