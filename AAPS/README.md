# AAPS — Animation Autonomous Production System

**Статус:** архитектурный проект; рабочая область и восемь авторских контрактов циклов созданы и проверяются CI; контракты имеют статус `AUTHORED_BASELINE`, не являются восстановленным оригинальным Master Cycle Registry, не канонизированы и не разрешают production execution без утверждения владельца.  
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
| Master Cycle Recovery operation | [AAPS-MCR-REC-003](research/AAPS-MCR-REC-003_master_cycle_recovery_operation_2026-12-17.md) | Distributed forensic recovery plan, evidence classes, workstreams, deliverables and production-safety boundaries |
| Master Cycle Recovery technical specification (TZ-001) | [AAPS-MCR-TZ-001](research/AAPS-MCR-TZ-001_master_cycle_recovery_and_canonical_reconciliation_2026-12-18.md) | Source authority, provenance, eight-cycle contract requirements, acceptance criteria and production-safety boundaries |
| Master Cycle Recovery roadmap (ROADMAP-001) | [AAPS-MCR-ROADMAP-001](research/AAPS-MCR-ROADMAP-001_master_cycle_recovery_2026-12-18.md) | P0–P3 phases, source-recovery workstreams, evidence gates, dependencies and definition of done |
| GENESIS Quality Evidence Adapter (MI-021) | [MI-021](research/AAPS-MI-021_genesis_quality_evidence_adapter_2026-12-18.md) · [adapter](integrations/genesis/quality_evidence_adapter.py) · [tests](integrations/genesis/test_quality_evidence_adapter.py) | Read-only parser for explicit report verdicts; unknown dialects remain UNKNOWN; CI step added |
| Machine-readable Cycle Contract Inventory (MI-022) | [MI-022](research/AAPS-MI-022_machine_readable_cycle_contract_inventory_2026-12-18.md) · [inventory](registry/cycle_contract_inventory.v0.1.0.json) · [validator](tools/validate_cycle_inventory.py) | 11 cycle records and 11 reconstructed non-executable edges; validator now checks dossier existence/path containment and graph acyclicity; 3 new regression tests; original contracts remain UNKNOWN |
| Quality Intelligence Reuse & Human Approval (MI-023) | [MI-023](research/AAPS-MI-023_quality_intelligence_reuse_and_human_approval_2026-12-18.md) · [reuse map](registry/quality_mechanism_reuse_map.v0.1.0.json) · [adapter](integrations/genesis/quality_evidence_adapter.py) | GENESIS remains QA authority; SINGULYAR owns consent-gated human communication and transport; AAPS is read-only evidence view; report SHA-256 binding, fail-closed totals reconciliation and real QC table parsing tested |
| Existing Quality Mechanisms & Ownership Map (MI-020) | [MI-020](research/AAPS-MI-020_existing_quality_mechanisms_evidence_ownership_map_2026-12-18.md) | GENESIS G0–G7, validator V01–V10, independent visual/audio QC and release provenance mapped; no duplicate QA engine proposed |
| SINGULYAR Human Communication working-pack assessment | [MI-018 communication assessment](research/AAPS-MI-018_singulyar_human_communication_reuse_assessment_2026-12-17.md) | Source-pinned v0.1 architecture and contract; local-only plaintext prototype; no E2EE or live transport |
| SINGULYAR human-review draft adapter (MI-019) | [MI-019](research/AAPS-MI-019_singulyar_human_review_adapter_implementation_2026-12-18.md) · [adapter](integrations/singulyar/human_review_adapter.py) · [input schema](contracts/aaps-review-event.v0.1.schema.json) | Deterministic local mapping to SINGULYAR object v0.1; draft-only, no consent or transport; nine dedicated unit tests passed in GitHub Actions run 50232046834 |
| P0 adapter verification execution report (MI-017) | [AAPS-MI-017](research/AAPS-MI-017_p0_adapter_verification_execution_report_2026-12-17.md) | Corrected CI passed on three heads; latest run 50152505116 verifies registry, pinned COMMONS integration, GENESIS adapter tests and compile; read-only boundary retained |
| Verified reuse registry & integration sequence | [AAPS-MI-016](research/AAPS-MI-016_verified_reuse_registry_and_integration_sequence_2026-12-17.md) · [machine-readable registry](architecture/reuse_registry.v0.1.0.json) | Source-pinned GENESIS, COMMONS and SINGULYAR owners, maturity, boundaries and P0–P2 integration sequence |
| SINGULYAR composition engine assessment | [AAPS-MI-013](research/AAPS-MI-013_singulyar_composition_engine_source_assessment_2026-12-17.md) | Exact composition.mjs blob recovered from rumu; non-normative design extension, capability schema and tests mapped; no AAPS authority assumed |
| SINGULYAR LADOM capability assessment | [AAPS-MI-012](research/AAPS-MI-012_singulyar_rumu_ladom_composition_capability_assessment_2026-12-17.md) | Verified LADOM local composition prototype on SINGULYAR/rumu; reuse assessment and explicit limitations |
| C12 Composition Design Engine recovery dossier | [C12 dossier](cycles/C12_composition_design_engine_recovery_dossier.md) | Chat-recovered acceptance statement; Crystal Composition Engine is historical reuse evidence only; original C12 contract remains UNKNOWN |
| C13 Camera & Cinematography recovery dossier | [C13 dossier](cycles/C13_camera_cinematography_recovery_dossier.md) | Chat-recovered ACCEPTED / LOCKED statement; original camera contract remains UNKNOWN |
| C14 Storyboard & Animatic recovery dossier | [C14 dossier](cycles/C14_storyboard_animatic_recovery_dossier.md) | Recovered scope and reported 16/12/13 specification counts; full operations and artifact contract remain UNKNOWN |
| C16 Visual Generation recovery dossier | [C16 dossier](cycles/C16_visual_generation_reve_recovery_dossier.md) | Chat-recovered ACCEPTED / LOCKED statement; original generation contract remains UNKNOWN |
| C17 Visual Bible recovery dossier | [C17 dossier](cycles/C17_visual_bible_recovery_dossier.md) | Chat-recovered ACCEPTED statement; machine contract reported DRAFT, not recovered |
| I74 Character Identity recovery dossier | [I74 dossier](cycles/I74_character_identity_recovery_dossier.md) | Recovered immutable identity laws and boundary with CI-021; original schema remains UNKNOWN |
| I75 Style Identity recovery dossier | [I75 dossier](cycles/I75_style_identity_recovery_dossier.md) | Recovered style laws; verbatim six-law text and thresholds remain UNKNOWN |
| F28 Layout & Scene Blocking recovery dossier | [F28 dossier](cycles/F28_layout_scene_blocking_recovery_dossier.md) | REGISTERED (reported); inputs/outputs reconstructed, original operations and acceptance remain UNKNOWN |
| F30 Facial Animation Engine v1.0 proposal | [F30 proposal](cycles/F30_facial_animation_engine_v1_0_proposal.md) | PROPOSED; chat-authored draft only, not accepted, not canonical, not executable |
| F32 Secondary Animation Engine v1.0 recovered specification | [F32 recovered spec](cycles/F32_secondary_animation_engine_v1_0_recovered_proposal.md) | Working-pack recovered; source asserts REGISTERED, canonical registration unverified; not executable |
| F33 Character FX Engine v1.0 recovered specification | [F33 recovered spec](cycles/F33_character_fx_engine_v1_0_recovered_specification.md) | Working-pack recovered; source asserts REGISTERED/L3, canonical registration unverified; not executable |
| Chat-recovered cycle decision & provenance ledger | [AAPS-MCR-REC-002](registry/AAPS-MCR-REC-002_chat-recovered_decision_ledger_2026-12-17.md) | Historical status statements and responsibility boundaries recovered from retained conversation; explicitly not canonical and not executable |
| Master Cycle Registry Reconstruction (partial, provenance-labelled) | [AAPS-MCR-REC-001](registry/AAPS-MCR-REC-001_master_cycle_registry_reconstruction_2026-12-17.md) | Восстановлены подтверждённые решения C12–C17/I74/I75 и F28; неизвестные поля явно отмечены; не заменяет оригинальный реестр |
| Cross-Repository Mechanism Discovery (Wave 3) | [AAPS-MI-003](research/AAPS-MI-003_cross_repository_mechanism_discovery_wave3.md) | Найдены доноры композиции возможностей, доверенной регистрации адаптеров, студии композиции и repo-delivery; reuse candidates, не утверждённые интеграции |
| Deep Audit: Task Graph, Orchestration & Animatic (Wave 4) | [AAPS-MI-004](research/AAPS-MI-004_taskgraph_orchestration_animatic_deep_audit.md) | COMMONS taskgraph уже закрывает generic DAG math; SINGULYAR animatic — прототип; orchestration external; reuse boundaries and no-duplicate rules |
| Ecosystem Capability & Integration Map (Wave 5) | [AAPS-MI-005](research/AAPS-MI-005_ecosystem_capability_integration_map.md) | Инвентаризация 91 репозитория; 22 targeted tree inspections; карта владельцев, возможностей, границ и приоритетов; не утверждает интеграции |
| Integration Contract & Adapter Engineering (Wave 6) | [AAPS-MI-006](research/AAPS-MI-006_integration_contract_adapter_engineering.md) | Первый read-only GENESIS observation adapter и contract tests; COMMONS adapter остаётся спецификацией до pinning и runtime verification |
| Runtime Verification & First End-to-End Integration (Wave 7) | [AAPS-MI-007](research/AAPS-MI-007_runtime_verification_first_end_to_end_integration.md) | GENESIS manifest 3×8 gate contract checked; COMMONS pinned to full commit; adapter metadata-loss corrected; clean-checkout runtime remains open |
| Production Dependency Graph & Cross-System Data Flow (Wave 8) | [AAPS-MI-008](research/AAPS-MI-008_production_dependency_graph_cross_system_data_flow.md) | Provenance-labelled partial AAPS dependency graph and exact GENESIS 3×8 gate snapshot; namespaces separate; no execution authority or fabricated durations |
| Original MCR Source Search (Wave 11) | [AAPS-MI-011](research/AAPS-MI-011_original_registry_source_search_2026-12-17.md) | Expanded repository README, branch and commit-history reconnaissance; exact non-canonical lookalikes and search limitations recorded |
| Artifact Ownership & Interface Contract Mapping (Wave 9) | [AAPS-MI-009](research/AAPS-MI-009_artifact_ownership_interface_contract_mapping.md) | Scoped GENESIS episode-001 artifact catalog with producer/consumer/custodian/approval boundaries; source provenance and unresolved AAPS cycle mappings retained |
| AAPS Cycle Contract Gap Analysis (Wave 10) | [AAPS-MI-010](research/AAPS-MI-010_cycle_contract_gap_analysis.md) | Cycle-to-artifact names and known responsibilities reconciled against MI-009; exact canonical schemas, optionality, validation and AAPS↔GENESIS mappings remain explicitly unresolved |

