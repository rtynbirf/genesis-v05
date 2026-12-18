# F31 — Lip Sync & Dialogue Engine v1.0

**Статус:** `RECOVERED_DRAFT / NOT_REGISTERED / NOT_APPROVED`  
**Происхождение:** восстановленный проект спецификации из истории обсуждения; не оригинальный MCR и не подтверждённая историческая редакция F31.  
**Каноническая область:** `AAPS/` в `rtynbirf/genesis-v05`.  
**Роль:** production cycle specification; не новый runtime engine и не замена существующим механизмам.

> **Ограничение происхождения.** Идентификатор F31, название Lip Sync & Dialogue Engine, положение после F30 и часть границ ответственности прямо присутствуют в сохранённой истории. Полный исходный документ F31 и исходный MCR не обнаружены в проверенных материалах. Поэтому всё, что не подтверждено доступными источниками, помечено как проектное предложение. Статус нельзя повышать до ORIGINAL, REGISTERED или APPROVED без первоисточника и человеческой приёмки.

## 1. ID и идентификация

| Поле | Значение |
|---|---|
| Cycle ID | F31 |
| Name | Lip Sync & Dialogue Engine |
| Version | 1.0-draft |
| Category | Main Production |
| Type | Production cycle / orchestration contract |
| Priority | Critical for dialogue shots; conditional for non-speaking shots |
| Execution | Tool-assisted, deterministic timing where possible, human approval required |
| Primary output | Lip Sync & Dialogue Package |
| Downstream candidates | F32, F33, F36–F39, I67 — pending registry reconciliation |

## 2. Цель и граница ответственности

Преобразовать утверждённые аудио- и диалоговые материалы вместе с утверждённым facial performance в проверяемую синхронизацию речи: phoneme/viseme timing, jaw/lip articulation, non-speech vocal event alignment и evidence of identity/style/continuity compliance.

F31 отвечает за:
- временную привязку речи и вокализаций к кадрам;
- фонемную разметку и отображение фонем в доступный набор visemes конкретного рига;
- генерацию или настройку артикуляционных кривых губ и челюсти;
- устранение конфликтов артикуляции с уже утверждённой мимикой;
- проверку читаемости речи с учётом ракурса, окклюзии и размера лица в кадре;
- запись происхождения аудио, транскрипта, alignment и применённого mapping.

F31 **не** отвечает за:
- создание или переписывание диалога (сценарный владелец);
- запись, синтез, voice identity, sound design и финальный mix (аудио-производство / AU-015);
- общую эмоцию и актёрское facial performance (F30 / FE-014 — точная граница требует согласования);
- body animation, layout, camera, blocking и composition (F29/F28 и владельцы этих артефактов);
- Character Identity и Style Identity (I74/I75);
- изменение facial rig topology или blendshape library (E22–E25 / CA-019);
- финальный монтаж или финальный render.

**Главный принцип:** F31 добавляет артикуляцию речи поверх утверждённого исполнения и не изменяет upstream-артефакты молча. Если артикуляция требует изменения мимики, головы, камеры или рига, создаётся change request владельцу соответствующего артефакта.

## 3. Входные данные

### 3.1 Обязательные для speaking shot

| ID | Input | Владелец / источник | Gate |
|---|---|---|---|
| IN-01 | Approved Facial Animation Package + scene/timebase | F30 / facial performance owner | APPROVED |
| IN-02 | Approved Body Animation Package | F29 | APPROVED |
| IN-03 | Approved Layout Scene Package, shot/camera manifest | F28 / layout owner | APPROVED |
| IN-04 | Dialogue script with stable line IDs and speaker IDs | C14 / screenplay owner — mapping pending | APPROVED |
| IN-05 | Final or locked dialogue audio asset, sample rate, channels, duration, checksum | Audio production / AU-015 | LOCKED |
| IN-06 | Character Identity Package and version | I74 | APPROVED |
| IN-07 | Style Identity Package and version | I75 | APPROVED |
| IN-08 | Facial rig capability profile: viseme set, jaw/lip controls, limits | E22–E25 / CA-019 | APPROVED |
| IN-09 | Visual Bible / character model version | C17 — mapping pending | APPROVED |
| IN-10 | Technical production standards and frame/timebase | D20 — mapping pending | APPROVED |
| IN-11 | Shot manifest and continuity context | I59 — mapping pending | APPROVED |

