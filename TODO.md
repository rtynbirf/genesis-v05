# TODO · genesis-v05

- [x] **v0.6 — базовое самоизменение пространства операций**: `operator_space_v06.py`
      хранит версии цели и правил, исполняет кандидатов на контрольных состояниях,
      сравнивает результат с актуальной целью и принимает только измеримое улучшение.
      Пять регрессионных сценариев — `test_v06.py`; CI включён в
      `.github/workflows/genesis-v05-watch.yml`. Инкрементальная реализация.
- [x] **v0.6 — базовая процессная онтология и DAG-планировщик**: `planner_v06.py`
      версионирует процессы, разрешает зависимости артефактов, строит DAG, формирует
      параллельные пакеты с ресурсными блокировками и перестраивает план после отказа
      реализации. Семь регрессионных тестов — `test_planner_v06.py`.
- [x] **v0.6 — in-memory runtime**: `runtime_v06.py` исполняет фронтиры параллельно,
      проверяет выходные контракты, хранит неизменяемые SHA-256 артефакты с provenance,
      повторяет упавшие задачи, поддерживает отмену, idempotency cache и recovery-replan.
      Восемь регрессионных тестов — `test_runtime_v06.py`, включая атомарную публикацию
      многофайлового результата и инвалидацию кэша при смене версии worker.
- [x] **v0.6 — durable local artifact registry и resume**: атомарный JSON snapshot,
      проверка content hash + provenance hash + lineage при загрузке, сохранение
      fingerprint cache, append-only JSONL execution journal с fsync; подтверждение
      восстановления новым экземпляром engine без повторного вызова worker.
- [x] **v0.7 — binary media storage, provider command adapters и runtime bridge**:
      `media_adapters_v07.py` хранит бинарные файлы по SHA-256, проверяет целостность,
      разрешает JSON-дескрипторы в проверенные файлы для downstream workers и сохраняет
      lineage. Capability `media.qa.structural` выполняет отдельную ffprobe-проверку.
      Сквозной DAG image → video → QA принят в CI; media suites 13/13 PASS.
      Реализация: PR #243 и #247; production pipeline не запускался и не менялся.
- [x] **v0.8 — runtime adapter существующего production video engine**:
      `real_video_runtime_v08.py` регистрирует `production.episode.render_verify`,
      вызывает существующий `real_video_engine.py` в полном master-режиме, требует
      машинные доказательства VERIFY (duration, frame/flash, audio, loudness) и
      только после PASS публикует master + QC report в content-addressed media store.
      Конфиги и выходы ограничены `project_root`; тесты: `test_real_video_runtime_v08.py`.
      Адаптер не подменяет production credentials и не запускает публикацию.
- [x] **v0.10 — Creative Discovery**: `creative_discovery_v10.py` порождает из одного
      намерения множество действительно различных художественных гипотез (оси — данные),
      проверяет каждую исполняемыми гейтами (фазы, покрытие выражений, длительность,
      must-not-say, совместимость), отбирает по весам критериев с различимостью
      (Хэмминг по осям) и fail-closed при недостатке критериев или различимых гипотез.
      Выбранный кандидат компилируется в IntentSpec для intent_runtime_v08.
      19 тестов; первый живой прогон — EP004 (`demo/creative_discovery_ep004/`).
      Содержание осей и утверждение концепции — ответственность проекта и человека.
- [x] **Цикл концепции 061-069 (ТЗ GENESIS 3.1)**: Парето-сравнение без скалярного
      score (061), пять врат — аудитория/драматургия (необходимость-вероятность)/
      визуал/аниматик/условная серия с WAIVED-дисциплиной (062-066), выбор концепции
      с доказательством фронта Парето (067), Concept Package с полной SHA-256 lineage
      и заморозкой Acceptance Contract до производства (068), HUMAN_GATE утверждения
      с пятью подписанными вопросами (069). 187 новых тестов; реестр и CI integrity-check.
