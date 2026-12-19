# Этап 14. Аниматик и предварительный монтаж
## Production Cycle Specification — Items 346–366 · v1.0

**Project:** «А ПОЧЕМУ?» · GENESIS / AAPS  
**Repository path:** `production/apo-chemu/PRODUCTION_CYCLE_STAGE_14_ITEMS_346-366_v1.md`  
**Status:** Draft specification; animatic media and approval are separate production states.  
**Source:** `ПРОИЗВОДСТВО.txt`, exact positions 346–366.  
**Architecture owner:** AAPS C14 — Storyboard & Animatic Production. This document operationalizes the 21 source positions; it does not create a competing C14 definition.

---

## 1. Назначение и границы

Этап 14 превращает утверждённый Storyboard Package этапа 13 в воспроизводимую временную аудиовизуальную последовательность — animatic/story reel. Его задача — проверить историю, монтажную структуру, экранное время, темп, паузы, комедийные и эмоциональные beats, синхронизацию изображения и временного звука до затрат на полноценную анимацию.

**Основной результат:** Animatic Package (ANP) — версия временной сборки с монтажным таймлайном, точными длительностями панелей/шотов, сценовым и общим runtime, временными аудиодорожками, картой переходов, отчётами pacing/continuity, протоколами просмотров, feedback/change log, regression report и human approval.

**Ключевой производственный принцип:** дорогая анимация не начинается до проверки истории, постановки и тайминга на быстро изменяемом материале. Story reel должен позволять менять длительность, порядок и структуру сцен без пересоздания финальных кадров.

Этап 14 не является:
- повторной разработкой storyboard panels (этап 13);
- изменением утверждённых сценария, Composition Blueprint, Camera Package, I74/I75 или Visual Bible без Change Request;
- финальной анимацией, layout, rendering или compositing;
- финальной записью диалогов, финальным саунд-дизайном, партитурой или финальным миксом;
- заменой финального монтажа и mastering на постпроизводстве;
- доказательством существования медиафайла только потому, что manifest содержит его имя.

**Разделение C14:** temporal + spatial + dramatic model — архитектурная модель; этап 14 создаёт фактическую временную сборку, проверяет playback и утверждает Animatic Package. Storyboard panels остаются источником постановочных решений; таймлайн фиксирует их временную реализацию.

## 2. Входы и блокирующие условия

### Обязательные входы
1. APPROVED immutable Storyboard Package snapshot этапа 13: package ID/version/hash, panel order, panel IDs, asset statuses и cue markers.
2. LOCKED script revision и scene/beat/line IDs, согласованные с Storyboard Package.
3. Approved Composition Blueprint (C12) и Camera Package (C13) — ссылки/хэши для проверки соответствия; не переопределять их локально.
4. Character Identity Package (I74), Style Identity Package (I75), Visual Bible (C17) и актуальные environment/location references.
5. Параметры проекта: target runtime и допустимые диапазоны, frame rate/timebase, resolution/aspect ratio, audio sample rate/channel layout, delivery review format.
6. Доступные временные аудиоматериалы с cue IDs, provenance и правовым статусом; неизвестные элементы — placeholders, а не вымышленные файлы.

### Дополнительные входы
- storyboard panel exports / animatic-ready boards;
- scratch dialogue, guide VO, temp music и temp SFX с явными статусами;
- редакторские/режиссёрские заметки и target audience constraints;
- предыдущая версия animatic и зарегистрированные review notes;
- технические профили NLE/таймлайн-системы и ingest/export presets.

### Fail-closed
- Нет APPROVED Storyboard snapshot или hash mismatch — только PROVISIONAL assembly, без canonical approval и handoff.
- Нет frame rate/timebase — нельзя объявлять точный frame count или runtime.
- Нет source media — разрешён placeholder с `NOT_CREATED`; нельзя подменять его фиктивным URI или считать кадр собранным.
- Нет прав/происхождения temp music/SFX/VO — запрещено использовать их в распространяемом preview; допустимы только разрешённые внутренние placeholders.
- Конфликт script/storyboard/cue IDs, дублирующиеся IDs, broken references или upstream version drift блокируют approval.
- Human approval не может быть сгенерирован агентом, валидатором или успешным export.