### 3.2 Дополнительные

- phonetic dictionary, language and locale;
- pronunciation overrides approved by dialogue director;
- reference performance / actor video where permitted;
- existing viseme curves or reusable animation clips;
- shot-specific occlusion masks and face visibility metadata;
- non-speech vocal events (laugh, gasp, sigh, cry, breath) with stable event IDs;
- subtitle/caption timing, strictly as a separate output;
- prior approved line/shot continuity package.

Missing optional input is recorded as `NOT_PROVIDED`; it must not be fabricated. Missing mandatory input blocks the shot.

## 4. Выходные артефакты

1. `lip_sync_dialogue_package` — immutable package manifest and references.
2. `phoneme_viseme_timing` — line/event → phoneme → viseme timeline.
3. `jaw_lip_motion_curves` — rig-specific animation curves with coordinate/timebase metadata.
4. `non_speech_vocal_alignment` — event timing for breath, laugh, gasp and other approved vocalizations.
5. `dialogue_sync_validation` — measurable timing and structural checks.
6. `speech_mechanics_report` — articulation overlap, jaw range, coarticulation and readability findings.
7. `identity_style_compliance_report` — comparison against I74/I75 and reference version.
8. `continuity_report` — line/shot boundary and repeated-character consistency.
9. `technical_validation_report` — frame rate, sample rate, duration, channel, curve and file integrity.
10. `approval_record` — human decision, reviewer identity, evidence refs, timestamp and exact package hash.
11. `change_requests[]` — requests to upstream owners; never silent upstream edits.

Each artifact has an ID, version, source references, content hash, producer/tool version and validation status.

## 5. Зависимости и ownership

| Dependency | Use | Ownership boundary |
|---|---|---|
| F30 / FE-014 | approved facial performance and emotional timing | F31 does not replace facial acting |
| F29 / MO-013 / CA-019 | body/head motion and rig execution constraints | F31 does not retime body motion |
| F28 | layout, blocking, camera and shot bounds | F31 does not alter composition |
| AU-015 | dialogue audio, voice performance, vocal event and audio QC | F31 consumes locked audio; AU-015 owns audio |
| I74 / I75 | identity and style constraints | F31 validates, does not redefine |
| E22–E25 / CA-019 | facial rig control profile | F31 consumes rig interface; no topology edits |
| C14 / screenplay owner | stable dialogue lines and speaker mapping | F31 does not author story content |
| D20 / I59 / C17 | technical standard, shot manifest, visual bible | exact cycle mapping pending MCR |

Dependency names above are working mappings from the recovered draft; reconcile each against the original MCR before registration.

## 6. Основные операции

1. Validate mandatory input IDs, approvals, versions and hashes.
2. Confirm one authoritative audio asset per line/shot revision; reject ambiguous alternates.
3. Normalize audio metadata without altering the source asset.
4. Align transcript to audio; preserve confidence and uncertain spans.
5. Convert phoneme sequence to rig-supported visemes using a versioned language/rig mapping.
6. Generate coarticulated viseme timing and jaw/lip curves within rig limits.
7. Resolve timing at shot boundaries and across adjacent lines.
8. Align approved non-speech vocalizations separately from lexical speech.
9. Check camera visibility, occlusion and mouth readability.
10. Run identity, style, facial performance and continuity checks.
11. Produce review preview and evidence package.
12. Obtain human approval or return a revision/change request.
13. Freeze approved outputs by hash; publish downstream references only after approval.

No stage may silently replace locked audio, transcript, facial performance or upstream scene data.

## 7. Инструменты и adapters

F31 is an orchestration contract, not a mandated model implementation. Reuse existing capabilities where available:
- forced alignment / ASR for draft timing, never as unquestioned transcript truth;
- phoneme/G2P tooling with explicit language/locale;
- rig-specific viseme mapping and curve authoring tools;
- DCC animation APIs and deterministic curve export;
- audio inspection and waveform/spectrogram tooling;
- existing CI validators, artifact manifests and evidence ledger.

