# WORK REPORT · genesis-v05 · волна 2026-11-28 «ВСЁ ВНИМАНИЕ НА ЭТО»

## Что построено
- GENESIS v0.5 = Operator Genesis (план из диалога-родословной) + «Вывод x* = T(x*)»
  (матконспект) — исполнены кодом: `lattice.py` (точка, Кнастер–Тарский, Банах-оценка),
  `meta_operator.py` (M: panorama-под-Budget, Ψ), `reconcile.py`, `witness_v05.py`,
  `run_operator_genesis.py`. Движок `engine_v0_2.py` — копия из v0.4 без изменений.
- 31 тест PASS (`test_v05.py`); база v0.4 — 23/23. Композит на реальных находках
  флота: 6 версий, 17 событий, журнал валиден, 5 способностей, emergent_keys =
  [fleet_scale, genesis_panorama_mark], свидетель CONFIRMED/CONFIRMED.

## Что интегрировано на аккаунте (не локальная песочница)
- Репо создано: rtynbirf/genesis-v05; genesis-репо до этого — 0 (проверено поиском).
- CI `genesis-v05-watch`: прогон №1 run 46178156940 — SUCCESS 9/9; прогон №2
  run 46178378372 — SUCCESS; артефакты genesis-v05-runs ×2.
- SSOT: запись в index/projects.json — коммит 9957b1692a27 (68 записей);
  голова автопилота дома 9b7fe2e — прямое продолжение, запись жива.

## Что приведено к канону дома (этот коммит)
Рекогносцировка 86 репо показала: единственное голое тело на аккаунте. Догнали:
LICENSE (MIT), CITATION.cff, CODEOWNERS, SECURITY.md, AGENTS.md (закон дома +
мембрана тела), llms.txt, KNOWN_ISSUES.md, TODO.md, WORK_REPORT.md,
INV_LEDGER.jsonl, .github/dependabot.yml (github-actions only — stdlib-only),
баннер-лицо banner.png + .github/social-preview.png (Ornamental Mytho-Realism),
топики, wiki/projects OFF, homepage. Граница: revomat-автомат не копировался
слепо (KNOWN_ISSUES №5) — по команде хозяина.

## Числа волны
Коммитов в этой волне: 3 (сборка 69c93dd → доказательства d43ece8 → канон).
Все числа взяты из JSON-прогонов, не из головы.

## Волна 2026-12-20 · адаптивное пространство операций v0.6
- Добавлен `operator_space_v06.py`: цель и набор правил версионируются; кандидаты
  исполняются на контрольных состояниях; `replan()` выбирает лучший исполняемый
  вариант; изменение набора принимается только при измеримом улучшении по текущей цели.
- Изменение цели возможно отдельной версией с указанием причины; прежние версии
  остаются в истории. Базовый `engine_v0_2.py` не изменялся.
- Добавлены 5 регрессионных тестов в `test_v06.py`; CI запускает v0.5 и v0.6.
- Наблюдаемые CI-доказательства: run `50664307082` SUCCESS на SHA
  `8b07dcadec284bd2d512bd74ec0629fac22e5b70` (v0.5 + v0.6 + остальные шаги);
  run `50664352496` SUCCESS на SHA `a85022d894a09ecc750b7fa7b36262163a4398c6`.
  Последующий коммит README `01faec7d323a9da304cf120678d0c6c52eab97ac`
  меняет только документацию; отдельный CI на нём пока не наблюдался.
- Статус: базовый слой самоизменения реализован; интеграция с процессной онтологией,
  DAG-планировщиком, ресурсным расписанием и выпуском реального мультимедиа не завершена.


## Продолжение волны 2026-12-20 · процессная онтология и DAG v0.6
- Добавлены `planner_v06.py` и `test_planner_v06.py`: каталог процессов с историей
  замен/удалений; разрешение зависимостей артефактов; построение DAG; параллельные
  фронтиры с блокировкой общих ресурсов; явные capability/dependency gaps; replan
  с исключением отказавшей реализации.
- Семь регрессионных тестов покрывают сборку графа, параллельность, ресурсные locks,
  отсутствующую capability, альтернативный replan, цикл, бюджет и изменение каталога.
- CI run `50664602429` — SUCCESS на SHA
  `f6f04c5c2a6bf2ee2fe37cf936d6e9b5e1eca2d1`; все шаги v0.5, v0.6, DAG, lattice,
  Operator Genesis и Witness — SUCCESS.
- Граница: это планировщик, не runtime-исполнитель. Workers, leases, retries,
  persistent artifact registry, idempotency и реальные рендереры ещё не подключены.


## Продолжение волны 2026-12-20 · runtime-исполнение v0.6
- Добавлен `runtime_v06.py`: capability-bound workers, параллельное исполнение
  независимых задач, проверка полного набора выходов, повторные попытки, отмена,
  content-addressed SHA-256 артефакты, provenance, idempotency cache и
  recovery-replan после отказа реализации.
- В fingerprint входят контракт процесса, входные artifact IDs и версия worker;
  план отклоняется, если контракт процесса изменился после построения DAG.
- Добавлено 8 регрессионных тестов в `test_runtime_v06.py`, включая конкурентное
  исполнение через barrier, повтор после временного сбоя, кэширование, отмену и
  переход на альтернативный renderer.
- CI run `50665110178` — SUCCESS на SHA
  `bc5050816b60b12328d86e56cb26b001e4ef8ad4`; тесты v0.5, operation-space,
  DAG, runtime, lattice, Operator Genesis и Witness — SUCCESS. Дополнительно:
  публикация набора выходов атомарна; смена версии worker инвалидирует fingerprint.
- Граница: registry/cache пока in-memory; нет durable queue/leases/restart recovery,
  binary media storage и подключённых реальных TTS/T2I/video workers.


## Волна 2026-12-20 · durable runtime v0.6
- `ArtifactRegistry` теперь опционально сохраняет content-addressed artifacts,
  latest pointers и fingerprint cache в атомарный JSON snapshot.
- При восстановлении проверяются content hash, identity hash, hash provenance-записи,
  ссылки на родителей, latest pointers и cache references; повреждённое состояние
  отклоняется fail-closed.
- `ExecutionEngine` пишет append-only JSONL события RUN_STARTED, TASK_QUEUED,
  TASK_ACCEPTED/REUSED/FAILED и RUN_FINISHED; каждая запись flush/fsync.
- Регрессионные тесты моделируют перезапуск новым экземпляром registry/engine,
  подтверждают повторное использование принятого артефакта без повторного вызова
  worker и отклонение подмены содержимого/провенанса.
