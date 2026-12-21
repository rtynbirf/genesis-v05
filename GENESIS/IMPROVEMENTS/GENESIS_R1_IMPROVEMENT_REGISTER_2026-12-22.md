# GENESIS R1 — реестр доработок и фактического состояния

**Цель:** ONE INTENT → ONE VERIFIED FILM  
**Статус документа:** PROPOSED / READ-ONLY BASELINE NOTE  
**Дата фиксации:** 2026-12-22  
**Основание:** доступный README.md ветки main репозитория `rtynbirf/genesis-v05`.  
**Важно:** это первичная сверка по README, а не полный аудит исходного кода, CI, истории PR или производственных данных.

## 1. Режим и границы

Сохраняются заявленные ограничения проекта:

- РШ-027: ACTIVE (как указано в переданном владельцем архитектурном baseline; текущее состояние внешнего реестра отдельно не проверялось).
- Production Freeze: ACTIVE (заявленный режим).
- Production Execution: DISABLED.
- Research & Read-only Audit: PERMITTED.
- В рамках этой записи изменяется только документация в отдельной ветке. Код, конфигурация runtime, production assets и производственные материалы не меняются.
- Не запускаются генерации, платные API, production workers или реальные производственные задания.

Документ не является разрешением на снятие freeze, merge или запуск производства.

## 2. Что подтверждается текущим README репозитория

Ниже — только то, что README описывает как реализованное или проверенное. До проверки соответствующих файлов, тестов и CI это **README-объявленное состояние**, а не независимое подтверждение реализации.

| Область | Что уже заявлено в репозитории | Граница доказательства / статус |
|---|---|---|
| Операторное ядро v0.5 | Решётка роста, оценка сходимости на пробных операторах, least fixed point, MetaOperator, типизированные Capability, witness и reconcile | Описано в README; не переаудировано в этой работе |
| Адаптивное пространство v0.6 | Версии целей и правил, исполняемая оценка кандидатов, replanning, процессный каталог и DAG | README прямо не заявляет глобальную оптимальность |
| Runtime v0.6 | Workers, параллельные фронтиры, immutable JSON artifacts, SHA-256/provenance, output contracts, retries/cancellation/cache/recovery | README указывает: распределённые очереди и межхостовые leases на этом уровне отсутствовали |
| Медиа v0.7 | BinaryArtifactStore, command workers, T2I CLI bridge, опциональные TTS/video команды, ffprobe structural QA | Structural QA не равен визуальной/художественной приёмке |
| Final Artifact Gate v0.7.1 | QA verdict gate, привязка QA к master по artifact_id/SHA-256, Run Manifest | Описан проверенный fixture/CI граф; не доказывает готовность реального мультфильма |
| Distributed Runtime v0.9 | SQLite WAL store, atomic claim, lease TTL, fencing при завершении, bounded attempts, release manifest gate | README ограничивает межхостовую координацию общим файловым носителем |
| Visual Witness v0.9 | Независимое перечитывание байтов, ffmpeg frame extraction, проверки чёрных/плоских/замороженных кадров | Статистическая проверка живости изображения; не эстетический судья |
| Creative Discovery v0.10 | Генерация/сравнение структурированных гипотез, критерии, различимость, fail-closed, компиляция в IntentSpec | Не генератор текста и не художественный судья; выбор концепции в README оставлен человеку |
| Production Runtime v0.8 | ART/ASSEMBLE/VERIFY workers, независимая QA итогового master, упаковка после PASS, manifest builder | Отсутствие approved_screenplay или production_authorization даёт BLOCKED; CI на синтетическом видео не доказывает выпуск фильма |
| Production contour «А ПОЧЕМУ?» | Отдельные TZ, roadmap, registry, validator, visual canon, voice/music passports и материалы | README сообщает PAUSED до утверждения сценария и разрешения производства |

## 3. Архитектурные решения R1, которые следует сохранить как целевые

Это целевые требования, а не утверждение, что соответствующие механизмы уже реализованы.

