# AAPS-MI-018 — Аудит готовности Emergent Production Fabric и реального анимационного пилота

**Дата наблюдения:** 2026-12-18  
**Статус:** READ-ONLY ENGINEERING AUDIT / FINDINGS RECORDED / NO RUNTIME AUTHORITY  
**Проверенный PR:** [#98](https://github.com/rtynbirf/genesis-v05/pull/98)  
**Проверенный HEAD на момент аудита:** `0b25ebf40d24e24c3a96c195163835b5bb3b5644`  
**База PR:** `9e351f50ccf54b8e23d96a0b6a8412d26a0e9b2c`

## 1. Назначение и границы

Проверить, что уже существует в GENESIS/AAPS/COMMONS и производственном контуре «А ПОЧЕМУ?», отделить работающие механизмы от описанных архитектурных намерений, установить фактический статус разбора исходных материалов и определить, что именно ещё требуется для генерации альтернативных производственных маршрутов и проверки на настоящей анимации персонажей.

Это ограниченный аудит файлов, Git-дерева, PR-метаданных и результатов GitHub Actions. Он не является полным аудитом всех 91 репозитория аккаунта, лицензий, всех runtime-систем или художественного качества готовых роликов. В этой волне не запускались Blender/рендер, не выполнялась локальная сборка и не изменялись производственные артефакты GENESIS.

Ни один вывод этого документа не утверждает каноническую архитектуру, не создаёт новый цикл MCR и не предоставляет право записи или исполнения в production.

## 2. Состояние PR #98

На проверенном HEAD PR открыт, не слит, GitHub сообщает mergeable=true. Ветка опережает main на 104 коммита и не отстаёт от базы. В PR — 24 изменённых файла, 9 591 добавление и 13 удалений.

На более раннем HEAD `486b801e0a230dacdd0f19150767dd7cdf3c61d7` наблюдались успешные прогоны:
- [50353638798](https://github.com/rtynbirf/genesis-v05/actions/runs/50353638798) — self-test agent PR gate успешен; отдельная job agent-pr-gate была skipped.
- [50353638974](https://github.com/rtynbirf/genesis-v05/actions/runs/50353638974) — проверка blueprint, исходного реестра, critique register и регрессионных тестов успешна.

Однако это не текущий HEAD. Для актуального SHA `0b25ebf40d24e24c3a96c195163835b5bb3b5644` GitHub вернул:
- [50354062028](https://github.com/rtynbirf/genesis-v05/actions/runs/50354062028) — action_required, jobs не созданы;
- [50354062170](https://github.com/rtynbirf/genesis-v05/actions/runs/50354062170) — action_required, jobs не созданы.

Следовательно, корректный статус: предыдущая ревизия прошла проверки; текущая ревизия ещё не имеет подтверждённого свежего CI PASS. Обходить требование GitHub Actions approval или объявлять старый прогон проверкой нового SHA нельзя.

## 3. Что уже существует — повторно не строить

### 3.1 GENESIS: производственные артефакты и проектная приёмка

GENESIS уже владеет конкретным производством «А ПОЧЕМУ?»: сценариями EP001–EP003, раскадровками, модельными листами, голосовыми дублями, звуковыми партитурами, аниматиками, мастерами, QC-отчётами, release manifests и воротами G0–G7.

AAPS уже имеет read-only путь наблюдения GENESIS:
- `AAPS/integrations/genesis/read_only_adapter.py`;
- `verify_manifest_evidence.py`;
- `build_aaps_snapshot.py`;
- версионированную JSON Schema и CI-публикацию снимка.

Для run [50265428925](https://github.com/rtynbirf/genesis-v05/actions/runs/50265428925) зафиксированы 3 продукта, 24 записи ворот, 57 evidence-ссылок, 45 уникальных существующих файлов и 0 отсутствующих/пустых ссылок. GENESIS остаётся владельцем производственных состояний и verdicts. Снимок AAPS — наблюдение и агрегация, а не новая система приёмки.

### 3.2 COMMONS: общая математика графов

В COMMONS уже есть TaskGraph, закреплённый на commit `7e2020a686d4e167aefd5b1be296558574d8091d`. AAPS имеет адаптер `AAPS/integrations/commons_taskgraph_adapter.py` и contract tests. Проверка реального upstream-пакета прошла в [run 50244597409](https://github.com/rtynbirf/genesis-v05/actions/runs/50244597409).

Адаптер строит граф из явно переданных узлов и зависимостей, проверяет ID/числа/циклы и возвращает topological order. Он не запускает задачи, не пишет историю COMMONS и не назначает производственные полномочия.

**Следствие:** новый универсальный DAG solver или второй generic scheduler в AAPS не нужен. Следующий механизм должен быть AAPS-специфичным слоем постановки цели, ограничений, контрактов артефактов и генерации кандидатов маршрута, использующим COMMONS для соответствующей графовой математики.

### 3.3 Другие существующие владельцы

Текущая карта повторного использования уже фиксирует:
- GENESIS — проектные ворота, производственные артефакты и приёмка;
- COMMONS — generic TaskGraph;
- POLYMATH OS — execution/runtime и proven-audit; повторное использование требует проверки разрешений, runtime и лицензий;
- SINGULYAR — human-intent/consent transport patterns; это не визуальный QA и не производственный исполнитель;
- AAPS — межсистемное сопоставление, анимационные контракты и анализ влияния изменений там, где подтверждён собственный пробел.

Это зафиксировано в `AAPS-MI-012` и `ecosystem_capability_reuse_map.v0.1.0.json`. Карта ограничена проверенными источниками и не доказывает отсутствие механизмов во всём аккаунте.

### 3.4 Уже существующие AAPS-модели

До нового EPF уже были созданы:
- реконструкция MCR с 10 cycle entries и 18 provenance-labelled dependency edges; это не канонический MCR;
- production dependency graph с `execution_authority=false` и `scheduling_enabled=false`;
- cycle/artifact coverage для EP001–EP003;
- GENESIS EP001 и EP002 artifact/gate reconciliation;
- ecosystem capability reuse map;
- research-to-runtime readiness;
- quality capability coverage;
- исследования NAR-022, WM-012/WLD-023, MO-013, AU-015, ED-016, RI-017, FE-014, CA-019, ACT-020, CI-021, VFX-018 и PROD-024.

Эти документы — существующая база для сверки и переиспользования. Их нельзя автоматически считать исполняемыми движками: исследовательская спецификация, карта и runtime-механизм — разные состояния доказательности.

## 4. Фактический статус исходных материалов

На текущем HEAD проверены машинно-читаемые реестры:

| Материал | Фактическое состояние |
|---|---:|
| Исходные производственные позиции | 1 585 уникальных ID; все UNASSESSED/UNASSIGNED |
| Вхождения критики/рекомендаций | 215 уникальных ID; все CAPTURED_NOT_ASSESSED в source register |
| Отдельный semantic assessment ledger | 55 уникальных оценок: REV-ITEM-0001…REV-ITEM-0055 |
| Остаток без semantic assessment | 160 |

Распределение 55 оценок: retain — 18; transform — 19; test — 10; defer — 3; not_selected_for_this_use_case — 5.

Все 55 записей имеют atomic ideas, собственное решение, связь с существующими механизмами, основание, неопределённость и условие пересмотра. Все имеют `implementation_status=NOT_IMPLEMENTED_BY_THIS_ASSESSMENT` и authority `ASSESSMENT_PROPOSAL_ONLY`. Поэтому disposition не равен внедрению, утверждению цикла или производственному разрешению.

Важно различать:
- `review_candidate_register` — неизменяемый индекс происхождения; его статус CAPTURED_NOT_ASSESSED означает, что индекс сам по себе не принимает решений;
- `review_assessment_ledger` — отдельная семантическая оценка части индексированных пунктов.

Документация отстала от данных: ADR-024 всё ещё описывает первую партию из 21 записи, README также говорит о первых 21, а описание PR не сообщает о текущих 55 оценках. Эти записи истории не нужно переписывать задним числом; текущее состояние фиксируется датированным addendum.

Все 1 585 исходных позиций остаются неоценёнными. Наличие стабильных ID и source-line provenance не является семантическим анализом назначения, применимости, зависимостей или владельца.

## 5. EPF: архитектура есть, генератора маршрутов ещё нет

`EMERGENT_PRODUCTION_FABRIC.v0.1.0.md` задаёт правильную целевую форму: многoцентровый граф возможностей, objective-specific routes, альтернативы, ветвление, параллельность, слияния, циклы пересмотра, артефакты, доказательства и обучение на фактических результатах.

Но в проверенном PR EPF пока описан как архитектура. В репозитории обнаружены:
- target blueprint JSON/Schema;
- валидаторы сохранности исходных позиций и критики;
- валидатор и регрессионные тесты assessment ledger;
- read-only адаптер COMMONS TaskGraph;
- существующие графы зависимостей и карты покрытия.

Не обнаружен реализованный AAPS route synthesizer, который по цели, состоянию, ограничениям и реестру возможностей создаёт несколько альтернативных исполнимых *плановых* графов, сравнивает их по явно заданным критериям и сохраняет причины выбора/отклонения. Не обнаружен и runtime scheduler EPF. Это не упрёк к PR: в нём прямо заявлено, что runtime не развёртывается. Это следующий отдельный инженерный этап, а не уже существующая функция.

Минимальная граница будущего генератора:
1. вход — цель, критерии наблюдаемого результата, ограничения, версии артефактов, известные зависимости и доступные capability contracts;
2. выход — несколько candidate route graphs с provenance, неизвестными, стоимостью/риском/обратимостью и необходимыми проверками;
3. графовая математика — через COMMONS adapter, без копирования solver;
4. выбор — по приоритетам владельца и Pareto trade-offs, не через скрытый универсальный score;
5. запуск — вне области первого генератора; план не равен разрешению на исполнение.

## 6. Реальная анимация: текущий пилот ещё не доказывает персонажную анимацию

В производственном дереве `GENESIS/production/apo-chemu` обнаружено 138 файлов. Есть модельные листы персонажей, сценарии, раскадровки, голосовые дорожки, аудио, аниматики и готовые MP4 masters EP001/EP002.

Однако проверенный механизм `scripts/real_video_engine.py` описывает и реализует иной тип результата:
- ART генерирует отдельные keyframe images через T2I;
- кадры увеличиваются и помещаются в арт-кэш с SHA-256;
- ASSEMBLE использует looped still images, `zoompan` и `xfade`;
- аудио/голоса сводятся отдельно по утверждённым таймингам;
- VERIFY проверяет видеофайл, технические параметры и QC.

Отчёт EP002 описывает 11 ключевых кадров для восьми сцен и 260-секундный animatic. В просмотренном production subtree не найдено файлов сцен/риггинга в форматах .blend, .fbx, .usd/.usda/.usdc, .abc, .gltf/.glb или BVH. Это ограниченный вывод по данному дереву, а не утверждение обо всех внешних инструментах или хранилищах.

Имеющиеся MP4 — реальные произведённые видеоартефакты, но их наличие не доказывает движение персонажей, актёрскую анимацию, контакт, взаимодействие с объектами или непрерывность пространственной сцены. Текущая проверка подтверждает качественную сборку аниматика/мастера из изображений и звука, а не полноценное производство анимированной сцены с персонажным acting.

Это главный разрыв между нынешним production baseline и будущим пилотом AAPS. Его нельзя закрыть переименованием аниматика в animation.

## 7. Следующие инженерные действия

1. **Зафиксировать актуальное состояние PR и CI.** Сохранить distinction между старым успешным SHA и текущим action_required; не клеймить PASS до свежего запуска на точном HEAD.
2. **Синхронизировать описания с ledger.** Добавить датированное уточнение: 55/215 оценены, 160 остаются без semantic assessment; обновить README и PR description, не переписывая исторический текст ADR-024.
3. **Продолжить семантический разбор 160 оставшихся review candidates.** Составные предложения атомизировать; повторы и конфликты связывать, а не удалять; каждую идею сопоставлять с существующим механизмом, пробелом, альтернативой, доказательством и reopening condition.
4. **Начать семантическую оценку 1 585 source positions.** Для каждой позиции выяснять функцию, условия применимости, владельца, входы/выходы, зависимости, доказательства и пересечения. Не превращать реестр в универсальный checklist.
5. **Спроектировать AAPS route-synthesis contract поверх имеющихся систем.** Использовать GENESIS snapshot, AAPS coverage/reuse maps и COMMONS TaskGraph; не создавать дублирующие реестры, evidence engines или generic DAG solver.
6. **Начать узкий реальный animation pilot параллельно с разбором материалов.** Выбрать короткую сцену с двумя или более персонажами, ясным намерением, жестом/реакцией, пространственным контактом и непрерывностью идентичности. Сравнить как минимум два materially different production routes. Оценивать фактическое движение и acting, а не только красивый still или монтажный zoom.
7. **Возвращать результаты пилота в архитектуру.** Измеренные трудности должны менять capability contracts, граф зависимостей, readiness, проверку и саму модель EPF; система должна уметь предложить изменение собственной архитектуры.

## 8. Вывод

GENESIS уже содержит реальную производственную инфраструктуру, а AAPS — read-only интеграции, реестры, карты владельцев и исследования. Поэтому начинать с нуля нельзя.

EPF пока является архитектурным описанием, а не генератором маршрутов. 55 из 215 review candidates уже семантически оценены, 160 ожидают разбора; 1 585 исходных позиций всё ещё не оценены. Производственный контур умеет выпускать видео и проверять его, но просмотренные доказательства пока не подтверждают полноценную персонажную анимацию с acting и взаимодействием.

Следующая работа должна одновременно закрывать эти три разрыва: семантика источников, реальный route synthesizer поверх существующих владельцев и короткий пилот настоящей анимации. Никакая из этих задач не требует слияния PR #98 или преждевременного объявления EPF каноном.

---
**Evidence boundary:** repository files and GitHub API observations named above; PR/CI states are tied to the exact SHA and run IDs stated in this document. This report does not authorize production writes, release, approval or task execution.


## 9. Progress addendum — full enumerated critique assessment (2026-12-18)

After the audit snapshot above, the append-only semantic assessment ledger was extended from 55 to **215 unique assessments**, covering every ID in `review_candidate_register.v0.1.0.jsonl` (215 source candidates; no missing or extra IDs on comparison).

| Disposition | Count |
|---|---:|
| retain | 105 |
| transform | 60 |
| test | 25 |
| defer | 17 |
| not selected for this use case | 8 |

All 215 entries retain `NOT_IMPLEMENTED_BY_THIS_ASSESSMENT` and `ASSESSMENT_PROPOSAL_ONLY`; this is complete first-pass decision coverage, not implementation, canonical approval or production execution. Compound source prose may still need finer semantic atomization, explicit links among repeated/conflicting candidates, and bounded validation pilots. The original source candidate register and the historical counts in sections 2 and 4 are preserved as observations from the earlier audit snapshot.

The ledger is validated structurally against the source candidate IDs by `AAPS/architecture/validate_review_assessment_ledger.py`, with regression tests in `test_review_assessment_ledger.py`; the AAPS target-production workflow invokes both. On current PR HEAD `962e1c0de28334da25c19163ba6df39be26e9d40`, GitHub Actions returned `action_required` for runs [50354695665](https://github.com/rtynbirf/genesis-v05/actions/runs/50354695665) and [50354695641](https://github.com/rtynbirf/genesis-v05/actions/runs/50354695641); both returned no jobs. Therefore no fresh CI PASS is claimed for this HEAD. The PR remains open, unmerged and mergeable.

The real-animation gap identified in this audit remains unchanged by the assessment ledger: source review is now fully dispositioned, but no character-animation pilot is thereby produced or verified. The next proof must be an actual rendered animated scene with character performance, interaction and continuity, not a renamed animatic or still-image zoom/pan assembly.


## 10. Latest branch and CI observation (2026-12-18)

This addendum supersedes the older PR/CI snapshot in sections 2 and 9 for the branch state observed here; those earlier observations remain in place as historical evidence.

- Observed PR #98 HEAD: `4f172e8ef4662be3f858b58cc4415b2441dbd482`.
- PR state: OPEN, UNMERGED, mergeable=true; 122 commits ahead of main, 0 behind; 25 changed files, 9,941 additions, 13 deletions.
- Current-HEAD workflow runs [50354907989](https://github.com/rtynbirf/genesis-v05/actions/runs/50354907989) and [50354907999](https://github.com/rtynbirf/genesis-v05/actions/runs/50354907999) returned `action_required` and no jobs. No CI PASS is claimed for this HEAD.
- Latest completed AAPS validation evidence is [run 50354645050](https://github.com/rtynbirf/genesis-v05/actions/runs/50354645050) on the earlier HEAD `c47df8e42f9b03550336db4105a7d57b6b28e352`: all four validators passed, including 1,585 source-position checks, 215 review-candidate checks and 215 assessment-ledger checks; all 31 regression tests passed.
- Agent PR-gate self-test [50354644910](https://github.com/rtynbirf/genesis-v05/actions/runs/50354644910) passed on that same earlier HEAD; its separate `agent-pr-gate` job was skipped.
- Semantic assessment coverage remains 215/215, with all entries `NOT_IMPLEMENTED_BY_THIS_ASSESSMENT` / `ASSESSMENT_PROPOSAL_ONLY`. All 1,585 source production positions remain unassessed.

The next required verification is a normal approved CI run against the exact current HEAD. No approval gate is bypassed, and PR #98 remains open and unmerged.


## 12. Source-position semantic assessment — first batch (2026-12-18)

The first 30 of 1,585 source positions have now been assessed in a separate append-only ledger: SRC-POS-0001..SRC-POS-0030 (Stage 1, original lines 22–51). The immutable source-position registry itself remains unchanged and continues to report all records as UNASSESSED/UNASSIGNED; the separate assessment ledger is the only place where the first-pass dispositions live. 1,555 positions remain to be assessed.

The batch identified a concrete model issue: the target blueprint's production_modes list mixes product form, distribution context and production technique. These dimensions should be separated; a production method should remain a candidate route, not a mandatory early lock. It also mapped project intake, goals, audience, delivery, constraints, resources, team/authority, task planning, versioning, storage, approvals, quality, changes and acceptance to existing GENESIS, COMMONS and AAPS mechanisms. No duplicate generic task manager, version engine, approval engine or QA engine is proposed.

The ledger is protected by a new schema, validator and regression tests; the AAPS workflow now invokes them. A manual structural check in this session confirmed 30 unique IDs, matching source numbers/lines, matching Git blob SHA and no invalid relationships. A fresh CI PASS for the new validator is not yet available at the time of this addendum. Full rationale and evidence mapping: [AAPS-MI-019](AAPS-MI-019_source_position_semantic_assessment_batch_001.md).


## 13. Cross-cutting source-position assessment — second batch (2026-12-18)

A further 25 positions, SRC-POS-1561..1585, have been assessed. The separate ledger now covers 55/1,585 source positions (30 Stage 1 + 25 cross-cutting); 1,530 remain. The immutable source registry remains unchanged and still marks all source positions UNASSESSED/UNASSIGNED.

The cross-cutting review confirmed existing owners for character identity, visual bible, Git/versioning, QA, technical validation, change logs, dependencies, approvals, documentation, integrity, regression and reporting. These should be reused rather than rebuilt. Backup/restore and live render/compute performance telemetry remain GAP_UNVERIFIED; cost, schedule, rights, cross-project asset lifecycle and event/knowledge integration remain partial. These are evidence gaps, not claims that no solution exists anywhere.

Full rationale and evidence mapping: [AAPS-MI-020](AAPS-MI-020_cross_cutting_process_semantic_assessment_batch_001.md). The source assessment schema/validator/tests now cover null-stage cross-cutting records and reject self-referential semantic links. New assessment records remain proposal-only; no production authority changes.


## 14. Stage 2 research semantic assessment (2026-12-18)

A further 20 source positions, SRC-POS-0031..0050, have been assessed. The cumulative source-position ledger now contains 75/1,585 assessments: 30 Stage 1, 25 cross-cutting and 20 Stage 2 research positions; 1,510 remain. The source registry remains unchanged and all 1,585 source records retain UNASSESSED/UNASSIGNED.

The review confirmed existing GENESIS science cards, science-safety review, visual/audio reference artifacts and AAPS research-intelligence studies. It also kept audience study, trend/competitor analysis and rights/license clearance conditional or unverified; reference presence is not rights clearance. Research-to-creative handoff should be bidirectional and evidence-linked, not a one-way mandatory phase. Detailed findings: [AAPS-MI-021](AAPS-MI-021_stage_2_research_semantic_assessment_batch_001.md).


## 15. Stage 8 character identity/design semantic assessment (2026-12-18)

A further 42 positions, SRC-POS-0171..0212, have been assessed. The cumulative source-position ledger now contains 117/1,585 assessments: 30 Stage 1, 25 cross-cutting, 20 Stage 2 research and 42 Stage 8 character positions; 1,468 remain. The source registry remains unchanged and all 1,585 source rows remain UNASSESSED/UNASSIGNED.

The review confirmed substantial GENESIS character documentation (character bible, five character metadata records, model-sheet spec/index, wardrobe system, visual canon and cast lineup) and AAPS research in acting, motion, rigging, facial animation and narrative intelligence. It also found a status conflict: CHARACTER_BIBLE and per-character metadata indicate approved/canon, while MODEL_SHEETS_INDEX marks all five model sheets PROPOSED. AAPS preserves this for GENESIS owner resolution. Rear views, expression rows, action poses and mouth/phoneme sheets are marked pending; static references do not prove rigged animation or continuous acting. Full findings: [AAPS-MI-022](AAPS-MI-022_stage_8_character_identity_semantic_assessment_batch_001.md).


## 16. Stage 28 acting-intent semantic assessment (2026-12-18)

A further 17 positions, SRC-POS-0629..0645, have been assessed. The cumulative source-position ledger now contains 153/1,585 assessments: 30 Stage 1, 25 cross-cutting, 20 Stage 2 research, 42 Stage 8 character and 17 Stage 28 acting-intent positions; 1,432 remain. The source registry remains unchanged.

The key boundary is ACT-020 CAB for dramatic/behavioral intent and MO-013 MBP for motion design/execution, with CA-019 rigging and FE-014 facial performance remaining separate owners. A generic Animation Brief should link these contracts rather than create a third overlapping system. GENESIS animatic evidence is not treated as proof of full acting animation. Full rationale: [AAPS-MI-023](AAPS-MI-023_stage_28_acting_intent_semantic_assessment_batch_001.md).


## 17. Stage 29 key-pose/blocking semantic assessment (2026-12-18)

A further 23 positions, SRC-POS-0646..0668, have been assessed. The cumulative source-position ledger now contains 176/1,585 assessments: 30 Stage 1, 25 cross-cutting, 20 Stage 2 research, 42 Stage 8 character, 17 Stage 28 acting-intent and 23 Stage 29 key-pose positions; 1,409 remain. The source registry remains unchanged.

The review reused GENESIS storyboard/composition/silhouette and G0–G7 approval ownership, and mapped key poses, timing, spacing, pauses and accents to the proposed MO-013 MBP. The current still/keyframe animatic is not a character blocking playblast; a real rig/puppet and scene timeline are still required. Full findings: [AAPS-MI-024](AAPS-MI-024_stage_29_key_pose_blocking_semantic_assessment_batch_001.md).


## 18. Stage 30 motion-refinement semantic assessment (2026-12-18)

A further 37 positions, SRC-POS-0669..0705, have been assessed. The cumulative source-position assessment ledger now contains **213/1,585 unique source positions**: 30 Stage 1, 20 Stage 2 research, 19 Stage 3, 42 Stage 8 character, 17 Stage 28 acting-intent, 23 Stage 29 key-pose, 37 Stage 30 motion-refinement and 25 cross-cutting positions. **1,372 remain unassessed.** The immutable source registry remains unchanged; every source row still retains its original UNASSESSED/UNASSIGNED state. The separate assessment ledger contains first-pass proposals only.

Stage 30 covers in-between poses, connecting motion, interpolation, motion curves, timing, spacing, animation principles, body-part channels, walk/run/jump/fall/turn, gestures/reactions/emotional transitions and motion QA. The 12 animation principles are tools selected for a character, action, style and audience, not a mandatory checklist or fixed sequence. Body channels are capabilities of the chosen rig/route, not separate AAPS subsystems.

Ownership remains distributed: GENESIS owns character identity, visual style and staging; ACT-020 owns behavioral intent; MO-013 proposes motion design/execution; CA-019 researches rigging/deformation/IK; FE-014 researches facial performance. The inspected GENESIS still/keyframe animatic does not prove rigged in-betweening, body-part controls, verified action cycles, finger/hair rigging or continuous character acting. Physical believability and smoothness remain conditional on style and intent; intentional holds, sharp beats, abstraction and exaggerated movement must not be “corrected” into generic realism.

Detailed evidence and disposition: [AAPS-MI-025 — Stage 30 motion refinement](AAPS-MI-025_stage_30_motion_refinement_semantic_assessment_batch_001.md). This batch does not implement motion refinement, approve an animation route or authorize production execution.