| Verified Quality & Human-Communication Reuse Map (MI-015) | [AAPS-MI-015](research/AAPS-MI-015_verified_quality_and_communication_reuse_map_2026-12-17.md) | Source-verified GENESIS G0–G7, SINGULYAR Adapter OS / consent contract, COMMONS TaskGraph ownership; reuse boundaries and verification gates; no live integration |
| GENESIS / RUMU working-pack ingestion (MI-014) | [AAPS-MI-014](research/AAPS-MI-014_working_pack_ingestion_and_reuse_assessment.md) | Uploaded F31 proposal, PR #259 audit and RUMU Visual Bible assessed with source maturity, project ownership and reuse boundaries preserved |
| Existing Integration Verification & Architecture Consolidation (MI-018) | [AAPS-MI-018](research/AAPS-MI-018_existing-integration-verification-and-architecture-consolidation_2026-12-17.md) | Consolidates existing GENESIS/COMMONS/SINGULYAR owners and adapters; records GitHub Actions approval gate; no runtime test claims |
| F31 Provider Interface Contract Gap Analysis (MI-017) | [AAPS-MI-017](research/AAPS-MI-017_F31_interface_contract_gap_analysis_2026-12-17.md) | Source-grounded provider readiness matrix and F31 schema gaps; reuse-only, no runtime edges or production authority |
| GENESIS / RUMU source package manifest | [Source manifest](source_artifacts/genesis-rumu-working-pack-2026-12-17/README.md) | Archive/member SHA-256 provenance recorded; original proposals are not promoted to canonical contracts |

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
- `architecture/` — архитектурные baseline и графы; исполняемая производственная схема пока не утверждена.
- `contracts/` — evidence-labelled каталоги артефактов и интерфейсных границ.
- `cycles/` — спецификации циклов после сверки полного реестра (пока не заполнено).
- `integrations/genesis/` — read-only нормализатор наблюдений GENESIS; не меняет исходный pipeline и не подтверждает signoff.
- `integrations/commons_taskgraph/` — read-only адаптер к закреплённой версии COMMONS; анализирует только явно переданный граф, не исполняет задачи и не утверждает выпуск.
- `tools/` — валидаторы реконструированных реестров и контрактов.