1. **Intent Fidelity:** неизменяемая связь исходного намерения, его интерпретации, утверждённого контракта и каждого производственного артефакта.
2. **Execution Authority:** отсутствие ambient authority; каждое действие проверяется на конкретное полномочие непосредственно перед исполнением.
3. **Production Correctness:** ограниченное выполнение, идемпотентность, fencing, reconciliation неизвестного исхода, bounded retries и общий retry budget.
4. **Film Acceptance:** независимые технические и творческие критерии; UNKNOWN/FAIL/BLOCKED не превращаются в PASS.
5. **Delivery Integrity:** приёмка и выпуск привязаны к точным байтам принятого master; подтверждается получение именно этого объекта.
6. **Canonical Film IR (CFIR):** единая версионируемая машинно-проверяемая модель фильма: intent, story, characters, world, scenes, shots, timeline, dialogue, audio, style, continuity, rights и acceptance.
7. **Artifact Dependency Graph:** происхождение каждого результата и минимальное распространение пересборки после изменения.
8. **Animation-specific QA:** identity, action execution, contacts/interactions, temporal/spatial/physical continuity, motion и camera; три уровня — within-shot, cross-shot, sequence-level.
9. **Assurance Graph:** claim → requirement → evidence → verifier/version → defeaters → uncertainty → decision.
10. **Economics:** стоимость принятого фильма, First-Pass Verified Film Rate, стоимость первого успешного фильма; неудачные и незавершённые задания остаются в знаменателе.
11. **Graceful Degradation:** альтернативный провайдер допускается только после проверки качества, прав, совместимости, бюджета и квалификации.
12. **Localization:** производные языковые версии связаны с одной канонической сущностью фильма и проходят смысловую, техническую и синхронизационную проверку.

## 4. Реестр доработок

Приоритеты — предлагаемые. ID R0-87—R0-98 являются кандидатами и не считаются окончательными до сверки с R0-01—R0-86.

| ID / направление | Что требуется сделать | Фактический статус по доступным данным | Приоритет |
|---|---|---|---|
| R1-01 CFIR | Спроектировать схему, версии, инварианты, миграции и валидатор Canonical Film IR | Не подтверждено README как единая модель фильма | P0 |
| R1-02 Intent traceability | Прослеживаемость MUST/SHOULD/MUST-NOT от исходного запроса до shot/frame/master; defeater analysis | Есть IntentSpec и Run Manifest; полная семантическая трассировка не подтверждена | P0 |
| R1-03 Capability security | Agent/workload identity, delegation chain, short-lived credentials, revocation, per-action authorization | Есть типизированные Capability v0.5; полноценная агентная security-модель не подтверждена | P0 |
| R1-04 Policy enforcement | Централизованная policy decision + enforcement перед каждым внешним/производственным действием | Не подтверждено как сквозной механизм | P0 |
| R1-05 Artifact graph | Единый граф происхождения и зависимостей для всех типов бинарных/текстовых артефактов | Есть provenance и manifest; полнота сквозного DAG требует аудита | P0 |
| R1-06 State machine | Формально определить состояния, переходы, terminal states и запрет ложного COMPLETE | Есть статусы runtime; формальная проверка всей машины не подтверждена | P0 |
| R1-07 Retry ownership | Один владелец повторов на внешнюю операцию; retry budget, jitter, timeout, circuit breaker, reconciliation UNKNOWN | Ограниченные попытки описаны; единая политика и enforcement требуют проверки | P0 |
| R1-08 Evidence freshness | Срок/условия актуальности evidence, привязка к digest и версиям verifier/policy/model | Digest и manifest есть; freshness/revocation не подтверждены | P0 |
| R1-09 Rights & privacy | Реестр лицензий/согласий/ограничений на входы, голоса, музыку, модели, выходы; privacy impact | Отдельный полноценный контур в README не подтверждён | P0 |
| R1-10 Master custody | Подпись/аттестация master, release authorization, immutable receipt и проверка полученного digest | Final Artifact Gate описан; end-to-end receipt verification не подтверждён | P0 |
| R1-11 Animation QA | Оценка идентичности, движения, контакта, взаимодействий, камеры и принципов анимации с учётом intentional stylization | Есть pixel-level visual witness; animation-specific evaluation не подтверждён | P1 |
| R1-12 Multi-scale continuity | Отдельные проверки within-shot, cross-shot, sequence-level | Не подтверждено README | P1 |
| R1-13 Creative evaluation | Независимая творческая оценка по утверждённому профилю; human acceptance или preauthorized acceptance | Creative Discovery оставляет выбор концепции человеку; финальная творческая приёмка не подтверждена | P1 |
| R1-14 Evaluator calibration | Calibration corpus, blind/adversarial tests, false-acceptance monitoring, drift и requalification | Не подтверждено README | P1 |
| R1-15 Provider qualification | Матрица квалификации моделей по task/profile, права, drift, availability, cost, latency | Есть конфигурация провайдеров в manifest; система квалификации не подтверждена | P1 |
| R1-16 Minimal rework | Инвалидация только зависимых артефактов с обязательной регрессией | DAG и fingerprints есть; end-to-end selective rebuild требует проверки | P1 |
| R1-17 Localization | Версионируемые языковые дорожки, субтитры, lip-sync и смысловая проверка | Не подтверждено README | P1 |
| R1-18 Production knowledge | Связать модель/задачу/параметры/артефакт/дефект/ремонт/приёмку; отделять факт от гипотезы | Не подтверждено README | P2 |
| R1-19 Economics | FPY с учётом rework и unfinished; cost per accepted/first-pass film | Метрики и сбор данных не подтверждены | P1 |
| R1-20 Standards applicability | Реестр применимости стандартов по профилям доставки и жизненному циклу; не объявлять соответствие без evidence | README не содержит полной матрицы применимости | P1 |

