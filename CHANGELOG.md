# CHANGELOG тела «genesis-v05»
# Формат: Keep a Changelog, даты UTC, каждое изменение = факт (SHA), не намерение.
# Генерируется из релизной базы (М-27); релизы дома уже стоят — база не пустая.

## [Unreleased]
### Added
- GENESIS v0.9 — распределённый слой исполнения: `distributed_v09.py` (очередь на SQLite WAL,
  атомарный claim с lease TTL и захватом просроченных аренд, exactly-once завершение,
  ограниченные повторные постановки, fail-closed release gate с пересчётом хэшей),
  CLI воркера (`python3 distributed_v09.py --store … --owner … --module …`),
  `distributed_fixtures_v09.py`, `test_distributed_v09.py` (10 тестов).
- GENESIS v0.9 — независимый визуальный Witness: `visual_qa_v09.py` — пиксельная
  статистика кадров (ffmpeg → PPM P6 → stdlib-парсер): чёрные/плоские кадры,
  попиксельное движение между соседними кадрами, привязка вердикта к SHA-256 артефакта;
  capability `media.qa.visual`, `test_distributed_v09.py` (ffmpeg-кейсы пропускаются
  явно, если ffmpeg отсутствует).
- GENESIS v0.10 — Creative Discovery: `creative_discovery_v10.py` — порождение и
  отбор принципиально разных художественных гипотез из одного намерения
  (оси вариации как данные, исполняемые гейты: структура фаз, покрытие
  выражений, бюджет длительности, must-not-say, совместимость осей;
  различимость — Хэмминг по осям; fail-closed отбор по весам критериев;
  компиляция выбранного в IntentSpec v0.6/0.8). `test_creative_discovery_v10.py`
  (19 тестов); первый живой прогон на EP004 — `demo/creative_discovery_ep004/`.

### Changed
### Fixed
- Creative Discovery: prevent silent prefix truncation of Cartesian search spaces. If the declared search space exceeds `max_candidates`, the run now returns BLOCKED with explicit search-space/budget evidence; exact-budget runs still explore every combination. Added regression tests.

<!--
Шаблон записи:
## [x.y.z] - 2026-12-DD
### Added
- что добавлено (SHA коммита, issue)
-->