Every adapter must declare supported languages, phoneme inventory, timebase, rig profile, deterministic behavior, failure modes and version. Tool selection is an implementation decision after capability audit; this specification does not mandate a vendor or model.

## 8. Алгоритмы и интеллектуальная логика

### 8.1 Alignment
- Use transcript and locked audio as paired inputs.
- Forced alignment proposes word/phoneme boundaries; low-confidence regions go to human review.
- Preserve pauses and natural speech timing; do not force uniform syllable duration.
- Frame conversion uses explicit FPS and audio sample rate, with rational timebase where possible.

### 8.2 Phoneme → viseme
- Mapping is language- and rig-profile-specific.
- Many phonemes may share a viseme; viseme is a visual approximation, not a claim that phonemes are visually unique.
- Coarticulation blends adjacent targets; avoid hard per-phoneme snapping.
- Jaw opening and lip closure are coordinated but separately bounded.
- Tongue controls are optional and used only when the rig exposes validated controls.

### 8.3 Quality logic
- Timing metrics are diagnostics, not automatic approval.
- A low numerical alignment error cannot compensate for wrong words, wrong speaker, identity drift or visually unreadable articulation.
- Universal numeric thresholds are **not established** in this draft. Calibrate per language, rig, frame rate and shot scale using approved reference clips.
- A human reviewer must inspect difficult phonemes, fast speech, overlapping dialogue, profile shots, occlusion and non-speech events.

## 9. Промпты / operator instructions

### 9.1 Alignment instruction
"Align the approved transcript to the locked audio asset. Do not rewrite words, normalize speaker identity or invent missing speech. Return word and phoneme boundaries, confidence, uncertain spans and exact source hashes. Mark ambiguous regions for human review."

### 9.2 Viseme generation instruction
"Map the verified phoneme timeline to the declared rig viseme inventory and timebase. Preserve coarticulation and natural pauses. Do not change facial acting, head motion, camera, body animation or character identity. Return curves plus mapping version and validation diagnostics."

### 9.3 Review instruction
"Compare rendered mouth/jaw motion with the locked audio and approved facial performance. Check speaker, timing, closures, jaw limits, profile readability, occlusion, continuity and identity/style. Report PASS/FAIL/UNKNOWN per criterion with frame/time evidence. Do not approve on aggregate score alone."

## 10. Критерии приёмки

| Criterion | PASS condition | Failure disposition |
|---|---|---|
| Input provenance | all mandatory IDs, versions, hashes and approvals resolve | BLOCKED |
| Audio/transcript integrity | transcript is approved and aligned to the exact locked audio | REVISION_REQUIRED / BLOCKED |
| Speaker identity | speaker IDs map to approved character IDs | BLOCKED |
| Phoneme/viseme coverage | every required speech span has mapping or explicit reviewed exception | FAIL |
| Timing | no unexplained drift; shot-boundary alignment reviewed | FAIL / HUMAN_REVIEW |
| Articulation | closures, jaw motion and coarticulation are plausible for the rig | REVISION_REQUIRED |
| Facial performance | F30 acting is preserved; changes are separately requested | FAIL |
| Identity/style | I74/I75 checks pass against pinned versions | FAIL |
| Camera visibility | mouth visibility/occlusion is understood and reviewed | HUMAN_REVIEW |
| Continuity | adjacent shots and repeated lines do not jump unexpectedly | FAIL |
| Technical integrity | valid curves, timebase, references and checksums | FAIL |
| Approval | named authorized human reviewer approves exact package hash | PENDING until approval |

Package status is the lowest blocking status among mandatory checks. No aggregate score may promote FAIL/UNKNOWN to PASS.

## 11. Условия запуска

F31 may start only when:
- mandatory upstream packages are APPROVED and immutable by version/hash;
- audio and transcript refer to the same dialogue revision;
- speaker-to-character mapping is explicit;
- rig profile and viseme inventory are available;
- frame rate, sample rate and timebase are declared;
- the shot is in a state that permits dialogue sync.

F31 must block when audio is provisional, transcript is disputed, upstream facial performance is unapproved, speaker identity is unknown, or rig controls are unavailable.