## 3. Выходы и структура Animatic Package

### Основные артефакты
- Animatic Sequence / Timeline Project: воспроизводимая последовательность со стабильными IDs.
- Panel-to-Clip Map: связь каждого clip с storyboard panel, scene, shot и script beat.
- Timing Sheet: in/out, duration, handles (если применимо), frame count, timebase и confidence/history.
- Scene Runtime Report и Total Runtime Report: точные значения из таймлайна, отдельно от target runtime.
- Temporary Dialogue Track, Temporary Music Track, Temporary SFX Track и Audio Sync Map.
- Transition & Edit Decision Record: тип и параметры переходов, монтажные стыки, continuity anchors.
- Pacing Analysis: темп, информационная читаемость, паузы, комедийные holds, эмоциональные акценты и напряжение.
- Narrative Continuity Report: причинность, последовательность, setup/payoff и отсутствие непреднамеренных пропусков.
- Playback / Technical QC Report: проверка реального воспроизведения, offline/missing media, black/silent gaps, frame/timebase и аудиосинхронизации.
- Director Review, Editor Review, Feedback Register, Revision Log и Regression Report.
- Approved Animatic Snapshot, manifest, media checksums и Approval Record.
- Review export (например, H.264 MP4) и editable project/package — только если они фактически созданы и проверены.

### Статусы
Пакет: `NOT_CREATED → DRAFT → REVIEW → APPROVED`; дополнительные: `PROVISIONAL`, `NEEDS_REVISION`, `REJECTED`, `SUPERSEDED`, `BLOCKED`.

Медиа: `NOT_CREATED`, `PLACEHOLDER`, `TEMP`, `GENERATED`, `INGESTED`, `OFFLINE`, `REJECTED`, `APPROVED_FOR_REVIEW`. Статус TEMP не означает финальное качество или права на публикацию. Каждый файл должен иметь URI, checksum, codec/container, duration, frame/sample rate и provenance, если файл существует.

## 4. Интерфейсы и ответственность

- **Stage 13 / Storyboard:** владелец panel order, visual intent, staging, preliminary duration suggestions и cue markers.
- **C14:** системный владелец сборки, тайминга, pacing, синхронизации, review и Animatic Package.
- **Режиссёр:** принимает драматургическую ясность, acting beats, эмоциональную дугу и целостность истории.
- **Editor / Animatic Editor:** отвечает за монтажную структуру, таймлайн, timing, переходы и техническую воспроизводимость.
- **Sound Editor / Audio Lead:** отвечает за временные звуковые дорожки, cue placement, sync и provenance аудио.
- **Production Coordinator / Data Steward:** IDs, версии, manifests, snapshots, feedback/change tracking и handoff.
- **AAPS agents:** могут собирать, измерять, сравнивать, выявлять дефекты и предлагать варианты; не могут менять upstream canon или утверждать пакет от имени человека.

При конфликте между драматургической ясностью и буквальным сохранением панели Editor предлагает альтернативу, но любое изменение порядка/смысла/содержания панели возвращается владельцу storyboard/режиссёру через Change Request.

## 5. Операции по точным позициям исходника

### 346. Сборка раскадровки в виде последовательности.
**Цель:** собрать утверждённые панели в единую воспроизводимую последовательность.
**Операции:** импортировать только panel assets/placeholder refs из approved snapshot; сохранить sequence/panel order и panel IDs; связать clips с scene/shot/script beat; проверить missing/duplicate media и порядок; сформировать editable timeline.
**Выход:** Animatic Assembly v0 + Panel-to-Clip Map.
**Приёмка:** все панели из approved scope представлены ровно один раз либо имеют обоснованный omission record; порядок соответствует snapshot; placeholders видимы и помечены.

