# AAPS-MI-019 — Семантическая оценка исходных позиций: первая партия (SRC-POS-0001..0030)

**Дата:** 2026-12-18  
**Статус:** FIRST-PASS ASSESSMENT / PROPOSAL ONLY / NOT IMPLEMENTED  
**Проверенная ветка на момент партии:** 6d7ae87bd655e24a1ad6adfe9b414c66ac5837d1  
**Источник:** AAPS/source/PRODUCTION_INVENTORY_SOURCE_v1.txt  
**Реестр происхождения:** AAPS/source/production_position_registry.v0.1.0.jsonl  
**SHA-256 исходного inventory:** 22b293d9725767ffb3e61b7a8fbafefc88e2004b07a1b5d868bb76742a96205d  
**Git blob SHA реестра:** a564b0f525e59dddb4634a2d3e364e259398443e

## 1. Результат партии

Семантически оценены 30 из 1 585 исходных позиций — вся первая исходная группа (Stage 1, project formation and production strategy), SRC-POS-0001..SRC-POS-0030, исходные строки 22–51.

- 30 уникальных assessment IDs: AAPS-SRC-ASSESS-0001..0030.
- Все 30 assessment IDs связаны с существующими source IDs и исходными строками.
- Исходный source registry не изменён: его 1 585 записей по-прежнему имеют UNASSESSED / UNASSIGNED.
- Отдельный append-only assessment ledger содержит 30 оценок; 1 555 позиций ещё не оценены.
- Все решения имеют статус NOT_IMPLEMENTED_BY_THIS_ASSESSMENT и полномочие ASSESSMENT_PROPOSAL_ONLY.

Это не перенос 30 позиций в обязательный производственный процесс. Это первая смысловая оценка их назначения, применимости, владельца, уже существующего покрытия, пробелов и альтернатив.

## 2. Сводка оценок

### Disposition

| Решение | Количество |
|---|---:|
| retain | 14 |
| transform | 13 |
| combine | 2 |
| test | 1 |

### Applicability

| Применимость | Количество |
|---|---:|
| CORE | 16 |
| CONDITIONAL | 12 |
| OPTIONAL | 2 |

### Ownership / reuse state

| Состояние | Количество |
|---|---:|
| PARTIAL | 15 |
| EXISTING_OWNER | 12 |
| GAP_UNVERIFIED | 2 |
| DUPLICATE_RISK | 1 |

Полная построчная оценка, включая rationale, зависимости-связи, альтернативы, evidence refs, uncertainty и reopening condition, находится в [production_position_assessment_ledger.v0.1.0.jsonl](../source/production_position_assessment_ledger.v0.1.0.jsonl).

## 3. Главные архитектурные выводы

### 3.1 Не смешивать разные измерения проекта

В исходном пункте 1 перечислены разные формы произведения: полнометражная работа, короткий формат, сериал, эпизод, образовательное видео и реклама. В целевой модели AAPS поле production_modes одновременно содержит производственные методы (2D, 3D, stop-motion, hybrid) и формы/контексты продукта (episodic series, short-form social, feature long-form).

Это разные измерения. Их следует развести как минимум на:
- product/work form and scope;
- production technique/capability route;
- distribution destination;
- delivery/container profile.

Одна работа может иметь несколько deliverables, сочетать методы и менять канал распространения без изменения своей идентичности. Нельзя делать из этих измерений одно обязательное поле выбора.

### 3.2 Цель, аудитория и творческая идентичность — входы, но не один числовой KPI

Основная цель, аудитория и творческая концепция сохраняются как важные входы. При этом:
- audience profile шире возрастной категории;
- эмоциональное воздействие — проверяемая гипотеза, не гарантированный показатель;
- образовательная, информационная и развлекательная цели могут сосуществовать;
- жанр и поджанр — описательные метаданные, а не gates.

Возрастная классификация, число серий, платформа, точная длительность и технический профиль применяются по контексту, а не становятся обязательными для любого проекта.

