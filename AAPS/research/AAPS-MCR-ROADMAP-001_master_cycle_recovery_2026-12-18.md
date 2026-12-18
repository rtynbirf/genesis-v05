# AAPS-MCR-ROADMAP-001 — Дорожная карта восстановления Master Cycle Registry

**Дата:** 2026-12-18  
**Версия:** 1.0  
**Статус:** ACTIVE RESEARCH ROADMAP / без production authority  
**Основание:** AAPS-MCR-TZ-001, AAPS-MCR-REC-003, AAPS-MI-010, AAPS-MI-011  
**Циклы в фокусе:** C12, C13, C14, C16, C17, I74, I75, F28.

## 1. Стратегия

Не повторять один и тот же поиск по корневым README. Перейти к адресному восстановлению по источниковым поверхностям и пробелам каждого цикла.

Работа идёт по двум связанным, но раздельным линиям:

- **Line A — MCR Recovery:** восстановить историческую истину, источники, версии, схемы и связи.
- **Line B — Ecosystem Capability Mapping:** проверить существующих владельцев механизмов и границы reuse; только read-only, без интеграционного исполнения.

Line B не может подменять отсутствующие источники Line A. Найденный reuse candidate не становится спецификацией AAPS.

## 2. Фазы и контрольные ворота

| Фаза | Приоритет | Работа | Результат | Gate / условие перехода |
|---|---|---|---|---|
| P0. Freeze baseline | P0 | Зафиксировать REC-001/002/003, MI-010/011, восемь dossiers, текущие PR/HEAD и coverage gaps | Baseline manifest и список неповторяемых запросов | Все известные результаты имеют locator; одинаковый поиск не повторяется без новой причины |
| P1. Repository/ref inventory | P0 | Сверить 91-repo inventory; получить полные деревья, branches, tags, releases, PR refs и fork/network сведения, где доступны | Repo/ref coverage matrix | Каждая поверхность помечена COMPLETE / PARTIAL / UNAVAILABLE; никаких claims «91/91 full audit» без деревьев |
| P2. Git object forensics | P0 | Для доступных репозиториев получить mirror всех доступных refs; проверить rename/delete history, object connectivity, unreachable objects и LFS | Object/revision evidence ledger | Проверка ограничена реально полученными объектами; недоступные серверные refs/reflogs явно UNKNOWN |
| P3. Targeted specification discovery | P1 | По каждому из восьми циклов выполнить ID + semantic search, проверку PR/commits/reviews/releases/attachments | Candidate inventory по циклам | Каждый кандидат открыт и классифицирован; похожие документы отклонены с причиной |
| P4. Conversation/archive archaeology | P1 | Сверить retained transcripts, рабочие пакеты и исторические решения; извлечь только подтверждаемые claims | CHAT-RECOVERED evidence map | Каждый claim имеет точный фрагмент/контекст; transcript не маркируется ORIGINAL |
| P5. Source authority & lineage | P1 | Проверить авторство, authority, версии, first-known introduction, supersession, точные байты и hashes | Source lineage + discrepancy register | Для каждого ORIGINAL доказаны locator, authority и digest; конфликты не заметаются |
| P6. Cycle contract reconciliation | P1 | Заполнить 12-блочную contract matrix для C12/C13/C14/C16/C17/I74/I75/F28 | Восемь сверенных dossiers и artifact ownership map | Каждый атрибут имеет источник или UNKNOWN; required/optional semantics не выводятся из названия |
| P7. Registry decision | P2 | Выбрать доказуемый исход: восстановленный оригинал, derived index на подтверждённых спецификациях либо честный NOT LOCATED | Canonical MCR или non-canonical recovery closeout | Нет автоматического повышения; derived registry требует отдельного решения владельца |
| P8. Machine validation & audit | P2 | Проверить schema, unique IDs, references, provenance, versions, edge types, state transitions и negative cases | Validator, tests, audit report | Negative tests блокируют promotion UNKNOWN/RECONSTRUCTED/CONFLICT; точный HEAD и CI result зафиксированы |
| P9. Handoff | P2 | Обновить AAPS README, DECISIONS, evidence ledger и continuity handoff | Полный handoff-пакет | Следующий исполнитель может продолжить по точным refs без повторного поиска и без потери оговорок |

## 3. Приоритетные пакеты по циклам

### P1-A — C12 Composition Design

**Искать:** Composition Blueprint, composition plan, composition primitives, layout/framing, spatial composition, композиционные операции.

**Уже известно:** C12 Composition, CHAT-RECOVERED ACCEPTED/LOCKED; Crystal Composition Engine в SINGULYAR — исторический механизм-кандидат, но его Space Manifest не равен C12 Composition Blueprint.

**Закрыть:** оригинальный C12 документ; Blueprint schema; входы/выходы; операции; owner; acceptance; точные связи C12→C14/C16/F28.

### P1-B — C13 Camera & Cinematography

**Искать:** Camera Package, camera plan, shot design, lens/framing, focal length, depth of field, camera continuity.