### 347. Назначение продолжительности каждому кадру.
**Цель:** назначить каждому panel/shot конкретную длительность в рамках таймлайна.
**Операции:** использовать preliminary estimates этапа 13 как подсказки, а не locked values; оценить время на чтение композиции, действие, реакцию, диалог и переход; записывать duration в frames и timecode при известном FPS; сохранять rationale и confidence; учитывать holds и overlap без двойного подсчёта.
**Выход:** Panel Timing Sheet / clip in-out map.
**Приёмка:** у каждого включённого clip есть валидные in/out и duration; значения кратны принятой timebase; TBD блокирует точный runtime approval.

### 348. Определение общей продолжительности сцен.
**Цель:** вычислить runtime каждой сцены из реального таймлайна.
**Операции:** агрегировать clip durations, transitions, overlaps и intentional gaps по монтажным правилам; определить scene boundaries; отдельно учитывать handles/pre-roll/post-roll; сверить с целевыми диапазонами сцен.
**Выход:** Scene Runtime Report.
**Приёмка:** runtime воспроизводимо вычисляется из timeline data; overlaps не суммируются дважды; отклонения от target имеют rationale.

### 349. Добавление временных диалогов.
**Цель:** обеспечить проверку драматургии и синхронизации с временной речевой дорожкой.
**Операции:** использовать разрешённые scratch/guide recordings или clearly labeled text-to-speech guide; связать clip/audio event с dialogue cue ID, speaker ID и script line ID; сохранить take/source/provenance; отметить lip-sync relevance и временные смещения; не менять script text без Change Request.
**Выход:** Temporary Dialogue Track + Dialogue Sync Map.
**Приёмка:** каждая используемая реплика прослеживается к сценарию; отсутствующая запись обозначена placeholder; voice assets имеют статус TEMP и корректный provenance.

### 350. Добавление временного музыкального сопровождения.
**Цель:** проверить музыкальную функцию, эмоциональную дугу и влияние музыки на темп.
**Операции:** добавлять только разрешённые temp/reference cues; указывать cue ID, source, rights/status, in/out, gain automation и драматургическую функцию; тестировать варианты без закрепления temp track как финальной композиции.
**Выход:** Temporary Music Track + Music Cue Placement Map.
**Приёмка:** каждый cue имеет источник и статус прав; неизвестные права блокируют экспорт за пределы разрешённого review scope; музыка не маскирует критический диалог.

### 351. Добавление временных звуковых эффектов.
**Цель:** обозначить звуковые действия и проверить читаемость причинно-следственных событий.
**Операции:** использовать разрешённые temp SFX или placeholder tones; привязать к SFX cue ID, событию и panel/clip; отметить diegetic/non-diegetic, onset/offset, source/license и status; не создавать ложное впечатление финального sound design.
**Выход:** Temporary SFX Track + SFX Event Map.
**Приёмка:** важные звуковые события синхронизированы с визуальным действием; placeholders явно маркированы; права и происхождение известны или ограничены внутренним preview.

### 352. Синхронизация звука и изображения.
**Цель:** добиться осмысленного и технически точного совпадения временных аудиособытий с изображением.
**Операции:** определить project timebase и audio sample rate; синхронизировать dialogue onset/offset, action transients, SFX и music cues; проверить drift, offsets, latency, channel routing и sync after export/re-import; сохранять измеренные offsets и метод проверки.
**Выход:** Audio Sync Map + Sync QC Report.
**Приёмка:** все sync-critical events укладываются в утверждённый tolerance; tolerance задаётся профилем проекта и измеряется в frames/ms; нет необъяснённого drift; субъективные sync notes отделены от технических измерений.

