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

### Changed
### Fixed

<!--
Шаблон записи:
## [x.y.z] - 2026-12-DD
### Added
- что добавлено (SHA коммита, issue)
-->
