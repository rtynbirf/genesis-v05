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
- [x] **v0.8a — production execution primitives**: `production_runtime_v08.py`
      закрывает четыре объявленных пробела v0.8 в проверяемой локальной форме,
      аддитивно (v0.6/v0.7 не переписывались):
      (1) `LockedBinaryArtifactStore` — same-content публикация сериализуется
      между процессами через flock; подтверждено 6 параллельными процессами;
      (2) `LeaseManager` — истекающие leases с атомарной выдачей, renew,
      реклеймом просроченных; single-host примитив, cross-host очередь НЕ заявлена;
      (3) `verify_visual`/`VisualMediaQAWorker` — независимый визуальный QA по
      реальным декодированным кадрам (ffprobe + blackdetect + freezedetect),
      fail-closed на ошибку бэкенда; (4) `build_release_manifest`/
      `ReleaseManifestWorker` — релиз блокируется при FAIL любого QA-отчёта или
      непрошедшем дескрипторе, манифест с SHA-256 тела. ffmpeg-исполнители
      (кадр → zoompan-аниматик → тон → mux) — реальные офлайн-поставщики
      для сквозного прогона, НЕ подтверждённые production T2I/TTS.
      Сквозной DAG INTENT → image → video+audio → master → visual QA +
      structural QA → release manifest принят на реальном ffmpeg в тестах;
      recovery-replan заменяет упавшую реализацию аниматика на рабочую
      (26 тестов — `test_production_runtime_v08.py`; CI:
      `.github/workflows/genesis-v08-production.yml` + watch). Production
      pipeline «А ПОЧЕМУ?» (РШ-027, PAUSED) не запускался и не менялся.
- [ ] **v0.8b — реальное production execution (остаток)**: подключение
      подтверждённых production T2I/TTS/video providers к capability-контрактам;
      адаптер `GENESIS/production/apo-chemu/scripts/real_video_engine.py` к
      runtime-контрактам; cross-host распределённые очереди/leases;
      эстетический QA (второй семантический Witness) поверх структурного.
- [ ] **Bridges-композит**: категория мостов (12 mixed / 1 content-copy, см.
      KNOWN_ISSUES №2) — отдельный композит bridges+dedup либо пересмотр Budget
      после измерения полезности и стоимости.
- [ ] **q̂ как теорема**: оценка пути Банаха на всех парах состояний вместо выборки
      типов (KNOWN_ISSUES №1).
- [ ] **Свидетель с независимой семантикой**: вторая реализация правил W, не делящая
      код с генератором (KNOWN_ISSUES №4).
- [ ] **Подключение revomat-автомата дома** (KNOWN_ISSUES №5) — после проверки
      фактической необходимости для текущей цели.