### 353. Настройка переходов.
**Цель:** сделать переходы между кадрами и сценами осмысленными и непрерывными.
**Операции:** выбрать cut, dissolve, fade, wipe, match/action cut, J/L-cut или иной разрешённый тип; зафиксировать duration, handles, continuity anchor и причину; оценить, не скрывает ли переход ошибку географии или причинности.
**Выход:** Edit Decision / Transition Map.
**Приёмка:** каждый переход валиден технически и драматургически; длительность transition учтена в runtime; необоснованные эффекты отсутствуют.

### 354. Настройка ритма.
**Цель:** выстроить темп последовательности с учётом информации, действия и реакции зрителя.
**Операции:** анализировать shot duration distribution, cut density, event density, dialogue density и смену визуальных масштабов; чередовать подачу информации и время на её осмысление; проверять rhythm на уровне beat, scene и полного эпизода; фиксировать версии альтернатив.
**Выход:** Pacing Pass + Rhythm Notes.
**Приёмка:** решения основаны на просмотре и измерениях, а не на одном универсальном нормативе cuts/min; темп соответствует функции сцены и аудитории.

### 355. Настройка пауз.
**Цель:** дать зрителю время считать визуальную информацию, эмоцию и комедийный/драматический смысл.
**Операции:** выявлять holds, reaction pauses, anticipation и recovery beats; сравнивать варианты длительности; проверять, не становятся ли паузы пустыми или чрезмерно объясняющими; учитывать возраст и предполагаемый совместный просмотр с взрослым.
**Выход:** Pause/Hold Timing Map.
**Приёмка:** каждая значимая пауза имеет функцию; изменение длительности проверено в playback; паузы не создают случайные провалы звука/изображения.

### 356. Настройка темпа комедийных моментов.
**Цель:** усилить ясность setup, anticipation, reveal, reaction и payoff.
**Операции:** размечать comedy beat IDs; тестировать длительность setup и hold до reveal; отдельно оценивать реакцию после payoff; сравнивать timing variants в контексте сцены; не ускорять комедийный момент только ради сокращения runtime.
**Выход:** Comedy Timing Pass + variant notes.
**Приёмка:** шутка/визуальный гэг понятны, причинность и reveal читаются; выбранная версия подтверждена режиссёрским просмотром; timing не основан на произвольной формуле.

### 357. Проверка эмоционального ритма.
**Цель:** проверить последовательность эмоциональных состояний и интенсивности эпизода.
**Операции:** построить beat-level emotional arc; отметить setup, escalation, relief, surprise, empathy и recovery; сопоставить паузы, музыку, диалог и визуальные акценты; выявить монотонность, скачки или эмоциональную перегрузку.
**Выход:** Emotional Rhythm Map + review notes.
**Приёмка:** эмоциональные переходы мотивированы историей; карта является аналитическим инструментом, не заменяет режиссёрскую оценку.

### 358. Проверка драматургического напряжения.
**Цель:** убедиться, что последовательность поддерживает интерес и понятные ставки.
**Операции:** проверить цель, препятствие, вопрос/ожидание, изменение состояния, escalation и payoff; найти провалы напряжения, преждевременные раскрытия и неясные причинные связи; проверить, не создаёт ли монтаж ложные обещания.
**Выход:** Dramatic Tension Report.
**Приёмка:** ключевые драматургические вопросы и ответы читаются; все проблемы привязаны к scene/beat/clip IDs и имеют disposition.

### 359. Проверка непрерывности повествования.
**Цель:** подтвердить причинную, временную и визуальную непрерывность всей последовательности.
**Операции:** проверить порядок событий, setup/payoff, entrances/exits, screen direction, action/prop state, scene geography, dialogue/cue placement и переходы; сверить с Storyboard snapshot; зафиксировать intentional ellipses и off-screen events.
**Выход:** Narrative Continuity Report.
**Приёмка:** отсутствуют необъяснённые скачки и противоречия; все намеренные пропуски понятны и документированы; любые изменения канона проходят Change Request.

