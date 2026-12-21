# CHANGELOG тела «genesis-v05»
# Формат: Keep a Changelog, даты UTC, каждое изменение = факт (SHA), не намерение.
# Генерируется из релизной базы (М-27); релизы дома уже стоят — база не пустая.

## [Unreleased]
### Added
- `production_runtime_v08.py` — производственные примитивы v0.8a: shared-store
  locking (flock, same-content сериализация между процессами), task leases
  (atomic grant/renew/reclaim, single-host), независимый визуальный QA
  (ffprobe + blackdetect + freezedetect, fail-closed), release-манифест с
  SHA-256 и QA-гейтом, ParameterizedCommandWorker и реальные офлайн
  ffmpeg-исполнители (frame/animatic/tone/mux).
- `test_production_runtime_v08.py` — 26 тестов, включая сквозной прогон на
  реальном ffmpeg: INTENT → image → video+audio → master → QA×2 → release
  manifest, и recovery-replan с заменой упавшей реализации.
- `.github/workflows/genesis-v08-production.yml` — отдельный CI-контур v0.8.
### Changed
- `.github/workflows/genesis-v05-watch.yml` — подключён v0.8 suite.
- `TODO.md`, `README.md` — зафиксированы сделанные v0.8a и остаток v0.8b.
### Fixed

<!--
Шаблон записи:
## [x.y.z] - 2026-12-DD
### Added
- что добавлено (SHA коммита, issue)
-->