## 5. Кандидаты требований R0

Сохранить для дедупликации, не регистрировать автоматически как новые нормативные ID:

- R0-87 Canonical Film IR Integrity.
- R0-88 Artifact Dependency Graph.
- R0-89 Capability-Based Agent Authorization.
- R0-90 Per-Action Authorization Enforcement.
- R0-91 Animation-Specific Quality Evaluation.
- R0-92 Multi-Scale Continuity Verification.
- R0-93 Independent Creative Evaluation.
- R0-94 Evidence Freshness and Validity.
- R0-95 Minimal Rework Propagation.
- R0-96 Preauthorized Acceptance Profiles.
- R0-97 First-Pass Production Economics.
- R0-98 Production State Machine Integrity.

Дополнительные процедуры верификации:
- mutation testing критических инвариантов (как оценка качества тестов, не доказательство полноты);
- defeater-to-claim traceability;
- retry ownership enforcement;
- coverage по требованиям, переходам состояний и отказным сценариям;
- negative authorization tests;
- crash/concurrency/fencing/publication tests.

## 6. План работ без нарушения Freeze

### PHASE 0 — Baseline Freeze Verification
- Зафиксировать SHA main, clean/dirty status, незавершённые изменения и branch protection.
- Проверить РШ-027 и ограничения Production Execution по фактическим источникам.
- Проверить состояние PR #275 и #277; не делать предположений по номерам.
- Не запускать production и платные операции.

### PHASE 1 — Architecture Discovery
- Сверить README с исходным кодом: runtime, planner, registry, workers, distributed_v09.py, media adapters, real_video_runtime_v08.py, visual_qa_v09.py, manifests, artifact store.
- Проверить тесты и CI, а не только наличие файлов.
- Зафиксировать точные пути, символы, commit SHA, результаты и ограничения.

### PHASE 2 — Implementation Reality Matrix
Каждое требование R0-01—R0-86 и кандидат R0-87—R0-98 получает один статус:
- IMPLEMENTED_AND_VERIFIED;
- IMPLEMENTED_NOT_VERIFIED;
- PARTIAL;
- NOT_IMPLEMENTED;
- NOT_APPLICABLE;
- UNKNOWN.