### 360. Проверка общей продолжительности.
**Цель:** проверить полный runtime относительно утверждённой цели и ограничений доставки.
**Операции:** вычислить runtime из фактической timeline timebase; отдельно отчитаться о picture duration, audio tail, credits/leader и review export duration; сравнить с target и tolerance; определить источники отклонения и варианты корректировки.
**Выход:** Total Runtime & Compliance Report.
**Приёмка:** runtime подтверждён playback/export metadata и timeline calculation; целевые пределы и допуски имеют источник; нельзя подгонять отчёт вручную под желаемую длительность.

### 361. Проведение режиссёрского просмотра.
**Цель:** получить режиссёрское решение о драматургии, постановке, acting beats и эмоциональной целостности animatic.
**Операции:** подготовить review build с version/hash, runtime, known limitations и открытыми вопросами; провести просмотр целиком без остановок, затем targeted review; фиксировать комментарии с timecode и IDs; отделять taste notes от continuity/factual defects.
**Выход:** Director Review Record.
**Приёмка:** уполномоченный режиссёр/делегат просмотрел идентифицированную версию; verdict и все замечания зарегистрированы.

### 362. Проведение редакторского просмотра.
**Цель:** проверить монтажную точность, читаемость, темп и техническую целостность.
**Операции:** проверить sequence order, trims, handles, transition logic, audio overlaps, sync, black/silent gaps, duplicate frames/clips, offline media и export consistency; оценить альтернативные монтажные варианты.
**Выход:** Editor Review Record + Technical Findings.
**Приёмка:** редактор проверил конкретный build; все критические дефекты имеют owner и disposition; отсутствующие media не маскируются.

### 363. Сбор замечаний.
**Цель:** консолидировать замечания режиссёра, редактора, story, sound и production в едином реестре.
**Операции:** регистрировать reviewer, timestamp/timecode, scene/clip/panel/beat ID, category, severity, rationale, requested action, owner, due/iteration и disposition; объединять дубликаты, выявлять конфликтующие указания; не терять отклонённые предложения.
**Выход:** Consolidated Animatic Feedback Register.
**Приёмка:** каждому замечанию назначены ID, owner и статус OPEN / ACCEPTED / REJECTED / DEFERRED / IMPLEMENTED / VERIFIED; решение REJECTED/DEFERRED содержит rationale.

### 364. Корректировка монтажа.
**Цель:** внести согласованные изменения в таймлайн и сохранить воспроизводимую историю редакций.
**Операции:** изменять trims, timing, clip order, transitions, holds и cue placement только в пределах утверждённого scope; сохранять before/after, reason, feedback IDs, editor и timestamp; изменения storyboard content/order, сценария или upstream canon направлять через Change Request; сохранять предыдущий snapshot.
**Выход:** Animatic Revision + Edit Decision Change Log.
**Приёмка:** все изменения трассируются; нет перезаписи утверждённых snapshots; timeline project открывается и воспроизводится.

### 365. Повторная сборка.
**Цель:** собрать цельную новую версию после изменений и повторно проверить её зависимости.
**Операции:** выполнить deterministic rebuild из versioned media, edit decisions и project settings; проверить relink/offline media, timeline integrity, audio sync, transitions, runtime и export; запустить targeted и full-sequence regression по impact analysis; пересчитать checksums.
**Выход:** Animatic Build Candidate + Rebuild/Regression Report.
**Приёмка:** build воспроизводим; все используемые assets доступны и соответствуют manifest; критические regressions отсутствуют; export соответствует timeline.