**Уже известно:** Camera Package назван в реконструкции; статус ACCEPTED/LOCKED — CHAT-RECOVERED.

**Закрыть:** точная схема камеры, shot-level fields, версии, операции, validation, producer/consumer и escalation.

### P1-C — C14 Storyboard & Animatic

**Искать:** Animatic Package, storyboard package, shotlist, timebase, frame rate, timing, dialogue markers, revision impact.

**Уже известно:** ACCEPTED — CHAT-RECOVERED; 16 sections / 12 operations / 13 outputs — reported counts, не подтверждённые оригиналом.

**Закрыть:** полный исходный текст, все операции и артефакты, тайминг и handoff semantics; границы с AU-015 audio и ED-016 editing.

### P1-D — C16 Visual Generation & Reve

**Искать:** Approved Visual Asset, Generation Record, generation brief, image generation, local edit/recheck, identity/style validation.

**Уже известно:** CHAT-RECOVERED ACCEPTED/LOCKED; local edit reportedly triggers full re-check.

**Закрыть:** pipeline operations, model/seed/parameters provenance, schema, rights, validation profiles, review and asset lifecycle.

### P1-E — C17 Visual Bible

**Искать:** Visual Bible, style bible, machine visual bible, asset lifecycle, approved visual truth, version lock.

**Уже известно:** CHAT-RECOVERED ACCEPTED; human-readable + machine-readable layer; lifecycle labels сообщались как Reference/Candidate/Approved/Deprecated/Rejected.

**Закрыть:** machine contract, exact enum, version rules, authority boundaries относительно I74/I75 и downstream consumers.

### P1-F — I74 Character Identity

**Искать:** Character Identity Package, immutable features, criticality, allowed variations, identity score, recalibration.

**Уже известно:** CHAT-RECOVERED ACCEPTED/LOCKED; immutable Character ID/Features и context-specific Allowed Variations; средний score не может компенсировать critical-feature failure.

**Закрыть:** исходная schema, criticality model, validation thresholds, allowed variation grammar, version/review path; граница с CI-021 psychology/personality.

### P1-G — I75 Style Identity

**Искать:** Style Identity Package, style axes, style compliance, allowed/forbidden deviations, six laws, recalibration.

**Уже известно:** CHAT-RECOVERED ACCEPTED/LOCKED; style identity отдельно от character identity; critical style failures block acceptance.

**Закрыть:** дословные шесть законов, schema, thresholds, axis model, versioning и explicit recalibration.

### P1-H — F28 Layout & Scene Blocking

**Искать:** Layout Scene Package, environment/character/prop/camera layout, blocking, spatial constraints, continuity and validation report.

**Уже известно:** REGISTERED (reported); inputs C12/C13/C14/I74/I75/C17 и выходы Layout Scene Package названы в реконструкции.

**Закрыть:** первичный документ/registry record, operations, required/optional inputs, output schema, validation, acceptance и downstream consumers.

## 4. Отдельный поток: repository forensics

Порядок:

1. Сверить актуальный список 91 репозитория и default branch.
2. Для каждого репозитория получить доступные recursive trees на default branch; отдельно записать недоступные/ошибочные ответы.
3. Для репозиториев с AAPS-сигнатурами и подтверждёнными соседними артефактами расширить проверку на все branches/tags/releases.
4. Для каждого кандидата выполнить path history, rename-aware history и поиск в PR patches/reviews.
5. Получить доступные Git refs в mirror; проверить Git objects и LFS.
6. Сопоставить найденное с forks/network и релизными архивами, где API это позволяет.
7. Зафиксировать недоступные surfaces как UNAVAILABLE, а не как NOT FOUND.

**Не повторять без новой причины:** root README scan, общий code search по тем же ID и те же четыре AAPS-ветки, уже описанные в MI-011. Повтор разрешён при новом path, ref, repo, archive, query signature или расширении доступа.

## 5. Отдельный поток: ecosystem capability mapping

| Домен | Проверяемый владелец-кандидат | Правило |
|---|---|---|
| Composition primitives / intent composition | SINGULYAR Crystal | HISTORICAL reference; не объявлять C12 и не менять Space Manifest |
| Layout authoring prototype | SINGULYAR LADOM | Prototype only; проверить schema/API и отсутствие production runtime |
| Generic DAG mathematics | COMMONS TaskGraph | Reuse через pinned read-only adapter; не создавать второй scheduler |
| Production gates / QC / sign-off | GENESIS | GENESIS остаётся владельцем своих gates и production verdicts |
| Human consent / communication | SINGULYAR | Не создавать конкурирующий communicator; никакой live send в recovery |
| AAPS cross-project mapping | AAPS | Read-only until explicit contract and owner approval |

Для каждого кандидата обязательны source pin, license, tests, maturity, owner, API, side effects, permissions, data lifecycle и rollback.

## 6. Решения на развилках

### Если найден исходный MCR

- сохранить точные байты и digest;
- подтвердить authority и версию;
- сравнить с REC-001/002/003 и machine-readable reconstruction;
- оформить field-level diff и discrepancy log;
- не заменять исходник нормализованной копией.