### 3.3 Производственный метод — кандидат маршрута, не ранний lock

Позиция 15 преобразована: 2D/3D/stop-motion/hybrid и другие методы должны рассматриваться как candidate routes, сравниваемые по цели, доступным capability contracts, ограничениям и результатам пилота. Несколько вариантов могут сосуществовать. Выбор метода не должен закрывать другие направления до достаточных доказательств.

### 3.4 Повторно использовать владельцев, а не строить дубликаты

Для Stage 1 уже найдены и сопоставлены:
- GENESIS G0–G7, production manifest, project/episode artifacts, human signoff, safety/science cards, decisions/issues logs;
- COMMONS TaskGraph через существующий AAPS adapter — для графовой математики, но не для автоматического исполнения;
- AAPS target blueprint, capability reuse map, quality coverage и evidence-labelled reuse research;
- Git history, release manifests и SHA-256 — для версий и целостности артефактов.

Поэтому не предлагается второй task manager, generic DAG solver, version-control engine, approval engine или QA engine. AAPS должен связать существующие возможности и добавить только подтверждённые межсистемные контракты.

### 3.5 Реальные пробелы остаются видимыми

В первой партии отмечены неполные или не подтверждённые сквозные контракты:
- формальная project brief / outcome schema;
- универсальный audience profile;
- многоканальные delivery profiles;
- метод проверки эмоциональных гипотез;
- ресурсный и финансовый ledger;
- schedule data и capacity model;
- cross-system capability availability and permission inventory;
- media storage lifecycle, backup and restore evidence;
- общий event envelope для изменений между владельцами;
- единый cross-project artifact identity contract.

«Не найдено в ограниченном аудите» не означает «этого нигде нет». Такие пункты имеют PARTIAL или GAP_UNVERIFIED, а не объявляются отсутствующими безусловно.

## 4. Состав и контракты данных

Ledger находится в AAPS/source/production_position_assessment_ledger.v0.1.0.jsonl. Структура описана в [schema](../architecture/source_position_assessment.schema.v0.1.0.json). Проверка выполняется через [validator](../architecture/validate_source_position_assessment_ledger.py), регрессионные проверки — в [test suite](../architecture/test_source_position_assessment_ledger.py).

Каждая запись сохраняет:
- assessment ID и исходный position ID;
- source line, source registry Git blob SHA и исходный inventory SHA-256;
- атомарные идеи, назначение и применимость;
- disposition и собственное решение;
- ownership/reuse state и карту существующих механизмов;
- семантические связи с другими позициями (это не scheduling edges);
- альтернативы, доказательства, неопределённость и условие пересмотра;
- явный запрет на трактовку оценки как реализации или production authority.

Workflow .github/workflows/aaps-target-production-cycle.yml расширен новым валидатором и тестовым модулем. На момент создания этой партии новый валидатор ещё не получил подтверждённый CI PASS; ручная структурная сверка в рамках этой сессии подтвердила 30 уникальных ID, соответствие исходным строкам, совпадение Git blob SHA и отсутствие ошибок в проверенных связях. CI должен подтвердить исполняемую проверку на конкретном HEAD.

## 5. Следующая партия

Следующим высокоценным объектом проверки являются 25 cross-cutting processes SRC-POS-1561..1585: identity, continuity, asset/version, QA, technical validation, tracking, change/risk/dependency, feedback/approval, backup, performance, cost/schedule, rights, data integrity, knowledge, recovery, regression and reporting.

Их приоритет обоснован не исходным порядком списка, а тем, что они пересекают множество доменов и имеют высокий риск дублирования существующих механизмов. После них можно переходить к предметным доменам Stage 2–71, выбирая очередность по зависимостям, пробелам и реальному анимационному пилоту. Это порядок исследовательской работы, не обязательная последовательность производства.

---
**Authority boundary:** this batch assesses source items only. It does not modify the source registry, approve a workflow, create a canonical production stage, authorize execution or change GENESIS ownership.