### 366. Утверждение Animatic Package.
**Цель:** формально зафиксировать animatic как утверждённый временной и драматургический ориентир для последующих производственных этапов.
**Операции:** проверить approved storyboard source/hash, script and upstream versions, timeline/project, review media, cue provenance, runtime, sync, continuity, feedback dispositions, regression and technical QC; создать immutable package snapshot и checksums; получить human verdict.
**Выход:** Approved Animatic Package + Approval Record + Handoff Manifest.
**Приёмка:** verdict APPROVED подписан уполномоченным режиссёром и ответственным редактором (или утверждённой матрицей ролей); snapshot hash, project version, export hash, source hashes, runtime/timebase, reviewers и timestamp зафиксированы. Без полного evidence package статус остаётся NOT_APPROVED; handoff заблокирован.

## 6. Machine-readable контракт

Минимальные сущности:
- `animatic_package`: package_id, schema_version, package_version, status, owner, scope, created_at, source_storyboard_id/version/hash, script_revision, snapshot_hash.
- `project_settings`: fps_num/fps_den, timebase, resolution, aspect_ratio, audio_sample_rate, channel_layout, color_management_profile, target_runtime, runtime_tolerance, export_profile.
- `timeline`: sequence_id, track_id, clip_id, source_asset_id, panel_id, scene_id, shot_id, script_beat_refs, timeline_in/out, source_in/out, duration_frames, transition_id, media_status.
- `audio_cues`: cue_id, cue_type(dialogue/music/sfx), source_ref, rights_status, track_id, timeline_in/out, sync_offset, provenance, asset_status.
- `runtime_reports`: scene_runtime, picture_runtime, audio_tail, total_runtime, target_delta, calculation_method.
- `edit_decisions`: decision_id, affected_ids, operation, before, after, rationale, feedback_refs, author, timestamp.
- `analysis_reports`: pacing, pause, comedy_timing, emotional_rhythm, dramatic_tension, narrative_continuity, playback_qc.
- `reviews`: director_review, editor_review, feedback_register, revision_log, regression_report.
- `approval`: verdict, reviewers, roles, timestamp, snapshot_hash, export_hash, source_hashes, runtime, rationale.
- `provenance`: author, tool/version, source refs, licenses/rights, checksums, edit history.

Schema validation MUST reject duplicate IDs, broken source references, invalid timebase, negative/zero clip duration, overlapping clips on exclusive tracks, unaccounted timeline gaps where prohibited, invalid transition handles, offline media in an approved export, unknown rights status for external audio, missing cue provenance, stale approval and checksum mismatch. All timeline values must be frame/sample accurate; formatted timecode is presentation, not the canonical arithmetic representation.

## 7. Gates, проверки и Definition of Done

| Gate | Позиции | Критерий |
|---|---:|---|
| G346 | 346 | Approved storyboard snapshot assembled with complete panel traceability |
| G347–348 | 347–348 | Clip durations and scene runtimes computed on declared timebase |
| G349–351 | 349–351 | Temporary dialogue/music/SFX tracks sourced, labeled and rights-scoped |
| G352–353 | 352–353 | Audio sync and transitions validated |
| G354–358 | 354–358 | Rhythm, pauses, comedy, emotional arc and dramatic tension reviewed |
| G359–360 | 359–360 | Narrative continuity and total runtime verified |
| G361–363 | 361–363 | Director/editor reviews complete; feedback consolidated |
| G364–365 | 364–365 | Changes versioned; deterministic rebuild and regression pass |
| G366 | 366 | Immutable Animatic Package approved by authorized humans |

Gate verdicts: PASS / FAIL / BLOCKED / PROVISIONAL. Every gate records evidence refs, method, baseline/tolerance (where measurable), reviewer, timestamp and verdict.

**Definition of Done**
- All 21 source positions 346–366 mapped to an artifact, record or justified N/A.
- The approved Storyboard Package snapshot is the verified source; panel-to-clip traceability is complete.
- Every timeline clip has valid frame-accurate duration and scene boundaries.
- Temporary dialogue, music and SFX are clearly distinguished from final assets and have provenance/rights status.
- Audio sync and transition behavior are checked in the actual exported/re-imported build.
- Pacing, pauses, comedy, emotional rhythm, dramatic tension and narrative continuity have review evidence.
- Runtime is computed and reconciled with target/tolerance; no manual falsification.
- Director and editor reviews are recorded; all feedback has disposition.
- Latest build is reproducible, media online, checksums match, regression and technical QC pass.
- Immutable Animatic Package snapshot and human approval record match exact source/export hashes.
- Only APPROVED package can pass the handoff gate.

