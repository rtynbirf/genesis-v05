# AAPS — Animation Autonomous Production System

**Статус:** архитектурный проект; рабочая область создана, спецификации циклов требуют сверки с Master Cycle Registry.  
**Версия документа:** 0.1.0  
**Дата основания:** 2026-12-17

## Назначение

AAPS — самостоятельная, переиспользуемая система интеллектуального управления полным циклом анимационного производства: от замысла и режиссуры до производства, контроля качества, выпуска, исследования новых технологий и эволюции производственного процесса.

AAPS не является частью конкретного мультсериала. Она может обслуживать несколько производственных проектов через явные адаптеры и контракты.

## Решение о размещении

Каноническая рабочая область: `AAPS/` в репозитории [rtynbirf/genesis-v05](https://github.com/rtynbirf/genesis-v05).

Обоснование:
- `genesis-v05` уже содержит GENESIS и отдельный производственный контур анимационного проекта «А ПОЧЕМУ?», с проверяемыми производственными воротами и реестром решений.
- AAPS относится к архитектуре производства и может выступать надпроектным производственным контуром; поэтому она размещается на верхнем уровне, а не внутри `GENESIS/production/apo-chemu/`.
- `singulyar` — самостоятельная офлайн-вселенная караоке RUVSON; смешивать её продуктовую архитектуру с AAPS нецелесообразно.
- Существующие файлы GENESIS и «А ПОЧЕМУ?» не переписываются. Связь AAPS с конкретной серией оформляется отдельным адаптером после проверки совместимости.

## Реализованные интеграционные пилоты

| GENESIS Observation + Evidence Integration | [MI-011](research/AAPS-MI-011_genesis_observation_evidence_integration.md) · [snapshot builder](integrations/genesis/build_aaps_snapshot.py) · [schema](integrations/genesis/aaps-genesis-integration-snapshot.schema.json) | Read-only joined snapshot; CI passed (3 products, 24 gates, 57 refs, 45 files, 0 missing) |
| CI Snapshot Publication | [MI-011 §7](research/AAPS-MI-011_genesis_observation_evidence_integration.md) · [workflow](../.github/workflows/aaps-genesis-integration.yml) | Immutable run-scoped JSON artifact uploaded after checks; CI run 50265428925 passed; 30-day retention; SHA-256 digest recorded |
| Evidence-Labelled Capability Reuse & Gap Disposition | [MI-012](research/AAPS-MI-012_evidence_labelled_capability_reuse_and_gap_disposition.md) · [machine-readable map](architecture/ecosystem_capability_reuse_map.v0.1.0.json) | Existing owners and no-duplicate boundaries mapped across GENESIS, COMMONS, POLYMATH OS, SINGULYAR and AAPS; new engines deferred until a verified gap exists |
| SINGULYAR Human-Intent Adapter | [adapter](integrations/singulyar_intent_adapter.py) · [tests](integrations/test_singulyar_intent_adapter.py) · [workflow](../.github/workflows/aaps-singulyar-integration.yml) | Reuses SINGULYAR Contracts V1 envelope semantics for AAPS human-review requests; decisions are immutable, reviewer-bound, and cannot trigger transport or release |

## Cycle ↔ Artifact Coverage (MI-017)

[Машинно-читаемая сводная карта EP001–EP003](architecture/cycle_artifact_coverage.v0.1.0.json) · [валидатор](registry/validate_cycle_artifact_coverage.py) · [регрессионные тесты](registry/test_cycle_artifact_coverage.py). Сводит MI-014/MI-015, отдельно показывает подтверждённые candidate mappings, пробелы в охваченных источниках и конфликты; NAR-022/AU-015/PROD-024 остаются исследовательскими доменами, а не переименовываются в циклы MCR. Проверка включена в `aaps-cycle-registry.yml`.

## Master Cycle Registry — machine-readable reconstruction

[master_cycle_registry.reconstructed.v0.1.0.json](registry/master_cycle_registry.reconstructed.v0.1.0.json) — 10 cycle entries, 18 provenance-labelled dependency edges, explicit confidence/status semantics and unresolved discrepancies. This is a reconstruction, not the canonical MCR; default-branch-only search scope is recorded in the file. Validation: [validator](registry/validate_cycle_registry.py) · [regression tests](registry/test_validate_cycle_registry.py) · [CI workflow](../.github/workflows/aaps-cycle-registry.yml).

## Source Candidate Reconciliation

[MI-017](research/AAPS-MI-017_source_candidate_reconciliation_importer.md) · [read-only importer](registry/source_candidate_reconciler.py) · [regression tests](registry/test_source_candidate_reconciler.py) — field-level MATCH / CONFLICT / NEW_EVIDENCE comparison with provenance locator; never mutates or promotes the reconstructed registry. CI runs via the existing registry workflow.

## Runtime readiness и границы реализации

| Реестр | Назначение | Статус |
|---|---|---|
| [Research-to-Runtime Readiness](architecture/research_to_runtime_readiness.v0.1.0.json) | Разделяет исследовательские досье, существующих владельцев механизмов, reuse-кандидатов и реально подключённые адаптеры для NAR-022, WM-012/WLD-023, PROD-024 и Quality Intelligence | Evidence-labelled baseline; не канонический MCR и не разрешение на production execution |

## Архитектурные принципы

1. **Одна система — отдельная область ответственности.** AAPS не смешивает собственную готовность с готовностью конкретного мультфильма или серии.
2. **Артефакт прежде статуса.** Статус считается подтверждённым только при наличии открываемого и проверяемого артефакта.
3. **Human approval для архитектурных изменений.** Исследовательские агенты могут предлагать изменения; принятие архитектурных законов и внедрение в production требуют утверждения владельца.
4. **Append-only история решений.** Решения, изменения статусов и основания не исправляются молча.
5. **Evidence before integration.** Новая технология не попадает в производственный контур только на основании демонстрации или рекламного заявления.
6. **Разделение наблюдения и вывода.** Факты, гипотезы, оценки и неизвестное маркируются отдельно.
7. **Обратимость.** Новые механизмы сначала испытываются изолированно; откат и совместимость проектируются заранее.
8. **Специализация без агентного разрастания.** Несколько агентов используются только там, где их независимые роли повышают качество и проверяемость.

## Текущая карта исследовательских направлений

| Направление | Досье | Статус |
|---|---|---|
| Research Intelligence | [RI-011](research/RI-011_autonomous_research_intelligence.md) | Исследовательская концепция |
| World Model Intelligence | [WM-012](research/WM-012_multimodal_world_models.md) | Исследовательская концепция |
| World Intelligence & Persistent Environment Architecture | [WLD-023](research/WLD-023_world_intelligence_persistent_environment_architecture.md) | Исследовательское расширение WM-012; не отдельный production cycle |
| Motion Intelligence | [MO-013](research/MO-013_motion_intelligence.md) | Исследовательская концепция |
| Audio Intelligence & Sound Design | [AU-015](research/AU-015_audio_intelligence_sound_design.md) | Исследовательская концепция |
| Editing Intelligence & Intelligent Montage | [ED-016](research/ED-016_editing_intelligence_intelligent_montage.md) | Исследовательская концепция |
| Rendering Intelligence & Pipeline Optimization | [RI-017](research/RI-017_rendering_intelligence_pipeline_optimization.md) | Исследовательская концепция |
| Production Intelligence & Autonomous Pipeline Orchestration | [PROD-024](research/PROD-024_production_intelligence_autonomous_pipeline_orchestration.md) | Исследовательская концепция; не утверждённый production cycle |
| SINGULYAR Internal Mechanism Reuse Audit | [SINGULYAR-REUSE-001](research/SINGULYAR-REUSE-001_internal_mechanism_reuse_audit.md) | Проверенный аудит существующих механизмов; карта переиспользования, не интеграция |
| Compositing Intelligence & Visual Effects | [VFX-018](research/VFX-018_compositing_intelligence_visual_effects.md) | Исследовательская концепция |
| Facial & Emotional Intelligence | [FE-014](research/FE-014_facial_animation_emotional_intelligence.md) | Исследовательская концепция |
| Character Rigging & Performance Intelligence | [CA-019](research/CA-019_character_rigging_performance_intelligence.md) | Исследовательская концепция |
| Character Acting & Behavioral Intelligence | [ACT-020](research/ACT-020_character_acting_behavioral_intelligence.md) | Исследовательская концепция |
| Character Intelligence & Personality Architecture | [CI-021](research/CI-021_character_intelligence_personality_architecture.md) | Исследовательская концепция |
| Narrative Intelligence & Story Architecture | [NAR-022](research/NAR-022_narrative_intelligence_story_architecture.md) | Исследовательская концепция |
| AAPS Mechanism Inventory & Reuse Audit (Wave 1) | [AAPS-MI-001](research/AAPS-MI-001_mechanism_inventory_reuse_audit_wave1.md) | Проверенный снимок существующих механизмов и карта переиспользования; интеграции не утверждены |
| AAPS Cycle Registry & Responsibility Boundary Audit (Wave 2) | [AAPS-MI-002](research/AAPS-MI-002_cycle_registry_responsibility_boundary_audit_wave2.md) | Проверка 14 досье, пересечений и статуса Master Cycle Registry; предложения не утверждены |
| Master Cycle Registry Reconstruction (partial, provenance-labelled) | [AAPS-MCR-REC-001](registry/AAPS-MCR-REC-001_master_cycle_registry_reconstruction_2026-12-17.md) | Восстановлены подтверждённые решения C12–C17/I74/I75 и F28; неизвестные поля явно отмечены; не заменяет оригинальный реестр |
| Machine-readable Cycle Registry Reconstruction v0.1.0 | [JSON](registry/aaps_cycle_registry_reconstruction.v0.1.0.json) · [JSON Schema](registry/aaps-cycle-registry-reconstruction.schema.json) | 10 IDs transcribed with provenance/status confidence; F29 remains PROPOSED, F28 REGISTERED_REPORTED; no execution authority; not canonical |
| Cycle Registry Integrity & Provenance Gate | [validator](registry/validate_cycle_registry.py) · [tests](registry/test_validate_cycle_registry.py) · [workflow](../.github/workflows/aaps-cycle-registry.yml) | Verifies source Git blob SHA, unique IDs, valid dependency endpoints, non-executable edges and non-canonical authority; regression CI added |
| Cycle Registry Integrity Audit | [MI-013](research/AAPS-MI-013_cycle_registry_integrity_and_provenance_gate.md) · [ADR-017](DECISIONS.md) | CI run 50267265934 passed: source fingerprint, cycle/edge invariants and six regression tests; canonical registry status unchanged |
| GENESIS Artifact-to-Cycle Reconciliation | [MI-014](research/AAPS-MI-014_genesis_artifact_to_cycle_reconciliation_and_conflict_audit.md) · [machine map](architecture/genesis_ep001_cycle_artifact_reconciliation.v0.1.0.json) | 13 live artifacts mapped to candidate domains with Git blob fingerprints; found 2 HIGH visual-authority conflicts; source files untouched |
| EP002/EP003 Artifact & Gate Reconciliation | [MI-015](research/AAPS-MI-015_ep002_ep003_artifact_and_gate_reconciliation.md) · [machine map](architecture/genesis_ep002_ep003_cycle_artifact_reconciliation.v0.1.0.json) | 12 source artifacts fingerprinted; pending expert sign-offs and OPEN ZAM-007 preserved; no source files changed |
| Cross-Repository Mechanism Discovery (Wave 3) | [AAPS-MI-003](research/AAPS-MI-003_cross_repository_mechanism_discovery_wave3.md) | Найдены доноры композиции возможностей, доверенной регистрации адаптеров, студии композиции и repo-delivery; reuse candidates, не утверждённые интеграции |
| Deep Audit: Task Graph, Orchestration & Animatic (Wave 4) | [AAPS-MI-004](research/AAPS-MI-004_taskgraph_orchestration_animatic_deep_audit.md) | COMMONS taskgraph уже закрывает generic DAG math; SINGULYAR animatic — прототип; orchestration external; reuse boundaries and no-duplicate rules |
| Ecosystem Capability & Integration Map (Wave 5) | [AAPS-MI-005](research/AAPS-MI-005_ecosystem_capability_integration_map.md) | Инвентаризация 91 репозитория; 22 targeted tree inspections; карта владельцев, возможностей, границ и приоритетов; не утверждает интеграции |
| Integration Contract & Adapter Engineering (Wave 6) | [AAPS-MI-006](research/AAPS-MI-006_integration_contract_adapter_engineering.md) | Первый read-only GENESIS observation adapter и contract tests; COMMONS adapter остаётся спецификацией до pinning и runtime verification |
| Runtime Verification & First End-to-End Integration (Wave 7) | [AAPS-MI-007](research/AAPS-MI-007_runtime_verification_first_end_to_end_integration.md) | GENESIS clean-checkout runtime + evidence audit verified; 57 refs / 45 unique files SHA-256 inventoried / 0 missing; COMMONS pinned runtime verified |
| Production Dependency Graph & Cross-System Data Flow (Wave 8) | [AAPS-MI-008](research/AAPS-MI-008_production_dependency_graph_cross_system_data_flow.md) | Provenance-labelled partial AAPS dependency graph and exact GENESIS 3×8 gate snapshot; namespaces separate; no execution authority or fabricated durations |
| Artifact Ownership & Interface Contract Mapping (Wave 9) | [AAPS-MI-009](research/AAPS-MI-009_artifact_ownership_interface_contract_mapping.md) | Scoped GENESIS episode-001 artifact catalog with producer/consumer/custodian/approval boundaries; source provenance and unresolved AAPS cycle mappings retained |
| GENESIS Evidence Fingerprint Audit | [verifier](integrations/genesis/verify_manifest_evidence.py) · [tests](integrations/genesis/test_verify_manifest_evidence.py) | SHA-256 inventory for each referenced file; manifest fingerprint; path traversal protection; CI verified (57 refs, 45 unique files, 0 missing) |
| GENESIS Adapter Contract Hardening | [adapter](integrations/genesis/read_only_adapter.py) · [tests](integrations/genesis/test_read_only_adapter.py) | Strict validation for source refs, rules, gate namespace/status and optional metadata; read-only boundary retained; regression coverage added |
| COMMONS TaskGraph Read-only Bridge | [adapter](integrations/commons_taskgraph_adapter.py) · [tests](integrations/test_commons_taskgraph_adapter.py) · [pinned dependency](integrations/commons-requirements.txt) | Translates explicit AAPS DAG inputs to COMMONS TaskGraph API pinned at `7e2020a`; deterministic topological validation; rejects unknown nodes, duplicate IDs/edges and cycles; no execution or run-history writes |
| COMMONS Runtime Integration CI | [workflow](../.github/workflows/aaps-commons-integration.yml) | Installs the pinned upstream commit and runs adapter tests against the real `taskgraph` package, in addition to isolated contract fakes |
| Quality Intelligence Reuse & Coverage Audit (Wave 10) | [AAPS-MI-010](research/AAPS-MI-010_quality_intelligence_reuse_coverage_audit.md) · [machine-readable coverage](architecture/quality_capability_coverage.v0.1.0.json) | Reuses GENESIS G0–G7/validator, POLYMATH proven-audit/evidence and SINGULYAR consent transport; identifies only unverified gaps; no duplicate QA engine |

## Связь с существующей архитектурой

Существующие обозначения C12, C13, C14, C16, C17, I74 и I75 рассматриваются как уже сформированный контекст проекта. Новые циклы и интерфейсы не получают статус утверждённых, пока не выполнены:
- сверка с полным Master Cycle Registry;
- анализ пересечений и зависимостей;
- определение владельцев артефактов и контрактов;
- проверка обратной совместимости;
- отдельное архитектурное утверждение.

## Структура

- `README.md` — паспорт AAPS и навигация.
- `DECISIONS.md` — журнал архитектурных решений.
- `research/` — исследовательские досье и доказательная база.
- `architecture/` — архитектурные спецификации, целевые модели, валидаторы и тесты; статус каждого документа указан отдельно (proposed ≠ canonical).
- `cycles/` — спецификации циклов после сверки реестра (пока не заполнено).
- `integrations/` — read-only адаптеры GENESIS и COMMONS TaskGraph; production execution остаётся запрещённым без отдельного контракта.

## Правило обновления

Каждый новый исследовательский этап фиксируется отдельным документом с датой, вопросом, источниками, уровнем доказательности, ограничениями, последствиями для AAPS и статусом предложений. После записи проверяется содержимое файла в GitHub. Нельзя заявлять о коммите или валидации без подтверждения GitHub.


## Production-list critique and alternatives — decision input

[AAPS-SOURCE-REVIEW-001](research/AAPS-SOURCE-REVIEW-001_production_list_critique_alternatives_decision_input.md) preserves the complete post-list review from `ПРОИЗВОДСТВО.txt` (source lines 2052–2776): every critique, alternative, addition, priority and repeated formulation. This is a decision-input dossier, **not an implementation mandate**. No candidate is automatically accepted or rejected; our own path is selected through evidence, comparison with existing mechanisms, owner decisions and bounded pilots.


## Emergent production architecture (proposed)

[Original 71-stage source inventory](source/PRODUCTION_INVENTORY_SOURCE_v1.txt) · [Target Production Cycle Blueprint v0.1.0](architecture/target_production_cycle.v0.1.0.md) · [machine-readable model](architecture/target_production_cycle.v0.1.0.json) · [schema](architecture/target_production_cycle.schema.v0.1.0.json) · [validator](architecture/validate_target_production_cycle.py) · [tests](architecture/test_validate_target_production_cycle.py) · [CI workflow](../.github/workflows/aaps-target-production-cycle.yml). This is a proposed, non-canonical target model; it preserves the 71-stage/1,585-position source inventory, 25 cross-cutting processes and G01–G16, creates no new cycle IDs, and grants no execution or production-write authority.

## Emergent production architecture

[Emergent Production Fabric v0.1.0](architecture/EMERGENT_PRODUCTION_FABRIC.v0.1.0.md) defines our own multi-center capability-graph approach: routes are generated for objectives and evidence, not copied from studio templates or fixed as one universal sequence. P00–P09 are descriptive navigation domains, not chronological phases.

[Normalized source-position registry](source/production_position_registry.v0.1.0.jsonl) · [registry manifest](source/production_position_registry.v0.1.0.manifest.json) · [source integrity validator](architecture/validate_source_position_registry.py) · [regression tests](architecture/test_source_position_registry.py). All 1,585 source positions have stable provenance IDs; normalization does not assess or adopt them.


[First-pass source-position semantic assessment ledger](source/production_position_assessment_ledger.v0.1.0.jsonl) · [schema](architecture/source_position_assessment.schema.v0.1.0.json) · [validator](architecture/validate_source_position_assessment_ledger.py) · [tests](architecture/test_source_position_assessment_ledger.py). Current coverage: 213/1,585 positions assessed (30 Stage 1, 20 Stage 2 research, 19 Stage 3, 42 Stage 8 character, 17 Stage 28 acting-intent, 23 Stage 29 key-pose, 37 Stage 30 motion-refinement and 25 cross-cutting positions); 1,372 remain. This ledger is separate from the immutable source registry, which remains UNASSESSED/UNASSIGNED. See [AAPS-MI-019](research/AAPS-MI-019_source_position_semantic_assessment_batch_001.md), [AAPS-MI-020](research/AAPS-MI-020_cross_cutting_process_semantic_assessment_batch_001.md) and [AAPS-MI-021](research/AAPS-MI-021_stage_2_research_semantic_assessment_batch_001.md) and [AAPS-MI-022](research/AAPS-MI-022_stage_8_character_identity_semantic_assessment_batch_001.md) and [AAPS-MI-023](research/AAPS-MI-023_stage_28_acting_intent_semantic_assessment_batch_001.md) and [AAPS-MI-024](research/AAPS-MI-024_stage_29_key_pose_blocking_semantic_assessment_batch_001.md) and [AAPS-MI-025](research/AAPS-MI-025_stage_30_motion_refinement_semantic_assessment_batch_001.md).

[Line-level critique candidate register](research/review_candidate_register.v0.1.0.jsonl) · [candidate register manifest](research/review_candidate_register.v0.1.0.manifest.json) · [candidate validator](architecture/validate_review_candidate_register.py) · [candidate tests](architecture/test_review_candidate_register.py). The register indexes 215 enumerated occurrences from the critique appendix (72 numbered + 143 bulleted). The append-only [semantic assessment ledger](research/review_assessment_ledger.v0.1.0.jsonl) now contains dispositions for all 215 indexed occurrences: 105 retain, 60 transform, 25 test, 17 defer and 8 not selected for this use case. Each record links to its immutable source candidate and now carries the exact source line and source-register Git blob SHA. The validator enforces one-to-one coverage, source identity/line consistency, one source snapshot, rationale, existing-mechanism mapping, uncertainty, reopening condition and the no-implementation/no-execution authority boundary. This completes first-pass disposition coverage; deeper atomization of compound prose and implementation pilots remain separate work. See [AAPS-MI-026 decision traceability audit](research/AAPS-MI-026_decision_traceability_evidence_chain_audit.md) and [AAPS-MI-018 readiness audit](research/AAPS-MI-018_emergent_fabric_implementation_readiness_audit.md). Validation: [assessment validator](architecture/validate_review_assessment_ledger.py) · [tests](architecture/test_review_assessment_ledger.py). The strengthened validator and regression suite passed in [workflow run 50360695844](https://github.com/rtynbirf/genesis-v05/actions/runs/50360695844): all validation steps and 56 tests succeeded.


## Candidate production-cycle studies (not registered in MCR)

- [F31 — Lip Sync & Dialogue Engine candidate v0.1.0](research/F31_lip_sync_dialogue_cycle_candidate.v0.1.0.md) — proposed integration boundary reusing FE-014, AU-015, ACT-020, CA-019, I74 and I75. This is a research candidate only: it is not a canonical MCR entry, grants no execution authority and does not imply F29/F30 are registered or implemented.


## GENESIS Emergence Narrative

[ENA architecture](../GENESIS/architecture/GENESIS-EMERGENCE-NARRATIVE-001.md) · [semantic overlay for all 1,585 source positions](source/emergence_narrative_registry_overlay.v0.1.0.json) · [validator](../GENESIS/wtie/emergence_narrative_engine.py) · [tests](../GENESIS/wtie/test_emergence_narrative_engine.py). GENESIS is defined as emergence and becoming, not a catalog. Twelve verbs are non-linear semantic operators, not mandatory stages. The source registry remains immutable and UNASSESSED; the overlay supplies proposed stage-level interpretation only.