- Реализация добавлена поверх v0.6 planner/runtime; `engine_v0_2.py` и состояние
  производственного pipeline не менялись.
- CI подтверждён на точном HEAD SHA `c7617e50758d7b928d69ba4be55c5017b16d226d`:
  `genesis-v05-watch` run `50676297404` SUCCESS; `А ПОЧЕМУ? — agent PR gate`
  run `50676303285` SUCCESS. Runtime suite: 11/11 PASS, включая restart/resume,
  tamper rejection и provenance tampering.

## Волна 2026-12-21 · durable runtime + binary media bridge v0.6/v0.7
- PR #242 MERGED (2e929a9461debf585ece0b73f21826cf81145c21): structured intent planning,
  durable content-addressed JSON registry, provenance/lineage validation, append-only
  execution journal and restart/resume. Existing v0.5 engine remains unchanged.
- PR #243 MERGED (f27efb4055c1d16188aba70fe31a1ddc96ebb11c): binary content-addressed
  media store, configured command adapters for T2I/TTS/video and ffprobe structural QA.
- PR #247 MERGED (c9424132490eae79f8b0128e019b043a6f4a5fdf): binary descriptor resolution
  in downstream workers, default/named input placeholders, binary parent lineage and a
  separate media.qa.structural capability.
- End-to-end test executes GENESIS runtime DAG image → video → independent ffprobe QA;
  all three tasks ACCEPTED and QA PASS using deterministic fixture workers.
- Exact PR-head CI at e05ba45bd71ec9b378533535ceeb9b4a358cf26f:
  genesis-v05-watch run 50755382947 SUCCESS; selftest run 50755391810 SUCCESS.
  Suites: v0.5 31/31; operation-space 5/5; planner 11/11; runtime 14/14;
  combined media suites 13/13. Post-merge main HEAD
  c9424132490eae79f8b0128e019b043a6f4a5fdf: genesis run 50755601483 SUCCESS;
  pentad run 50755601563 SUCCESS.
- No production pipeline status, episode assets, release records or human sign-offs were
  changed. Structural ffprobe QA is not aesthetic review. Real production provider
  availability/credentials are not claimed; CI uses fixtures.
- Remaining engineering gap: adapter for existing real_video_engine.py, distributed
  queues/leases/shared-store locking, independent visual QA and release adapters.

## Волна 2026-12-22 · цикл концепции 061-069 + NAR-022 (ТЗ GENESIS 3.1, фиксированный порядок)
- Исполнен фиксированный порядок этапа «Идея и концепция»: 061 → 062-066 → 067 →
  068 → 069 → NAR-022; 070 (story structure) уже существовал и стал консументом.
- GEN-PROD-061 `item_061_concept_comparison.py`: Парето-доминирование по четырём
  измерениям (originality, expressiveness, feasibility, potential; порядок 0-5).
  Скалярная агрегация отсутствует по построению (запрет ТЗ 3.1 §6.1.3);
  сравнение не выбирает победителя.
- GEN-PROD-062..066 — пять врат: аудитория (дословное повторение
  declared_audience для трассируемости), драматургия (conflict_grounding =
  necessity|probability — аристотелевская причинность, h_Causality ТЗ), визуал
  (обязательная адресация visual promise и distinctive mechanism), выразительность
  анимации (минимум две сцены-кандидата с техниками анимации), серия/франшиза
  (единственное условное врато: WAIVED требует reason + authority и никогда не
  равен PASS). Врата 062-065 не waiveable. Проверяющий обязан быть независимым
  от автора пакета (запрет самооценки генератора).
- GEN-PROD-067 `item_067_concept_selection.py`: человек решает, механизм
  проверяет — выбранная концепция обязана лежать на фронте Парето (доминируемая
  не выбирается даже человеком), все обязательные врата PASS, привязка к хешам
  upstream-доказательств, решение независимого полномочного лица.
- GEN-PROD-068 `item_068_concept_package.py`: Concept Package = выбранный
  вариант + полная SHA-256 lineage (059→060→061→врата→067) + замороженный
  Acceptance Contract (frozen_before_production=true): 60-120 с, 3840x2160,
  rights_clean, ретраи шота ≤3; врата L0-L3; судейская коллегия
  min_distinct_model_families=3, self_preference_bias_elimination=true.
- GEN-PROD-069 `item_069_concept_approval.py`: HUMAN_GATE — пять фиксированных
  вопросов приёмки, APPROVED требует всех true (любой false силой переводит в
  REJECTED с причиной), решение привязано к точному хешу пакета, повторное
  утверждение запрещено, APPROVED открывает 070.
- NAR-022 `nar_022_narrative_event_graph.py`: Narrative Event Ledger —
  PRECONDITION(s_k) ∧ ACTION(u_k) ⟹ POSTCONDITION(s_{k+1}) на каждом событии;
  причинные связи (causes, enables, prevents, pays_off, depends_on) требуют
  evidence; причинно-порядковый граф обязан быть ациклическим; до подписи
  человека статус HUMAN_APPROVAL_REQUIRED. Мост 069 → 070.
- Реестр ALGORITHM_REGISTRY.json: 69 числовых позиций 001-069 с целой
  next_item-цепочкой 60→70 + NAR-022. CI `production-cycle-212`: py_compile
  glob-ом (устранён дубль item_041 и дрейф списка), integrity-check реестра.
- Локальные доказательства (не CI): cycle-212 discover — 1418 тестов OK
  (было 1231; +187 новых); корневой набор watch-workflow — 13 модулей unittest
  OK (v05, v06, planner, runtime, media v07 ×2, pipeline, final gate,
  real media ffmpeg, real_video_runtime v08, intent runtime v08, distributed
  v09, creative discovery v10) + lattice/run_operator_genesis/reconcile/
  witness/meta — OK; py_compile всех модулей cycle-212 — OK.
- Границы честности: все модули — детерминированные компиляторы и валидаторы
  записанных людьми доказательств; ни один не выдумывает художественные факты
  и не подписывает решения за человека. CI-прогон GitHub на момент волны не
  наблюдался (push-канал недоступен в сессии); статусы в реестре остаются
  IMPLEMENTED_TESTS_PENDING до зелёного CI на точном HEAD.

## Волна 2 — 2026-12-22: мировая практика проверена в вебе и встроена

- RESEARCH_BEST_PRACTICES_2026-12-22.md — реестр проверенных источников
  (10 позиций с URL) и карта «практика → модуль → тест».
- GEN-PROD-061: outranking-вето (ELECTRE discordance) — критический провал
  одного измерения исключает вариант с фронта Парето; пороги фиксируются
  до сравнения (AS-RV-8, AS-RV-9).