- [x] **NAR-022 — Narrative Event Ledger**: исполнимый слой Film State Graph —
      PRECONDITION ∧ ACTION ⟹ POSTCONDITION, доказательная причинность (связь без
      evidence запрещена), ацикличность причинности/порядка, человек-подпись.
      19 тестов; мост между утверждённым концепт-пакетом (069) и story structure (070).
- [ ] **v0.9 follow-up — networked execution and external realization**: межпроцессные
      очереди/leases на общем файловом хранилище уже реализованы в `distributed_v09.py`;
      остаются сетевой multi-host store/fencing, реальные внешние provider adapters,
      независимая эстетическая/редакторская QA и release adapters.
- [ ] **R0 — exact derivation revisions + claim fencing**: интегрирован в PR #291
      `agent/genesis-r0-intent-spine-v11`; включает content/derivation separation,
      exact input revision snapshots, generation fencing, targeted descendant
      invalidation, execution descriptors и exact derivation IDs в release manifests.
      Scoped integrity checks retain invalidated-ancestor context outside the requested
      name subset. Distributed suite: 28 methods. Exact HEAD
      `e45cfd78a11a2716252b94d5b7b96b2ea2593a60`: full CI PASS
      (push `51737226122`, PR gate `51737232265`); distributed suite 28/28,
      production video runtime 17/17, including finite/range-checked master
      measurements. Independent review PENDING;
      not ACCEPTED.
- [ ] **Bridges-композит**: категория мостов (12 mixed / 1 content-copy, см.
      KNOWN_ISSUES №2) — отдельный композит bridges+dedup либо пересмотр Budget
      после измерения полезности и стоимости.
- [ ] **q̂ как теорема**: оценка пути Банаха на всех парах состояний вместо выборки
      типов (KNOWN_ISSUES №1).
- [ ] **Свидетель с независимой семантикой**: вторая реализация правил W, не делящая
      код с генератором (KNOWN_ISSUES №4).
- [ ] **Подключение revomat-автомата дома** (KNOWN_ISSUES №5) — после проверки
      фактической необходимости для текущей цели.

- [x] **Волна 2 — мировая практика в модули концепции** (2026-12-22):
      вето MCDA в 061, измерение разнообразия в 067, мандат AS-RV-7 в 069,
      GOAP-непрерывность в NAR-022; источники с URL — в
      `RESEARCH_BEST_PRACTICES_2026-12-22.md`.
- [ ] **VBench-1.0/2.0** — кандидат инструмента объективного QC видео
      (измерения подтверждены: Human Fidelity, Controllability, Creativity,
      Physics, Commonsense); интеграция — рубеж R3 на синтетическом контенте.
- [ ] **Разнообразные креативные персоны + альтернативные семейства структур
      (кишотэнку) в GEN-PROD-060** — смягчение гомогенизации вверх по потоку
      (Wan et al. 2026).


- [ ] **v0.11 — единый Intent / Artifact / Distributed runtime spine**:
      integration candidate `agent/genesis-r0-intent-spine-v11` combines durable
      Intent dispatch, adaptive one-call replanning, measured real-video VERIFY,
      independent witnesses, exact derivation revisions, claim-generation fencing,
      and fail-closed distributed replacement recovery. Replacement inherits the
      failed task's acceptance contract; external seed inputs are checked by name.
      Cross-version regression and full exact-HEAD CI PASS at
      `400d39e9af97912027aa91f48445f3b18613bb90`; Intent Envelope journal now
      validates event schema, immutable attempt identity, lifecycle transitions,
      retry sequence and cancellation before trusting or appending events.
      Envelope suite: 37 tests; full workflow run `51748397931` SUCCESS (47 steps),
      agent PR gate run `51748408802` SUCCESS. Independent review pending;
      implementation is CI-verified, not ACCEPTED.

- [ ] **Distributed Store Schema v3**: additive `tasks.spawned_by` migration records
      replacement provenance. v1→v3 and v2→v3 upgrades are append-only and idempotent;
      regression included in the unified runtime candidate; v1→v3 and v2→v3
      migration tests pass on exact HEAD `400d39e9af97912027aa91f48445f3b18613bb90`.
