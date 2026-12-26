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
- GENESIS v0.10 — Creative Discovery: `creative_discovery_v10.py` — порождение и
  отбор принципиально разных художественных гипотез из одного намерения
  (оси вариации как данные, исполняемые гейты: структура фаз, покрытие
  выражений, бюджет длительности, must-not-say, совместимость осей;
  различимость — Хэмминг по осям; fail-closed отбор по весам критериев;
  компиляция выбранного в IntentSpec v0.6/0.8). `test_creative_discovery_v10.py`
  (19 тестов); первый живой прогон на EP004 — `demo/creative_discovery_ep004/`.
- GEN-PROD-061 — Парето-сравнение концепций: `item_061_concept_comparison.py` —
  четыре измерения (originality, expressiveness, feasibility, potential), порядок
  0-5, пары доминирования, фронт Парето; никакой агрегации в скалярный score
  (запрет ТЗ 3.1 §6.1.3); `test_item_061.py` (23 теста).
- GEN-PROD-062..066 — пять проверочных врат концепций: аудитория (062, повторение
  declared_audience дословно), драматургия (063, conflict_grounding ∈
  {necessity, probability} по Аристотелю — h_Causality ТЗ), визуал (064,
  адресация visual promise и distinctive mechanism), выразительность анимации
  (065, ≥2 сцены-кандидата с техниками), серия/франшиза (066, условное врато:
  WAIVED только с причиной и полномочным лицом, никогда не PASS). WAIVED в
  062-065 запрещён. 17-19 тестов на модуль.
- GEN-PROD-067 — выбор основной концепции: человек решает, механизм доказывает
  согласованность — выбранная концепция обязана лежать на фронте Парето 061,
  врата 062-065 только PASS, 066 PASS либо WAIVED; decided_by отличен от автора
  и проверяющих; `test_item_067.py` (19 тестов).
- GEN-PROD-068 — Concept Package: полная SHA-256 lineage 059→060→061→врата→067,
  заморозка Acceptance Contract ДО производства (frozen_before_production=true;
  жёсткие значения среза V1: 60-120 с, 3840x2160, права чисты, ретраи шота ≤3;
  врата L0-L3; судейская коллегия min_distinct_model_families=3,
  self_preference_bias_elimination=true); `test_item_068.py` (20 тестов).
- GEN-PROD-069 — HUMAN_GATE утверждения концепции: пять фиксированных вопросов
  приёмки (все true — иначе REJECTED с причиной), привязка решения к точному хешу
  пакета, запрет повторного утверждения, unlock GEN-PROD-070;
  `test_item_069.py` (19 тестов).
- NAR-022 — Narrative Event Ledger (исполнимый слой Film State Graph,
  ТЗ 3.1 §3.4): `nar_022_narrative_event_graph.py` — события с
  PRECONDITION ∧ ACTION ⟹ POSTCONDITION, типизированные связи с доказательствами
  (причинные связи без evidence запрещены), ацикличность причинности/порядка,
  orphan-предупреждения, человек-подпись; `test_nar_022.py` (19 тестов).
  Реализует досье AAPS/research/NAR-022.

### Changed
- CI `production-cycle-212`: py_compile всего каталога glob-ом вместо ручного
  списка (устранён дублирующийся item_041 и класс дрейфа списка); добавлен
  integrity-check реестра — 69 числовых позиций 001-069, целостность
  next_item-цепочки 60→70, регистрация NAR-022.

### Fixed

<!--
Шаблон записи:
## [x.y.z] - 2026-12-DD
### Added
- что добавлено (SHA коммита, issue)
-->

- Волна 2 (мировая практика, проверено в вебе 2026-12-22) — см.
  `GENESIS/production/cycle-212/RESEARCH_BEST_PRACTICES_2026-12-22.md`:
  MCDA-вето (ELECTRE discordance), гомогенизация креатива (Doshi & Hauser,
  Science Advances 2024), GOAP-непрерывность состояний (Orkin 2005),
  классическая драматургия (Аристотель, Story Spine, Harmon Circle,
  кишотэнку), C2PA 2.5 (2026-10-09), VBench-2.0 (первоисточник подтверждён).

### Changed
- GEN-PROD-061 v1.1.0 — необязательный `critical_thresholds`: вето
  критического порога исключает вариант с фронта Парето с записью причины
  (`vetoed_variants`); пороги объявляются до сравнения (AS-RV-8/AS-RV-9);
  `test_item_061.py` — 29 тестов.
- GEN-PROD-067 v1.1.0 — защита от гомогенизации перед записью выбора:
  >=2 различных central_conflict и protagonist, Жаккар логлайнов <= 0.8,
  иначе ошибка HOMOGENIZATION (Doshi & Hauser 2024); полномочие решения
  приведено к мандату РШ-028/РШ-029; `test_item_067.py` — 21 тест.
- GEN-PROD-069 v1.1.0 — полномочие по мандату: authority_role
  `polymath_agent_mandate_rsh029` требует mandate_ref + per-question
  evidence и встраивает signoff-строку AS-RV-7; утверждение сценария
  остаётся у пользователя (РШ-027); `test_item_069.py` — 24 теста.
- NAR-022 v1.1.0 — `initial_states` + проверка непрерывности пространства
  состояний: каждое пред-условие = начальное состояние либо пост-условие
  связанного более раннего события (GOAP, Orkin 2005); непокрытые —
  предупреждение `state continuity gaps`; `test_nar_022.py` — 24 теста.
- CI: восстановлены повреждённые триггеры push (`branches:` терял префикс
  `[m` — GitHub видел ветку-несуществующую, CI не запускался на push в
  main) в `production-cycle-212` и `apo-chemu-production-validation`;
  исправление доставлено коммитом 6235baf8 и merge f6ef55bb.
