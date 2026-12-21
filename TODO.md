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
- [x] **v0.8 — production engine → Intent/Runtime/Release**:
      `real_video_runtime_v08.py` registers the existing `real_video_engine.py`
      as a real renderer, plus independent final-master QA and QA-gated package
      workers. ART → ASSEMBLE → VERIFY run before package; SHA-256 + size bind
      engine evidence to the exact master; package rechecks that master is unchanged.
      `genesis_pipeline_v07.py` remains the single owner of Final Artifact Gate
      and deterministic Run Manifest. The one-intent manifest builder requires
      explicit screenplay and production authorization evidence. CI tests cover
      the worker contracts; a real APO production run remains blocked by PAUSED
      until the required approvals and production environment exist.
- [ ] **v0.8 follow-up — distributed execution**: durable межпроцессные/межхостовые
      leases, очереди и shared-store locking; реальный multi-worker deployment,
      независимый visual/aesthetic QA и release adapters.
- [ ] **Bridges-композит**: категория мостов (12 mixed / 1 content-copy, см.
      KNOWN_ISSUES №2) — отдельный композит bridges+dedup либо пересмотр Budget
      после измерения полезности и стоимости.
- [ ] **q̂ как теорема**: оценка пути Банаха на всех парах состояний вместо выборки
      типов (KNOWN_ISSUES №1).
- [ ] **Свидетель с независимой семантикой**: вторая реализация правил W, не делящая
      код с генератором (KNOWN_ISSUES №4).
- [ ] **Подключение revomat-автомата дома** (KNOWN_ISSUES №5) — после проверки
      фактической необходимости для текущей цели.