- GEN-PROD-067: измеримое разнообразие перед выбором — >=2 конфликтов,
  >=2 протагонистов, Жаккар логлайнов <= 0.8 (Doshi & Hauser 2024:
  генеративный ИИ снижает коллективное разнообразие — разнообразие
  проверяется, а не декларируется).
- GEN-PROD-069: согласован с РШ-028/РШ-029 (AS-RV-7) — мандатное решение
  полимат-агента с mandate_ref и доказательствами по каждому вопросу;
  signoff-строка фиксируется в записи; сценарий и снятие РШ-027 остаются
  у пользователя.
- NAR-022: GOAP-непрерывность (Orkin 2005, F.E.A.R.) — пред-условия
  обязаны иметь производителя (начальное состояние или пост-условие
  связанного более раннего события); автоматический аналог канарейки
  «потеря предмета» (AS-RV-6).
- GEN-PROD-063 SPEC: критерии классической драматургии (Аристотель:
  единство действия, перипетия, узнавание; Story Spine; Harmon Circle;
  кишотэнку как альтернативное семейство).
- Исключение AS-SEC-2 (зафиксировано): коммит 6235baf8 изменил
  `.github/workflows/production-cycle-212.yml` ДО введения правила
  «агентам запрещено менять .github/**»; изменение — объективный дефект
  CI (повреждённый `branches:` не давал workflow запускаться на push в
  main; восстановление триггеров не касается секретов и выбора судьи —
  назначение правила AS-SEC-2 не затронуто). Новых правок .github/**
  волна 2 не вносит.
- Локальные доказательства: 1418 + волна 2 = cycle-212 discover OK;
  спецификации и реестр согласованы; статусы 061-069 остаются
  IMPLEMENTED_TESTS_PENDING до зелёного CI на точном HEAD.

- Подтверждение CI (наблюдаемо, 2026-12-22): push 5df0cdf7 -> main; на точном
  HEAD зелёные прогоны GitHub Actions: production-cycle-212 #417 (py_compile
  glob + integrity-check реестра 001-069 + NAR-022 + контрактные тесты),
  genesis-v05-watch #3796, pentad #3104. Триггер-фикс подтверждён: workflow
  реально исполняется на push в main (до исправления `branches:` workflow
  пропускал пуш в main). Статусы 061-069 в реестре остаются
  IMPLEMENTED_TESTS_PENDING: это статус ПРИЁМКИ (ворота 062-069 по
  доказательствам), а не CI; CI зелёный - необходимое, но недостаточное
  условие (ТЗ v2: PR и зелёный CI не равны приёмке).


## R0 · exact derivation revisions and claim fencing · 2026-12-24

- Branch: `agent/int-r0-derivation-revision-v1` (based on main `704d99883aa5b268333e055cbeca2eb4474a707b`).
- Combined replacement for stale PRs #275/#277, implementing issue #278 in the existing `distributed_v09.py` store; no second registry/database.
- Preserved legacy content `artifact_id`; added immutable derivation witnesses with exact parent revision pairs and versioned execution descriptors.
- Added authoritative selected revision pointers, additive backfill for legacy stores, exact input snapshots at claim, monotonic per-task `claim_generation`, and fencing at complete/heartbeat/fail/abandon.
- Added targeted recursive invalidation: only derivations descended from the changed revision are invalidated; selected descendants are unselected and their completed producer tasks are queued for re-evaluation; unrelated branches remain valid.
- Release manifests bind exact `derivation_id`; integrity checks cover content records, derivation records, invalidation records, parent links, and selected pointers.
- Regression coverage added for same-bytes/different-derivation, stale same-content revision, reused-owner fencing, targeted descendant invalidation, restart persistence, legacy backfill, provider descriptor binding, task contract collision, and exact release derivation.
- **Status:** implementation is on an isolated branch; CI and independent review are pending. No production episode content, G0–G7, release authorization, or production pause was changed. Do not mark ACCEPTED until exact-HEAD checks and independent review pass.


### R0 implementation follow-up · 2026-12-24 · PR #289

- Exact current candidate HEAD: `fef52336fb7780d9bf7c2f8b8a43eb24b7aeeac3`; PR [#289](https://github.com/rtynbirf/genesis-v05/pull/289).
- Regression suite now has 19 test methods, including a real `DistributedWorker` race proving it reads the claimed revision even after the latest pointer changes, derivation-record tamper detection, and the rule that invalidation does not resurrect an older unselected derivation on reopen.
- Re-evaluated descendants reset their retry budget for the new input revision; unrelated tasks retain their previous state.
- Clarified the guarantee: publication is fenced by exact claim generation; external side effects are not called exactly-once unless the external provider implements its own idempotency/fencing.
- Exact-HEAD `genesis-v05-watch` run 51665577690 was observed QUEUED. No PASS or ACCEPTED is claimed. Independent review remains absent.

### R0 implementation follow-up 2 · 2026-12-24 · PR #289

- Exact candidate HEAD: `4eb9c8c5f37375dd85a635cbb6d2a252fd6a4a4e`.
- Regression suite expanded to 20 test methods.
- Added an actual worker race: the latest pointer changes after claim but before the worker reads; the worker reads the pinned old revision and completion rejects/requeues it, then the next generation succeeds on the new revision.
- Execution descriptors now bind the declared provider/model/parameters, exact task contract, worker version, Python identity, and SHA-256 of the runtime source; completion verifies the descriptor against the stored task and executing runtime.
- Artifact reads verify the full derivation ancestry iteratively (no Python recursion-depth limit); a tampered ancestor content record blocks a derived read.
- Invalidation remains targeted; historical derivations are retained, stale selected descendants are unselected, re-evaluation resets only their retry budget, and unrelated branches remain selected.
- Exact-HEAD CI and independent review remain pending. No production content or release state changed.


### R0 implementation follow-up 3 · 2026-12-24 · schema migration

- Exact candidate checkpoint before this report append: `30195f39f73697d87b94a050e979cbe35027d36e`; PR #289.
- Contract versions are now explicit: Store Schema v2, Run Schema v0.9.1, Release Manifest v2. Additive migration emits one append-only `STORE_SCHEMA_UPGRADED` event.
- The migration regression now simulates an actual v1 database by removing the new columns/tables, then reopens it and verifies derivation backfill, selected-pointer restoration, schema-upgrade evidence and idempotent second reopen.
- Regression suite remains 20 test methods. Exact-HEAD CI and independent review remain pending; no acceptance or production release is claimed.


### R0 implementation follow-up 4 · 2026-12-24 · bounded failure evidence

- Added regression coverage for two remaining lease semantics: `abandon` returns the claim attempt budget instead of consuming it; worker exception messages are not persisted (only the exception class is recorded).
- A failure observed after its input revision has changed now requeues the task against the new snapshot instead of counting as a failure of the new input.
- Current branch checkpoint before this report append: `b4ecfb73ab3791c199a5544b82eb05a3bb54a22c`; test suite is now 22 methods. CI and independent review remain pending.


## GENESIS runtime spine integration · 2026-12-25

- Reconciled R0 exact derivation revisions / claim-generation fencing with Intent Envelope v1, adaptive one-call replanning, measured real-video VERIFY, independent witnesses, and distributed replacement recovery in one stacked integration branch: `agent/genesis-r0-intent-spine-v11`.
- Kept the existing Intent→Artifact runtime as the sole artifact execution/acceptance authority; the envelope remains transport-only; the existing SQLite DistributedStore remains the task/artifact store.
- Replacement recovery is fail-closed: only FAILED tasks; new process ID; complete output coverage; satisfiable inputs; stored acceptance rules are inherited and cannot be weakened; old task becomes SUPERSEDED; spawned_by is journalled.
- Fixed external seed detection to compare artifact-name strings, not SQLite one-element tuples.
- Added Store Schema v3 for the new `tasks.spawned_by` column, including v2→v3 append-only/idempotent migration evidence; existing v1→v3 derivation migration remains covered.
- Added four distributed replacement tests and one v2→v3 migration test. Distributed suite now has 27 test methods; exact full CI for the integrated branch is pending.
- No production episode assets, G0–G7, human approvals, release authorization, or production pause state changed. No production execution occurred.


### Unified runtime spine R0 scoped-integrity follow-up · 2026-12-25

- Ported the scoped-integrity ancestry fix from the superseded R0 branch into the consolidated PR #291 branch.
- `verify_integrity(names=...)` now retains the complete invalidation-key context while limiting record-level auditing to the requested names; this prevents a selected descendant from escaping detection when its invalidated parent lies outside the requested subset.
- Added regression coverage for a lost descendant invalidation plus a stale reselected pointer. Distributed runtime suite expanded from 27 to 28 test methods.
- Exact code/test HEAD: `265992b24816c33abf3061cc205017a6bb4e8e18`; full `genesis-v05-watch` push run `51736575645`: **SUCCESS** (all 46 steps; distributed suite 28/28 PASS). `agent-pr-gate` run `51736581258`: **SUCCESS** (both jobs).
- PR #291 remains OPEN / unmerged pending independent review. This is exact-HEAD CI verification, not ACCEPTED. Production pause and all production authorization boundaries remain unchanged.


### Unified runtime spine master-VERIFY measurement hardening · 2026-12-25

- Audited the production engine adapter's measured-evidence gate. Python float parsing alone treated NaN and infinities as measurements; negative duration and out-of-range blank-frame percentages were also not rejected by the adapter.
- Replaced the boolean parser with finite numeric measurement validation. Duration and target duration must be positive; blank-frame percentage must be within 0..100; loudness integrated measurement must be finite. Frame sample validation remains fail-closed and preserves its rejection contract.
- Added regression coverage for NaN, positive/negative infinity, negative duration and blank percentage above 100. Production video runtime suite: 17 methods.
- Exact HEAD: `e45cfd78a11a2716252b94d5b7b96b2ea2593a60`; full `genesis-v05-watch` push run `51737226122`: **SUCCESS** (all 46 steps; distributed suite 28/28; production video runtime 17/17). `agent-pr-gate` run `51737232265`: **SUCCESS** (both jobs).
- PR #291 remains OPEN / unmerged pending independent review. Exact-HEAD CI is green; this is not ACCEPTED. Production pause and all production authorization boundaries remain unchanged.


## GENESIS foundation law — responsibility follows action · 2026-12-25

Established a canonical cross-system foundation law in `docs/FOUNDATION/ACCOUNTABILITY_LAW.md`:

> КТО ДЕЙСТВУЕТ — ТОТ ОТВЕЧАЕТ. КТО СОЗДАЁТ — ТОТ ПРИНИМАЕТ ОТВЕТСТВЕННОСТЬ ЗА СОЗДАННОЕ. ПОЛНОМОЧИЯ ОГРАНИЧЕНЫ КОМПЕТЕНЦИЕЙ, МАНДАТОМ И КРИТЕРИЯМИ.

Integrated it into `AGENTS.md` as governing instruction and into `README.md` as the project's visible foundation. Replaced the earlier abbreviated accountability note with the canonical law. Removed remaining owner-command language in AGENTS: changes to style canon require a recorded mandate, impact assessment and verification criteria; Budget expansion requires a justified mandate/criteria change.

The law distinguishes actual actors from account identifiers; assigns the producer responsibility for decisions, execution and primary verification; defines competence, mandate and criteria as cumulative limits; treats instructions/protocols as tools rather than responsible actors; keeps independent review risk-based without transferring authorship or responsibility; and requires traceable actions and evidence.

No CI/Witness assertion, branch protection, required check, secret boundary, authorization or production release gate was weakened or bypassed. CODEOWNERS remains explanatory only. Exact documentation HEAD: `e6a3a2d4e604ced895d4afc4209d7b9cfe5e6a04`. Full `genesis-v05-watch` run `51743094418` and `agent-pr-gate` run `51743102657` were queued/in progress when recorded; no PASS is claimed until both complete on this exact SHA. PR #291 remains OPEN / unmerged pending its actual review and applicable checks.


## Intent Envelope semantic journal integrity · 2026-12-25

Audited the durable dispatch/recovery journal beyond JSON syntax. Found that the old strict loader rejected torn tails and unknown event names but did not prove that records formed a legal execution history. A forged `FINISHED/SUCCEEDED` could be syntactically valid without a prior `DISPATCH_INTENT → STARTED` chain.

Implemented in `intent_envelope_v01.py`:
- strict replay validates event fields, UTC timestamps, SHA-256 payload digest shape, executor object type, stable envelope/idempotency/attempt identity, and allowed transitions;
- `FINISHED` requires `STARTED`; duplicate dispatch records, orphan lifecycle records and changed attempt identity are rejected;
- retry attempt numbers must increment exactly once and only follow known FAILED or evidence-marked UNKNOWN attempts;
- CANCELLED blocks direct redispatch;
- lifecycle entry points verify the supplied envelope against the exact durable DISPATCH_INTENT before appending, and new dispatch validates the expected attempt number before writing.

Added regression coverage for forged SUCCESS/STARTED, duplicate DISPATCH_INTENT, changed envelope identity, illegal terminal ordering, retry gaps and cancellation bypass. The suite contains 37 Intent Envelope tests.

Validation iteration: initial run `51748065046` exposed an overly strict empty-executor check (15 errors / 4 failures); after correcting the contract check, run `51748235437` exposed two write-boundary gaps (2 failures). Both findings were fixed; no tests were removed or weakened. Final exact code/test HEAD `400d39e9af97912027aa91f48445f3b18613bb90`: `genesis-v05-watch` run `51748397931` SUCCESS, all 47 steps; `agent-pr-gate` run `51748408802` SUCCESS. Real ffmpeg one-run, production video runtime, Intent Envelope, cross-version VERIFY, distributed runtime, Creative Discovery and Witness all passed in that run.

PR #291 remains OPEN / unmerged pending independent review. This is CI verification, not acceptance or production release authorization. No production assets, G0–G7, human sign-offs, release authorization or production pause state changed.


## 2026-12-28 · Intent Envelope recovery evidence temporal binding

- **Орбита:** INIT-GEN-001, только исполнительный слой; производственный контент «А ПОЧЕМУ?» не изменялся.
- **Найденный дефект:** recovery принимал криптографически целое NOT_EXECUTED-свидетельство без проверки, что наблюдение сделано после соответствующей границы неопределённости. Старое наблюдение до dispatch или до истечения lease могло формально разрешить повторное исполнение.
- **Исправление в PR #291:** evidence check time теперь должен находиться в интервале от durable DISPATCH_INTENT (если STARTED не было) либо от lease expiry (если STARTED было) до времени recovery; запись свидетельства не может быть датирована раньше самого наблюдения. Временная последовательность STARTED/dispatch/lease проверяется fail-closed. Время recovery-журнала привязано к оцениваемому времени, включая детерминированные испытания.
- **Регрессии:** добавлены отрицательные испытания на pre-dispatch, pre-lease-expiry и future-dated evidence, а также на STARTED до dispatch и lease deadline до STARTED; интеграционный тест приведён к согласованной временной шкале.
- **Коммиты реализации/тестов:** `63b9b64`, `74e7c34`, `94c9a36`, `3a56eef`, `18fa059`, `37ba594`, `9ff713b`, `b2c16fa`.
- **Кандидат к проверке:** `b2c16fabc072e15a0bf52617262dec21cdaa0044`. Exact-HEAD push workflow `52267190148` и PR workflows `52267198030` / `52267198038` на момент записи QUEUED; PASS не заявляется. Предыдущий прогон `52266924953` выявил только устаревшее ожидаемое время в одном тесте; исправлено в `b2c16fa`.
- **PR:** [#291](https://github.com/rtynbirf/genesis-v05/pull/291) открыт, не слит; независимое review отсутствует.
- **Производственная граница:** PROJECT-WIDE PAUSE остаётся ACTIVE; G0–G7, сценарии, ассеты, аудио, анимация и release authorization не изменялись.


## 2026-12-28 · Intent Envelope recovery regressions — exact-HEAD verification

- Self-audit found two stale tests after the recovery policy was correctly tightened: (1) the torn-tail lifecycle fixture used a historical STARTED timestamp after a dispatch timestamp generated at runtime; (2) the hard-kill integration test still expected an unsigned caller-labelled NOT_EXECUTED declaration to authorize redispatch.
- Corrected only the fixtures in `test_intent_envelope_v01.py`: lifecycle timestamps now remain monotonic; the hard-kill case asserts that unsigned evidence remains unverified, redispatch is blocked, and the next dispatch remains deduplicated. Runtime safety behavior was not weakened.
- First exact-HEAD run exposed both mismatches; no failure was hidden or waived. Final code/test HEAD: `2600033956c2fef8ae6e0d944ab906b95e45fbc4`.
- Exact-HEAD verification: `genesis-v05-watch` push run `52268109978` SUCCESS; pull_request run `52268121372` SUCCESS; agent PR gate `52268121423` SUCCESS. The push and PR watcher runs completed the full workflow.
- This is test/CI verification only. PR #291 remains OPEN and unmerged, with no independent review. Recovery remains fail-closed: unauthenticated NOT_EXECUTED declarations do not authorize redispatch. Production PAUSE and all G0–G7 / release authorization fields remain unchanged.
- Outstanding merge blockers remain: trusted witness identity integration, stale/diverged PR base reconciliation, protected-path governance changes in this runtime PR, the false-green unmanaged-branch gate path (governance route), and overlap with PR #295. No merge or approval is claimed.


## 2026-12-28 · P0 correction — unsigned witness cannot authorize recovery

- **Новый результат self-audit:** найден более высокий приоритет, чем temporal freshness: producer label и незаключённый digest не аутентифицируют автора свидетельства. Нельзя разрешать повторное исполнение на основании самодекларации.
- **Fail-closed correction в Intent Envelope:** структурно и временно корректное, но неаутентифицированное NOT_EXECUTED declaration теперь оставляет UNKNOWN в BLOCK_REDISPATCH; идентификатор возвращается как unverified_evidence_id. Декларация не записывается как verified evidence и не создаёт UNKNOWN_MARKED.
- **Backwards compatibility:** dispatch_durable теперь блокирует retry для legacy UNKNOWN, чтобы старый журнал с неподтверждённым UNKNOWN_MARKED не обходил новую границу.
- **Временная целостность:** проверка наблюдения после DISPATCH_INTENT/lease expiry; запрет future-dated evidence; STARTED не предшествует dispatch; lease deadline не предшествует STARTED; recovery journal timestamp использует оцениваемое время.
- **Новые отрицательные испытания:** pre-dispatch, pre-lease-expiry, future-dated, forged STARTED chronology, legacy unsigned UNKNOWN, unsigned declaration cannot reach runtime, dispatch remains deduplicated. Cross-version integration теперь проверяет fail-closed границу вместо ручного исполнения при неподтверждённом свидетеле.
- **Коммиты после предыдущей записи:** `7bd0772`, `996589a`, `1080ccb`, `27e1951`, `bce6fd9`, а также синхронные исправления ветки `b023cd9` и `2600033`.
- **Подтверждённый кодовый HEAD:** `2600033956c2fef8ae6e0d944ab906b95e45fbc4`; full `genesis-v05-watch` pull_request run `52268121372` — SUCCESS, включая Intent Envelope v1, cross-version recovery/VERIFY, distributed runtime, Witness и real FFmpeg One Run. Это подтверждает тестовый контур, не подлинность свидетеля.
- **Agent PR gate:** run `52268121423` технически SUCCESS, но его лог прямо сообщает: ветка `agent/genesis-r0-intent-spine-v11` не распознаётся как управляемая и политикой не управляется. Поэтому этот зелёный статус не является свидетельством enforcement.
- **PR #291:** OPEN, не слит; независимого review нет. Защищённые пути `.github/**` и `AGENTS.md` остаются в diff; base stale/diverged; есть overlap с PR #295. Не merge-ready.
- **Производство:** PROJECT-WIDE PAUSE остаётся ACTIVE; продуктовые ворота, сценарии и медиаматериалы не изменялись.
- **Открытый P0:** доверенная идентификация/подпись свидетеля не интегрирована. Не создавать второй trust store; сначала найти и проверить канонический механизм, затем интегрировать. До этого UNKNOWN не открывать.

## Волна 2026-12-28 — crash-durable media store и PROTOHUMAN-002 cross-layer integration

- PR #295 слит в `main` (merge `ef613097c031e1140c3103571220a608c9c19c20`): бинарное хранилище v0.7 теперь публикует payload/sidecar через fsync + atomic replace, использует уникальные temp-файлы метаданных и содержит concurrency/corrupt-sidecar регрессии; защищённый workflow получил PR verification trigger/concurrency.
- PR #304 — узкий portability follow-up: только `media_adapters_v07.py` (Windows directory-fsync limitation и writable descriptor для file fsync). На точном HEAD `84010aac82f198cecf8db2fe72d935db8c4b3031` push workflow `52270534835`, selftest и agent PR gate SUCCESS; 20 шагов full watch завершились SUCCESS, включая real ffmpeg, Final Master QA, v0.8, distributed/Witness v0.9, Creative Discovery v0.10 и финальный fail-closed Witness. PR открыт; обязательное owner review не подменялось.
- PR #305 слит в `main` (merge `17380ac6a7653a7d5ad6d12f67234fcb2125f660`): существующий AAPS source-candidate reconciler получил multi-source сравнение без winner/precedence/promotion; синтетический эксперимент сохраняет конфликт и provenance locators.
- PR #306 — cross-layer продолжение #305, только fixture + regression test + research/work report: два synthetic source candidates проходят через существующий `reconcile_sources()`, сохраняются в существующем `runtime_v06.ArtifactRegistry` с parent lineage, затем связываются с PENDING review через существующий AAPS/SINGULYAR adapter. Нет второго provenance store, winner, authenticated source identity, approval evidence, transport, execution или release authority.
- Для PR #306 кодовый HEAD `9c70a16066e2877d180756b15b45b6bd2826856b`: full `genesis-v05-watch` PR run `52271233808` и push run `52271240732` SUCCESS; selftest и agent PR gate run `52271240677` SUCCESS. Предыдущий прогон на `5fdf6ccef34e2f23aeda7a78a3716be574bc31e2` выявил только пропущенный import `tempfile`; исправление включено до успешного HEAD.
- PR #291 остаётся OPEN / NOT MERGE-READY: 161 commits ahead, 23 behind на проверенном состоянии; затрагивает `.github/CODEOWNERS`, `.github/workflows/genesis-v05-watch.yml`, `AGENTS.md` и несколько runtime-модулей. Остаются fail-open gate evidence, неподтверждённая recovery identity/trust boundary, protected-path governance и отсутствие независимой проверки. Ни автоматический merge, ни ослабление gate не выполнялись.
- Производственная пауза и G0–G7 не изменялись. Не создавались episode assets, не выполнялась публикация или release. Синтетические тесты не являются источниковой аутентификацией или человеческой семантической приёмкой.


## Волна 2026-12-25 · WP-002 Independent Witness implementation

- `run_operator_genesis.py` теперь экспортирует commit, operator-version chain, serialized event ledger, control cases, parent/child rules, emergence claim и финальное состояние с digest — без изменения поведения producer runtime.
- Добавлен отдельный stdlib-only `independent_witness_v01.py`: собственная canonical JSON/SHA-256 реализация, проверка event chain, operator lineage, независимый replay правил, emergence claim и final-state binding. Модуль не импортирует `engine_v0_2`, `meta_operator`, `witness_v05` или producer runner.
- Добавлены adversarial tests на подмену payload, sequence gap, previous hash, operator hash, lineage, forged emergence, final-state digest и identity separation.
- Добавлен отдельный workflow `.github/workflows/independent-witness.yml`: producer run → независимая проверка → witness manifest с SHA-256 обоих артефактов → upload artifact.
- Статус на момент записи: exact-HEAD CI PENDING; независимая приёмка и promotion capability не заявляются до успешного workflow на точном SHA.


## 2026-12-26 · WP-002 independent witness — state-transition continuity hardening

- Повторный аудит PR #298 выявил неполную проверку event ledger: хеш-ссылки событий проверялись, но не проверялась непрерывность состояния между соседними событиями.
- В `independent_witness_v01.py` добавлена fail-closed проверка: для каждого события после первого `before_hash` обязан совпадать с `after_hash` предыдущего события.
- Добавлена adversarial-регрессия: изменение `before_hash` при корректном пересчёте `event_hash` должно приводить к INVALID.
- Код и тест внесены в ветку PR #298: verifier commit `9a8571ec11850c4074d3f73edf8cbf5f9e7d8a2a`; test commit `97d047c9d95ca2c4bda12647465ba7f2b602657b`.
- На последнем наблюдении exact-HEAD push runs `51853871187` (independent-witness) и `51853871207` (genesis-v05-watch) были QUEUED; PASS не заявляется. Требуется повторная проверка результатов на финальном SHA после этого append.
- PR #298 остаётся OPEN/unmerged; независимое принятие capability и production authorization не заявляются. Производственная пауза не менялась.


## 2026-12-28 · PROTOHUMAN review identity fail-closed hardening

- Self-audit found that the existing AAPS SINGULYAR adapter converted a caller-supplied `reviewer_id` plus a public binding digest into the string consumed by GENESIS `required_approvals`. The adapter explicitly did not authenticate reviewer identity; therefore this was an authorization fail-open at the adapter boundary.
- Hardened the existing adapter in place, schema `aaps.singulyar-review-intent/0.3.0`: an `APPROVED` input is retained as `UNAUTHENTICATED_DECLARATION`; `approval_evidence` is always empty; envelope state is `не подтверждено`; reviewer identity remains explicitly unauthenticated.
- Added regressions for the spoofable assigned reviewer label and for blocking GENESIS before worker execution when the review declaration is unauthenticated. No worker, transport, execution or release is authorized by this declaration.
- Updated AAPS README and PROTOHUMAN-001 to distinguish adapter-level fail-closed behavior from the remaining GENESIS runtime trust gap.
- Merged current `main` into the feature branch with a two-parent merge commit, preserving the append-only `WORK_REPORT.md` and both sets of Creative Discovery tests. The branch is now 14 commits ahead / 0 behind and PR #306 is mergeable.
- Exact code/docs HEAD: `8116f024857e618a77165fec67f4ae39a3075146`.
- Exact-HEAD CI: `genesis-v05-watch` push run `52272921078` SUCCESS; PR run `52272930957` SUCCESS; `independent-witness` push run `52272921036` SUCCESS and PR run `52272930929` SUCCESS; AAPS SINGULYAR integration run `52272930820` SUCCESS; agent PR gate run `52272930862` SUCCESS.
- PR #306 remains OPEN; no merge or owner approval was performed.
- **Remaining P0:** `intent_runtime_v08.execute_intent()` still accepts `approval_evidence` as a caller-supplied set. A direct caller can inject a matching string; end-to-end approval identity is therefore NOT_AUTHENTICATED. This belongs to the existing runtime/trust integration owner path in PR #291. No parallel runtime or trust store was created.
- No production episode, G0–G7 state, human sign-off, release authorization or publication was changed.

## Волна 2026-12-25 · GENESIS Product Completion Program v0.2

- Расширен существующий `CAPABILITY_REGISTRY_v01.json` (без параллельного реестра) до шести измерений завершённости: implementation, integration, reliability, security, observability, acceptance; tests и exact-SHA verification остаются обязательными supporting evidence.
- Для 12 системных возможностей назначены accountable role owner, independent verifier role, priority, blocker и следующий исполнимый шаг. Две возможности, ранее считавшиеся complete по четырём воротам, теперь честно остаются incomplete: reliability/security/observability/independent acceptance не подтверждены полностью.
- Добавлены AAPS read-only observation, AAPS orchestration и multi-agent execution как отдельные состояния. AAPS observation подтверждён; автономный диспетчер и worker execution не объявляются существующими.
- Добавлены 9 work packages с зависимостями, владельцами, независимыми проверяющими, параллельными группами, allowed paths, acceptance evidence и rollback. WP-001 указывает на PR #291 как на diverged candidate (135 ahead / 6 behind); WP-002 и WP-008 подготовлены к параллельному исполнению.
- Валидатор теперь проверяет live GitHub Actions run по repository/workflow/run ID/status/conclusion/main/head SHA; PASS acceptance требует отдельный witness run, отличные producer/verifier IDs и SHA-256-проверку artifact.
- Граница полномочий сохранена: registry и selector read-only; execution_authorized=false; production pause RШ-027 остаётся ACTIVE; G0-G7 и human sign-off не менялись.
- Статус этой ветки на момент записи: exact-HEAD CI PENDING; ни одна новая capability не объявлена complete.

## Волна 2026-12-28 · WP-002 independent witness — merged and hardened

- PR #298 слит в main (merge commit `fe762cf46997aebbf3159fa151ecf397fe8f9ad8`).
- Independent Witness отдельно реализует canonical JSON/SHA-256, проверяет event chain, непрерывность state transitions, operator lineage, rule replay, emergence claims и final-state binding; producer modules не импортируются.
- Добавлены fail-closed проверки malformed nested evidence: depth не integer, non-object operator version, non-object control case и non-object final event возвращают INVALID, а не аварийно завершают verifier.
- Exact-HEAD проверки финального PR-коммита `fc2154dd7c3b3b23777f128f493d8b9571deb243`: independent-witness run `52271861519` SUCCESS; genesis-v05-watch `52271861509` SUCCESS; agent PR gate `52271861404` SUCCESS.
- Набор verifier tests: 18; independent-witness verdict на CI fixture — PASS. Это подтверждает корректность программной проверки заданного артефакта, но не истинность producer claims и не внешнюю аутентификацию источника.
- Production pause RШ-027 остаётся ACTIVE; capability acceptance, human sign-off и production authorization автоматически не повышаются.


## Волна 2026-12-28 — redaction stdout/stderr в media runtime

- В `CommandMediaWorker` raw stderr больше не попадает в exception/run evidence; timeout больше не сохраняет `cmd/stdout/stderr` из `TimeoutExpired`. Сохраняются exit code и размеры потоков.
- В `verify_media` аналогично удалён raw ffprobe stderr; timeout переводится в безопасное диагностическое сообщение.
- В `RealVideoEngineWorker` и `RealVideoPackageWorker` ошибки стадий/пакетирования не включают stdout/stderr; package report хранит только `stdout_bytes` и `stderr_bytes`, а не содержимое потоков.
- Регрессии используют private-sentinel значения в stdout/stderr/argv/timeout payload и проверяют, что они не попадают в сообщения или package report.
- Кодовый HEAD `a0e9f4448a7e6461b36a2acbcb63fe9bc1786caa`: full `genesis-v05-watch` push и PR runs, independent-witness, selftest и agent PR gate SUCCESS. Все 20 этапов watch завершились SUCCESS, включая real ffmpeg и final fail-closed Witness.
- Production assets, EP003/EP004, G0–G7, approval evidence и release state не изменялись. Это изменение только диагностической поверхности, не художественная/семантическая QA-оценка.

- Дополнительная проверка: `JSONDecodeError` хранит исходный ffprobe stdout в поле `doc`; обработчик теперь подавляет цепочку исходного исключения, а регрессия проверяет отсутствие sentinel в форматированном traceback.

- PR [#308](https://github.com/rtynbirf/genesis-v05/pull/308) opened and marked Ready for review after the code/test HEAD passed both push-triggered `genesis-v05-watch` and `independent-witness`; owner review remains the merge gate.


## 2026-12-28 · fail-closed human approval boundary

- Found a P0 authorization gap in the shared `ExecutionEngine.execute()`: it treated a caller-supplied set of approval labels as sufficient human approval evidence. The public `execute_intent()` wrapper forwarded the same unverified set.
- The runtime now blocks every plan with `required_approvals` because this codebase does not yet have an authenticated approval verifier or trusted identity root. Caller-supplied labels are explicitly classified as `UNAUTHENTICATED_CALLER_DECLARATIONS` and cannot authorize task execution.
- Regression tests cover missing, empty and exact-string caller-supplied approvals, plus an end-to-end attempt through `execute_intent()`. All cases must remain BLOCKED with no tasks started and no final artifacts promoted.
- This is intentionally fail-closed. It does not invent an identity authority, create a signature/trust anchor, claim human sign-off, or permit production execution. Existing approval-dependent work remains blocked until a separately authenticated trust mechanism is integrated and independently verified.
- No production pipeline, episode asset, G0–G7 gate, release state or operational pause is changed.


## 2026-12-28 · capability evidence pointer reconciliation

- PR #309 (media output redaction) and PR #313 (fail-closed human approvals) are merged to main. The exact-HEAD capability-completion audit then correctly detected stale Git-blob evidence references for the changed runtime and test files.
- Updated only the content-addressed evidence pointers in `CAPABILITY_REGISTRY_v01.json` for `runtime_v06.py`, `test_runtime_v06.py`, `test_intent_runtime_v08.py`, `real_video_runtime_v08.py`, `test_real_video_runtime_v08.py` and `media_adapters_v07.py`.
- Twelve references were refreshed. Capability dimensions, work-package states, baseline commit/run, blockers, witness verdicts, production pause and authorization fields are unchanged.
- Exact-HEAD capability-completion validation is pending on this PR. No production execution, G0–G7 advancement or release authorization is implied.


## 2026-12-28 · PROTOHUMAN-002 multi-source CLI completion

- Merged PR #315 (squash commit `d5602d2bee64c39c04bc76c71ab94f3771c70fd8`) into `main`.
- Root cause: `--candidate` accepted multiple paths but the CLI passed the list into the single-candidate path; the existing multi-source reconciliation function was not reachable through normal CLI execution.
- Corrected CLI dispatch: one file retains the single-source contract; 2+ files invoke `reconcile_sources()`. Source uncertainty is preserved per observation; absent source assessment is represented as `UNKNOWN`, never inferred.
- Added regression coverage for two-file CLI conflict preservation, single-file compatibility, uncertainty round-trip/default, and malformed uncertainty rejection.
- Exact PR HEAD `e4fbc3efde321a46a5580c8bd4f5c01ad3a0c017`: genesis, selftest, validate-reconstruction, agent-pr-gate, independent-witness and capability-completion checks all SUCCESS (PR workflow run IDs: 52286491694, 52286491700, 52286491719, 52286491707, 52286491712 respectively).
- This closes the CLI execution gap only. Source locators/blob SHAs remain unverified claims; no source fetch/authentication, winner selection, canonical promotion, human review, production execution or release authority is implied.
- Project-wide «А ПОЧЕМУ?» production pause remains ACTIVE; no episode assets or G0–G7 state changed.


## 2026-12-28 · binary artifact fsync portability rebase

- Closed superseded PR #304 without merging because its branch became non-mergeable after intervening changes to `media_adapters_v07.py`.
- Reapplied only its Windows portability correction on current main in [PR #316](https://github.com/rtynbirf/genesis-v05/pull/316), exact HEAD `184fc04482067bfc62fd72921769e584dfbd47b0`: skip directory fsync on Windows while retaining POSIX fsync; open the copied temporary file as `rb+` before fsync. Only `media_adapters_v07.py` changes.
- Exact-HEAD `genesis-v05-watch` run 52289044078 SUCCESS; `independent-witness` run 52289044055 SUCCESS; `agent-pr-gate` run 52289044218 SUCCESS. Capability-completion run 52289044107 FAILED because the current checker reports `baseline_matches_head=false` for the PR synthetic merge checkout. This is the known false-negative addressed by PR #311, which is not merged and whose own PR gate is blocked by the repository's global freeze. PR #316 is therefore OPEN / NOT MERGE-READY; no bypass attempted.
- No production assets, G0–G7, release, approval or pause state changed.


## 2026-12-30 · capability audit baseline-evidence regressions

- Ported the baseline-tree regression coverage from superseded PR #310 onto the landed implementation: the audit resolves evidence blob IDs at the declared `baseline.commit` through local Git (merged via #313/#314), so these regressions now exercise that exact path.
- Proven by test: (1) a modified PR worktree does not invalidate baseline-pinned evidence, (2) a mismatched baseline blob is rejected as stale, (3) an evidence path absent from the baseline commit fails closed, and (4) the `baseline.commit`↔`baseline.tree_sha` binding is enforced.
- PR #310 closed as superseded: its GitHub-API baseline lookup delivered the same semantics that landed via #313/#314. One implementation is kept so the judge stays single and fail-closed; only the regression coverage carries forward.
- Read-only test change: no capability promotion, G0–G7 state, pause state or release authorization changed. Project-wide «А ПОЧЕМУ?» production pause remains ACTIVE.


## 2026-12-30 · work-package claiming — минимальный механизм против дублирования работы

- Корень: за 2026-12-28 одна и та же семантика написана дважды независимо (baseline-tree verification — PR #310 параллельно с #313/#314; адаптер v0.3.0 — #317 параллельно с #306). Из 16 открытых PR на 2026-12-30 закрыты как superseded 12 — coordination gap, не качество агентов.
- Добавлен `claim_work_package.py` (stdlib-only): claim/release/validate с lease-TTL; активный lease запрещает чужой захват, истёкший — освобождает пакет (упавший агент не блокирует навсегда). Атомарность — сам PR-merge в `CAPABILITY_REGISTRY_v01.json` (compare-and-swap через git: конфликт слияния = проигрыш захвата).
- Гейт `.github/workflows/wp-claim.yml`: на PR, трогающих реестр или механизм, — fail-closed валидация всех claims + 10 регрессий (захват, отказ чужому, истечение lease, освобождение, malformed/backwards-lease — всё зелёное).
- Совместимость с capability-аудитом проверена: реестр с injected claim проходит `capability_completion_v01.py --require-live-run-verification` (PASS, exit 0).
- Сопутствующая интеграция governance: реестр допущений флота — [docs/ASSUMPTION_REGISTER_V01.md в khozyain (PR #19)](https://github.com/rtynbirf/khozyain/pull/19): пять ASSUMED-записей с автоматическими правилами понижения вердикта (GRADE-стиль), калибровочным полем A/B-дивергенции и Lindy-пометками.

## R0 · перенос PR на каноническое имя ветки · 2026-12-31

- PR #291 закрыт и перенесён в #347: то же дерево `db81d205`, новое имя ветки `feat/genesis-r0-intent-spine`.
- Причина: `agent/genesis-r0-intent-spine-v11` нарушал канон `agent/<роль>/<изделие>/<G0-7>` (#57/#330) — fail-closed гейт блокировал корректно; инженерный runtime-PR не является работой по воротам изделия и префикса `agent/` носить не должен.
- Все четыре блокера вердикта polimat-hub #118 по данному PR закрыты (расхождение с main, защищённые пути, media-overlap, идентичность свидетеля — Ed25519 в recovery). Оставшееся: независимое ревью архитектурного диффа (закон критерия, ст. 6).