## 12. Эскалация

| Problem | Owner |
|---|---|
| Wrong/missing dialogue or line IDs | C14 / screenplay owner |
| Audio quality, voice, pronunciation, edit | AU-015 / audio production |
| Facial acting or emotion conflict | F30 / FE-014 |
| Body/head motion conflict | F29 / MO-013 / CA-019 |
| Layout, camera, blocking or framing | F28 / layout owner |
| Character identity drift | I74 |
| Style drift | I75 |
| Missing/invalid jaw, lip or viseme controls | E22–E25 / CA-019 |
| Technical timebase/render issue | D20 / technical production owner |
| Shot continuity conflict | I67 / continuity owner — mapping pending |

Escalation creates a traceable request with source package, affected frames/timecodes, reason, proposed change and expected downstream rechecks.

## 13. Машина состояний

`REGISTERED → INPUT_VALIDATION → AUDIO_ALIGNMENT → PHONEME_MAPPING → LIP_ANIMATION → COORDINATION → VALIDATION → QUALITY_REVIEW → APPROVED → PRODUCTION_HANDOFF`

Additional states:
- `BLOCKED` — mandatory dependency missing or invalid;
- `REVISION_REQUIRED` — review found a correctable issue;
- `RECOVERY` — rebuild from pinned immutable inputs;
- `ESCALATED` — change request sent to upstream owner;
- `REJECTED` — package cannot be accepted in current revision.

Rules:
- No state skipping across mandatory gates.
- `APPROVED` requires human approval of exact package hash.
- Any upstream hash change invalidates affected downstream validation and returns package to `INPUT_VALIDATION`.
- `PRODUCTION_HANDOFF` emits references only; it does not publish or release a film.

## 14. Intelligence Loop

1. Observe: collect audio, transcript, shot, rig and upstream evidence.
2. Validate: confirm identity, provenance, timebase and approvals.
3. Align: derive word/phoneme timing with confidence.
4. Synthesize: produce viseme and jaw/lip curves.
5. Compare: inspect sync, articulation, facial acting and continuity.
6. Challenge: flag low-confidence and visually ambiguous spans.
7. Correct: revise F31-owned curves or escalate upstream changes.
8. Verify: rerun impacted validators against pinned inputs.
9. Review: human director/animator approves or rejects.
10. Learn: record calibrated mapping changes as versioned data, not silent global defaults.

## 15. Машинный контракт

Canonical machine-readable draft: `F31_LIP_SYNC_DIALOGUE_CONTRACT.v1.0-draft.json`.

Contract invariants:
- stable IDs for package, shot, line, speaker, audio, transcript and rig profile;
- all source versions and SHA-256 hashes pinned;
- output paths remain null until real artifacts exist;
- all validations default to `NOT_CHECKED`;
- approval defaults to `PENDING`;
- status is `DRAFT_NOT_REGISTERED`;
- dependencies remain explicitly marked `MAPPING_PENDING` until reconciled with MCR.

## 16. Архитектурные законы и контрольная фиксация

1. F31 never mutates F30, F29 or F28 artifacts.
2. F31 never redefines I74 Character Identity or I75 Style Identity.
3. F31 never edits dialogue meaning or replaces locked audio.
4. F31 consumes the rig interface; it does not redesign rig topology.
5. All outputs are versioned, hash-pinned and traceable to inputs.
6. Local edits trigger revalidation of all impacted outputs.
7. UNKNOWN remains UNKNOWN; confidence score is not approval.
8. No unapproved output is handed to F32 or any downstream consumer as APPROVED.
9. Reuse existing AAPS/GENESIS capabilities; no parallel orchestrator, quality engine or artifact registry is created by this specification.
10. The cycle is not registered in the canonical MCR by this draft.

**Контрольная фиксация:** F31 v1.0-draft — восстановленная проектная спецификация подготовлена.  
**Открытые блокеры:** оригинальный MCR/source, owner mapping, authoritative F28–F30 contracts, rig interface, thresholds calibration, human approval.  
**Вердикт:** `DRAFT / NOT_REGISTERED / NOT_APPROVED / NO_PRODUCTION_HANDOFF`.