## Правило обновления

Каждый новый исследовательский этап фиксируется отдельным документом с датой, вопросом, источниками, уровнем доказательности, ограничениями, последствиями для AAPS и статусом предложений. После записи проверяется содержимое файла в GitHub. Нельзя заявлять о коммите или валидации без подтверждения GitHub.

## Working-pack intake — 2026-12-17

The `GENESIS_RUMU_AAPS_working_pack_2026-12-17.zip` was ingested as provenance-labelled research records. These are not canonical cycle approvals or production authorization:

- [F31 Lip Sync & Dialogue Engine v1.0 — intake](research/intake/F31_lip_sync_dialogue_engine_v1.0_intake.md) — PROPOSED; reuse-first adapter candidate, not an approved MCR cycle.
- [RUMU Visual Bible v1.1 — integration record](research/intake/RUMU_visual_bible_v1.1_integration_record.md) — project-owned proposal; consolidated RUMU bible remains semantic authority.
- [SINGULYAR PR #259 — dated read-only audit](research/audits/SINGULYAR_PR259_read_only_audit_2026-12-17.md) — historical evidence snapshot, not live status.
- [ADR-014 — intake boundaries](decisions/AAPS-ADR-014_working_pack_intake_boundaries.md) — ownership, provenance and non-execution constraints.

Source bundle SHA-256: `ca6968f259066dada8650bd9cc61bf54739192d234abcc655bae7ab0352cada7`. The repository records are scoped intake/integration records, not byte-identical copies of the source files. No production execution, merge, release approval or MCR promotion was performed.


## Authored cycle contract baseline v1.0

The eight recovery dossiers remain historical evidence. The following eight contracts are newly authored AAPS design baselines, not recovered originals, and require owner ratification before production use:

- [C12 — Composition Design](contracts/cycles/C12_composition_design_v1.0.md)
- [C13 — Camera & Cinematography](contracts/cycles/C13_camera_cinematography_v1.0.md)
- [C14 — Storyboard & Animatic](contracts/cycles/C14_storyboard_animatic_v1.0.md)
- [C16 — Visual Generation & Asset Production](contracts/cycles/C16_visual_generation_v1.0.md)
- [C17 — Visual Bible & Canon Registry](contracts/cycles/C17_visual_bible_v1.0.md)
- [I74 — Character Identity](contracts/cycles/I74_character_identity_v1.0.md)
- [I75 — Style Identity](contracts/cycles/I75_style_identity_v1.0.md)
- [F28 — Layout & Scene Blocking](contracts/cycles/F28_layout_scene_blocking_v1.0.md)

Machine-readable registry: [authored_cycle_contract_registry.v1.0.0.json](registry/authored_cycle_contract_registry.v1.0.0.json). JSON Schema: [aaps-cycle-contract-registry.v1.0.0.schema.json](contracts/aaps-cycle-contract-registry.v1.0.0.schema.json).

Design basis: W3C PROV-DM provenance, SLSA artifact provenance and JSON Schema Draft 2020-12. Dependencies remain non-executable until ratification and adapter conformance. Production is disabled in this baseline.


## Operating quality and delivery control

- [AAPS-OPS-001 — Execution Quality, Time & Cost Control](operations/AAPS-OPS-001_execution_quality_time_cost_control_v1.0.md) — proposed assistant/team self-audit, definition of done, evidence rules, bounded timeboxes, stop conditions and three independent progress measures. Draft standard; requires owner ratification.