### Если найдены все отдельные исходные спецификации, но не найден единый MCR

- не заявлять, что восстановлен оригинальный MCR;
- предложить derived registry index, который ссылается на оригинальные cycle specs;
- сохранить происхождение каждого поля и каждого edge;
- получить отдельное решение владельца до canonical designation.

### Если часть исходников не найдена

- сохранить dossiers и все найденные оригиналы;
- отсутствующие части оставить UNKNOWN;
- итог recovery campaign может быть PASS только как bounded search closeout;
- canonical registry и executable DAG остаются BLOCKED.

### Если найдены противоречия

- не выбирать значение по новизне или правдоподобию;
- зафиксировать обе версии и их lineage;
- запросить/получить явное решение владельца;
- до решения поле и зависящие от него edges остаются BLOCKED.

## 7. Приоритеты и зависимости

| Приоритет | Пакет | Зависимость |
|---|---|---|
| P0 | Baseline, repo/ref inventory, access limits | Уже имеющиеся REC/MI документы |
| P0 | Git mirror/object forensics для доступных репозиториев | Доступ read-only к repos и refs |
| P1 | C12/C13/C14/I74/I75 targeted recovery | P1 source inventory |
| P1 | C16/C17/F28 targeted recovery | P1 source inventory |
| P1 | Transcript/working-pack reconciliation | Доступ к точным архивам |
| P2 | Field-level reconciliation и edge authority | ORIGINAL/HISTORICAL candidates |
| P2 | Canonical/derived registry decision | Восемь dossiers + authority review |
| P2 | Schema/validator/negative tests | Решение о структуре registry |
| P3 | Executable DAG / runtime integrations | Отдельные approved contracts и owner permissions; не часть текущего recovery |

Сроки в календарных днях не фиксируются до получения полного объёма refs, доступности mirror/LFS и оценки найденных архивов. Переходы управляются evidence gates, а не искусственными датами.

## 8. Метрики и отчётность

Отчитываться по каждому циклу и источниковой поверхности:

- repositories inventoried / accessible / unavailable;
- recursive trees inspected / not inspected;
- refs enumerated / not enumerable;
- commits/PRs/archives inspected;
- candidates found / rejected / pending;
- ORIGINAL / HISTORICAL / RECONSTRUCTED / UNKNOWN counts;
- fields verified / unknown / conflicted;
- edges source-backed / reconstructed / non-executable;
- exact SHA coverage;
- exact HEAD and CI run IDs, если они существуют.

Запрещено использовать общий процент «готовности MCR», который скрывает критические UNKNOWN или конфликтующие источники.

## 9. Definition of Done

**Recovery campaign DONE:**
- declared scope exhausted;
- source coverage and limitations recorded;
- all eight cycle dossiers reconciled to found sources;
- every claim has provenance or UNKNOWN;
- discrepancies and negative findings documented;
- no false canonical promotion;
- next-step handoff is reproducible.

**Canonical MCR DONE:**
- дополнительно выполнены все требования Canonical registry PASS из TZ-001;
- authority decision recorded;
- schema/validator/negative tests pass on exact HEAD;
- independent review completed;
- owner approval recorded.

Если оригиналы не найдены, Recovery campaign может быть DONE с итогом NOT LOCATED WITHIN DECLARED SCOPE; Canonical MCR при этом остаётся BLOCKED. Это не считается провалом процесса и не разрешает заполнить пробелы догадками.

## 10. Ближайшие исполнимые действия

1. Расширить поиск с default trees на доступные refs, PR history, deleted/renamed paths и LFS для приоритетных репозиториев.
2. Проверить точные архивы/working packs из conversation history и записать их как CHAT-RECOVERED/HISTORICAL, если они не являются первичными источниками.
3. Сформировать source inventory для каждого из восьми циклов по таблице раздела 3.
4. Сверить найденные версии с REC-001/002 и восемью dossiers; обновлять только новые evidence records.
5. После появления ORIGINAL candidates выполнить field-level reconciliation и подготовить решение о canonical или derived registry.

## 11. Проверка документационного коммита

На документационном HEAD faa28b17b2a6c19b82c24a9359aada6cf129cb40 все три push-triggered workflow завершились SUCCESS:

- AAPS Registry Tooling — run 50285925125; валидатор cycle inventory, 29 тестов AAPS/tests, 18 тестов GENESIS integration, 9 тестов SINGULYAR integration, 14 дополнительных тестов quality evidence adapter, compileall.
- pentad — run 50285925203.
- genesis-v05-watch — run 50285925231.

Это доказательство CI только для указанного SHA. Любой последующий commit требует проверки заново. PR #45 остаётся Draft и не слит.

**Текущий статус:** ACTIVE. Оригинальный MCR и полные исходные спецификации восьми циклов пока NOT LOCATED IN THE INSPECTED SOURCES. Документационный коммит проверен CI; это не подтверждает оригинальность MCR, полноту cycle contracts или production readiness. Производственные действия и canonical promotion не разрешены.
