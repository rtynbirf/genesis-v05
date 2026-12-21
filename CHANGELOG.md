# CHANGELOG тела «genesis-v05»
# Формат: Keep a Changelog, даты UTC, каждое изменение = факт (SHA), не намерение.
# Генерируется из релизной базы (М-27); релизы дома уже стоят — база не пустая.

## [Unreleased]
### Added
- GENESIS 3.0 core (branch `genesis-3.0/living-film-model-core`):
  - `living_film_model_v30.py` — Living Film Model: causal entity state
    (Character / Prop / Location / Event / Shot), revision checks, impact analysis,
    shot-context injection, SHA-256 chain hash. Pure projection, no Runtime rewrite.
  - `acceptance_contract_v30.py` — Acceptance Contract + Independent Evaluator
    (L1 deterministic / L2 perceptual / L3 narrative event contracts / L4 artistic).
    L4 forbids self-approval by construction.
  - `editorial_state_v30.py` — Editorial State: OTIO-shaped timeline (clips/tracks/
    transitions), deterministic retime with automatic shift of later clips, impact
    report for media artifacts, `to_otio_like()` interchange.
  - `creative_director_v30.py` — Creative Director Q-function:
    Q = f(N,E,O,C,V,A,F), hard Pixar storytelling constraints, originality capped
    vs narrative coherence, Pareto non-dominated shortlist, fail-closed.
  - `genesis_bridge_v30.py` — Bridge: shot_worker_context (LFM+Editorial),
    unified impact_after_entity_change, director_to_intent_payload → IntentSpec
    for `intent_runtime_v08`, run_director_then_intent one-call.
  - Tests: `test_living_film_model_v30.py`, `test_acceptance_contract_v30.py`,
    `test_editorial_state_v30.py`, `test_creative_director_v30.py`,
    `test_genesis_bridge_v30.py`.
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
