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