Для каждого статуса — доказательство, тест, границы и открытые defeaters.

### PHASE 3 — R1 Specification
- Устранить дублирование.
- Определить CFIR и контракты.
- Разделить runtime quality и film quality.
- Определить acceptance profiles и точные terminal states.
- Оформить минимальные требования, не плодить сервисы без необходимости.

### PHASE 4 — Verification Engineering
- Property-based, state-machine, concurrency, crash-consistency и fault-injection tests.
- Negative authorization, fencing, snapshot, publication и artifact integrity.
- Mutation testing критических тестов.
- Проверка retry budget и неизвестного исхода операций.
- Калибровка evaluator и оценка false acceptance.

### PHASE 5 — Assurance Case
- Для каждого критического claim: evidence, независимость, версия verifier, defeaters, остаточная неопределённость.
- Не считать наличие документа или теста доказательством свойства без анализа качества evidence.

### PHASE 6 — Readiness Decision
Отдельно вынести SYSTEM VERIFIED, PRODUCTION QUALIFIED и FILM ACCEPTED. Ни один статус не присваивать без соответствующих доказательств и полномочий.

## 7. Корректировки методологии и предохранители

- ISO/IEC 25010 применять к качеству software/runtime; модель качества фильма определить отдельно, используя подход к моделированию качества, а не механически перенося software-характеристики на искусство.
- SLSA относится к provenance цепочки поставки ПО; C2PA — к происхождению/целостности медиа. Ни один из них не доказывает художественное качество, правомерность всех материалов или истинность всех метаданных.
- RFC 8785 — канонизация JSON для стабильного хеширования, но не самостоятельная система доказательств.
- VMAF не использовать как универсальный критерий качества анимации или художественной приёмки.
- EBU R 128 применять только к подходящему broadcast-профилю; для иных каналов доставки задавать отдельные спецификации.
- FMEA RPN не должен компенсировать критическую тяжесть низкой оценкой вероятности/обнаруживаемости.
- TLA+/TLC — метод формальной проверки модели в заданных границах, а не сертификат всей реализации.
- AI-оценщик не объявлять независимым только потому, что он является отдельным агентом или использует другую модель.
- «Exactly once» формулировать только в пределах доказуемой семантики конкретного хранилища/протокола; внешние побочные эффекты требуют идемпотентности и reconciliation.

## 8. Критерии завершения доработок

Доработка может перейти в VERIFIED только если:
1. Требование имеет однозначную формулировку и область действия.
2. Реализация привязана к конкретным файлам/символам и версии.
3. Есть тесты положительных, отрицательных и граничных сценариев.
4. Результат тестов воспроизводим и привязан к commit SHA.
5. Известные ограничения и defeaters задокументированы.
6. Проверка не нарушала Production Freeze и не запускала запрещённые операции.

## 9. Текущий итог

**Сделано в рамках этой записи:**
- найден репозиторий `rtynbirf/genesis-v05`;
- прочитан README.md ветки main;
- создана отдельная документационная ветка `docs/genesis-r1-improvements`;
- подготовлен реестр «что README заявляет как уже сделанное / что требует аудита / что предлагается доработать»;
- зафиксированы ограничения, этапы аудита и критерии доказуемой готовности.

**Не сделано и не заявляется:**
- не проведён полный аудит исходного кода, CI, тестов и PR #275/#277;
- не подтверждены фактический SHA/состояние freeze/РШ-027 внешними источниками;
- не реализованы CFIR, capability broker, animation-specific QA, evaluator calibration, localization, receipt verification и остальные пункты только на основании этого документа;
- не запускались тесты, production workers, генерации или платные провайдеры;
- изменения не внесены в main и не смержены.

**Следующий технический шаг:** read-only Phase 0–2 с фиксацией commit SHA и evidence по каждому пункту. Любое изменение кода — только после отдельного снятия/уточнения freeze и явного разрешения.

---
*Документ является планом доработок и честной фиксацией доступных сведений, а не заявлением о готовности GENESIS к автономному выпуску мультфильмов.*