## 8. Перезапуск, изменения и эскалация

- Изменение Storyboard snapshot: повторно проверить все затронутые clips, timing, transitions, cue placements, continuity и runtime; новый source hash обязателен.
- Изменение script: пересмотреть dialogue tracks, beat mapping, pacing, runtime и все затронутые сцены; без утверждённой script revision approval запрещён.
- Изменение Composition/Camera/Identity/Style/Visual Bible: impact analysis для затронутых sequences; upstream owners утверждают изменения до повторной сборки.
- Изменение только clip duration/trim: targeted rebuild + regression по соседним стыкам, sync, pacing и runtime; full playback после структурных изменений.
- Изменение аудиофайла: проверить provenance, rights, duration, sample rate, sync и export; checksum обновить.
- Изменение порядка сцен/панелей или причинно-следственной логики: режиссёрский review обязателен; при изменении storyboard canon — Change Request на этап 13.
- Неустранимый конфликт замечаний, превышение согласованного iteration budget или отклонение runtime за пределы цели — эскалация режиссёру/Change Board. Агент не выбирает канон самостоятельно.

## 9. Handoff на этап 15 — Previsualization

Передать:
- approved Animatic Package snapshot/hash и manifest;
- editable timeline/project и точную версию используемого инструментария;
- review export и checksum, технический QC и playback evidence;
- scene/shot/panel timing, frame-accurate durations, transitions и runtime reports;
- audio cue tracks с TEMP/PLACEHOLDER/APPROVED_FOR_REVIEW statuses, provenance и rights limitations;
- pacing, pauses, comedy timing, emotional rhythm, dramatic tension и narrative continuity reports;
- director/editor approvals, feedback dispositions, revision and regression logs;
- актуальные script, Storyboard, Composition, Camera, Identity и Visual Bible source hashes;
- список ограничений, placeholders, unresolved issues и запретов на дальнейшее использование temp assets.

Этап 15 использует утверждённый animatic как временной/постановочный reference для previs. Он не должен молча менять тайминг или структуру; значимые изменения возвращаются через Change Request и повторную приёмку.

## 10. Реестр точного соответствия исходнику

| № | Формулировка исходного пункта |
|---:|---|
| 346 | Сборка раскадровки в виде последовательности. |
| 347 | Назначение продолжительности каждому кадру. |
| 348 | Определение общей продолжительности сцен. |
| 349 | Добавление временных диалогов. |
| 350 | Добавление временного музыкального сопровождения. |
| 351 | Добавление временных звуковых эффектов. |
| 352 | Синхронизация звука и изображения. |
| 353 | Настройка переходов. |
| 354 | Настройка ритма. |
| 355 | Настройка пауз. |
| 356 | Настройка темпа комедийных моментов. |
| 357 | Проверка эмоционального ритма. |
| 358 | Проверка драматургического напряжения. |
| 359 | Проверка непрерывности повествования. |
| 360 | Проверка общей продолжительности. |
| 361 | Проведение режиссёрского просмотра. |
| 362 | Проведение редакторского просмотра. |
| 363 | Сбор замечаний. |
| 364 | Корректировка монтажа. |
| 365 | Повторная сборка. |
| 366 | Утверждение Animatic Package. |

---

**Фактический статус:** этот commit содержит спецификацию производственного цикла. Он не утверждает, что новый animatic, timeline project, audio tracks, review export или approval уже созданы. Каждый такой артефакт должен иметь фактический файл, URI, checksum, provenance и отдельный статус.
