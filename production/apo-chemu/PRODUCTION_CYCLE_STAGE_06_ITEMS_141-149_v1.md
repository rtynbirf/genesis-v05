# Production Cycle — Stage 06, items 141–149
## «А ПОЧЕМУ?» — новые ассеты, зависимости, оценки, риски и очередь производства
**Версия:** 1.0  
**Статус:** предложено к ревью (не утверждено)  
**Исходные пункты:** 141–149 файла «ПРОИЗВОДСТВО.txt»  
**Вход:** Scene/Shot Breakdown, Required Asset Inventory и Reuse Assessment (items 126–140)  
**Выход:** Shot List, Asset Breakdown, Production Breakdown и первоначальная очередь производства

> Пакет закрывает производственную аналитику. Его задача — превратить декомпозицию в реалистичный план ресурсов и последовательности работ, показывая стоимость, неопределённость, критические зависимости и риск. Оценка — не обещание фиксированной стоимости: она уточняется по мере тестов и утверждения визуальных решений.

---

## 0. Принципы оценки и планирования

1. **Estimate with basis:** каждая оценка имеет единицу, предпосылки, диапазон, confidence и owner.
2. **Reuse is verified, not assumed:** существующий ассет считается повторно используемым только после проверки identity, качества, технической совместимости и прав.
3. **Separate effort from elapsed time:** трудозатраты, календарная длительность и ожидание зависимостей учитываются отдельно.
4. **Risk is explicit:** неопределённость не прячется внутри оптимистичной цифры.
5. **Critical path matters:** очередь строится по зависимостям и рискам, а не только по удобству исполнителей.
6. **Parallelism has cost:** параллельная работа допустима, если не создаёт конфликт версий и не увеличивает переделки.
7. **Protect downstream quality:** нельзя ускорять работу за счёт пропуска identity, rights, continuity или quality gates.
8. **Scenario traceability:** каждый shot/asset/cost line связан с approved script и breakdown IDs.
9. **Change impact:** изменение сценария/shot design обновляет затронутые оценки и очередь.
10. **Human approval:** baseline бюджета, риска и производственной очереди утверждается уполномоченным владельцем.

## 1. Общие структуры данных

### Asset Creation Record
Asset ID; new/reuse/variant; scope; requirements; dependencies; owner; effort range; calendar range; technical risk; rights status; acceptance criteria; status.

### Shot Estimate Record
Shot ID; shot type; duration; characters; animation; FX; environment; camera; sound/comp; dependencies; effort range by department; confidence; risk reserve; estimate owner.

### Risk Record
Risk ID; cause; event; impact; likelihood; severity; affected shots/assets; trigger; mitigation; contingency; owner; due date; residual risk.

### Production Queue Item
Queue ID; work package; predecessors; required inputs; owner/role; priority; earliest start; target duration; resource demand; gate; completion evidence.

---

## 141. Определение новых ассетов

### Цель
Выявить ассеты, которые отсутствуют в доступной библиотеке либо не могут быть безопасно/качественно переиспользованы.

### Обязательный результат
**New Asset Register**.

### Операции
1. Сравнить Required Asset Inventory с canonical library и Reuse Assessment.
2. Назначить статус NEW, VARIANT_REQUIRED, REBUILD_REQUIRED или REUSE_REJECTED.
3. Для каждого нового ассета определить Asset ID, тип, назначение, usage shots/scenes и владельца.
4. Установить минимально достаточный quality tier и критерии приёмки.
5. Определить зависимости: design, model, rig, texture/material, lookdev, FX setup, validation.
6. Указать права и происхождение исходных материалов.
7. Определить, можно ли создать модульный/reusable asset вместо одноразового.
8. Указать первый требуемый shot/date и критичность.
9. Согласовать новые ассеты с Character/Style Identity и Visual Bible, если применимо.

### Приёмка
- Каждый новый/пересоздаваемый ассет имеет scope, owner, usage и acceptance criteria.
- Нет неочищенных внешних материалов в production inputs.
- **Evidence:** New Asset Register, library comparison, rights/identity check.

### Failure modes
Ассет создаётся без проверки библиотеки → выполнить reuse audit. Нет требований/критериев → не начинать производство. Вариант ошибочно считается новым canonical asset → определить variant relationship.

---

## 142. Определение зависимостей между сценами и ассетами

### Цель
Построить граф зависимостей, позволяющий видеть, какие ассеты, решения и сцены блокируют друг друга.

### Обязательный результат
**Scene–Shot–Asset Dependency Graph**.

### Операции
1. Связать Scene ID → Shot ID → Character/Prop/Location/Environment/FX Asset IDs.
2. Добавить межассетные зависимости: model → rig → animation; environment → layout; FX setup → simulation/cache; render → comp.
3. Отметить shared assets и все downstream consumers.
4. Разделить hard dependencies и soft preferences.
5. Определить циклические зависимости и устранить их через временные интерфейсы/placeholders только с явными ограничениями.
6. Выделить critical path и точки, где задержка блокирует несколько сцен.
7. Зафиксировать version compatibility и условия handoff между отделами.
8. При изменении любого узла вычислять затронутые шоты/сцены и переоценивать impact.

### Приёмка
- Критичные зависимости прослеживаются в обоих направлениях.
- Нет неразрешённых циклов/скрытых блокеров.
- **Evidence:** Dependency Graph, consumer map, critical-path report.

### Failure modes
Shared asset не связан с одним из consumers → coverage audit. Цикл блокирует pipeline → разделить интерфейсы/порядок. Изменение не вызывает impact review → добавить dependency trigger.

---

## 143. Оценка сложности каждого шота

### Цель
Оценить производственную сложность шотов по отдельным измерениям, чтобы определить объём работ и риск.

### Обязательный результат
**Shot Complexity Matrix**.

### Измерения
- character count/performance complexity;
- body/face animation and contact;
- props and interaction;
- camera/layout;
- environment complexity;
- physical simulation/FX;
- VFX/compositing;
- lighting/rendering;
- sound synchronization;
- technical novelty and pipeline risk;
- continuity/iteration sensitivity.

### Операции
1. Оценивать каждый dimension отдельно по единой шкале проекта.
2. Указывать причины оценки и фактические требования.
3. Не складывать разные типы сложности в одну непрозрачную цифру.
4. Выявлять shots, где несколько высоких сложностей накладываются.
5. Отмечать low-confidence estimates и необходимые PoC.
6. Сравнивать сложность с уже выполненными сопоставимыми работами, если данные доступны.
7. Определить shot tier для планирования, сохранив подробный профиль.
8. Пересматривать после storyboard/animatic и технических тестов.

### Приёмка
- Каждый shot имеет прозрачный complexity profile.
- Высокорисковые шоты выделены и имеют следующий шаг проверки.
- **Evidence:** Complexity Matrix, rating rubric, comparable-shot rationale.

### Failure modes
Сложность оценена только по длительности → добавить технические dimensions. Балл без rationale → вернуть на оценку. Новизна скрыта средним баллом → выделить technical risk отдельно.

---

## 144. Оценка производственных затрат

### Цель
Получить обоснованную оценку трудозатрат, календарного времени, инфраструктуры и внешних расходов для сценария и его breakdown.

### Обязательный результат
**Production Cost Estimate** с диапазоном и предпосылками.

### Операции
1. Разложить затраты по departments/work packages: design, modeling, rigging, layout, animation, FX, lighting, rendering, compositing, edit, sound, music, QA, production management.
2. Разделить person-hours/person-days, calendar duration, compute/storage, licenses, outsourcing и contingency.
3. Учитывать повторное использование, но отдельно оценивать адаптацию/проверку.
4. Определить estimate class и уровень зрелости входных данных.
5. Использовать low/base/high scenarios или P-level range, если исторические данные позволяют; не выдавать раннюю оценку за фиксированную смету.
6. Указать rate assumptions, currency, taxes/overheads и дату цен.
7. Определить cost drivers и возможности оптимизации без потери качества.
8. Сопоставить оценки с лимитами Project Charter.
9. Зафиксировать резерв по рискам и объяснить его основание.
10. Обновлять estimate после PoC, animatic и изменения scope.

### Приёмка
- Все значимые затраты имеют basis, range, owner и confidence.
- Разделены труд, календарь и внешние расходы.
- **Evidence:** Cost Model, assumptions register, estimate review, scenario analysis.

### Failure modes
Одна точная цифра без основания → пересчитать диапазоном. Reuse считается бесплатным → добавить адаптацию и QC. Скрыты налоги/лицензии/compute → дополнить модель.

---

## 145. Оценка рисков

### Цель
Выявить угрозы срокам, стоимости, качеству, правам, технической реализуемости и целостности истории до начала производства.

### Обязательный результат
**Production Risk Register** и risk heatmap.

### Категории
Creative/story, schedule, budget, talent/capacity, technical/pipeline, identity/continuity, rights/licensing, data/security, vendor/dependency, audience/safety, quality/rework.

### Операции
1. Для каждого риска определить cause → uncertain event → impact.
2. Оценить likelihood и impact по утверждённой шкале; отделять risk от уже наступившей issue.
3. Связать риск с конкретными shots/assets/departments.
4. Назначить owner, trigger, mitigation, contingency и due date.
5. Определить risk appetite и escalation thresholds.
6. Выделить correlated risks и cascading impact.
7. Проверить наличие резервных вариантов для критических технологий/ассетов/поставщиков.
8. Указать residual risk после mitigation.
9. Проводить review на контрольных точках и при изменении scope.

### Приёмка
- Критические риски имеют владельцев, действия и триггеры.
- Риски не смешаны с дефектами/проблемами, уже наступившими.
- **Evidence:** Risk Register, heatmap, mitigation/contingency plans, review log.

### Failure modes
Риск записан как «может быть проблема» → уточнить cause/event/impact. Нет владельца → назначить. Высокий риск принят без approval → эскалация.

---

## 146. Формирование Shot List

### Цель
Собрать утверждаемую таблицу шотов как единый оперативный список для storyboard, layout и последующих производственных отделов.

### Обязательный результат
**Shot List** с canonical Shot IDs.

### Обязательные поля
Shot ID; scene/sequence; script range; shot purpose; action; characters; props; location/environment; camera intent; duration estimate; animation/FX needs; dependencies; complexity; risk; status; owner; priority; review notes.

### Операции
1. Свести Shot Breakdown, Character/Prop/Location/Environment matrices и complexity profile.
2. Проверить уникальность Shot IDs и полноту coverage.
3. Указать shots, требующие storyboard exploration, proof-of-motion, technical spike или director decision.
4. Отделить required coverage от optional/alternative shots.
5. Зафиксировать provisional/approved status и дату baseline.
6. Обеспечить экспортируемый формат для pipeline и human-readable view.
7. Сверить Shot List с утверждённым сценарием и Scene Breakdown.

### Приёмка
- Shot List полон, уникален, версионирован и трассируется.
- **Evidence:** Shot List export, validation report, script/scene reconciliation.

### Failure modes
Shot List расходится с breakdown → сверка IDs. Необязательные варианты смешаны с baseline → маркировать. Отсутствуют dependencies → дополнить перед планированием.

---

## 147. Формирование Asset Breakdown

### Цель
Сформировать управляемую структуру всех ассетов, их статусов, владельцев, вариантов, зависимостей и потребителей.

### Обязательный результат
**Asset Breakdown Package (ABP)**.

### Содержание
- canonical Asset ID и asset type;
- new/reuse/variant/rebuild status;
- source/provenance/rights;
- identity/style requirements;
- technical requirements and version;
- variants/LODs/representations;
- usage by shots/scenes;
- dependencies and consumers;
- owner, priority, first-needed date;
- effort/cost range and risk;
- acceptance criteria and review gates;
- current status and change history.

### Операции
1. Объединить Required, Reuse и New Asset Registers.
2. Устранить дубли и конфликтующие статусы.
3. Связать ассеты с Shot List и Dependency Graph.
4. Указать reusable modules и approved variants.
5. Проверить provenance, права и identity constraints.
6. Установить asset lifecycle statuses и handoff gates.
7. Сформировать manifest для downstream asset production.
8. Сохранить историю изменений и затронутые шоты.

### Приёмка
- Все необходимые ассеты представлены ровно одной canonical записью (варианты — дочерними records).
- Каждый ассет имеет owner, consumers, status и acceptance criteria.
- **Evidence:** ABP, canonical ID audit, rights/identity/consumer report.

### Failure modes
Несколько canonical records на один ассет → merge с lineage. Ассет не имеет consumers → проверить необходимость. Статус READY присвоен без acceptance → вернуть на review.

---

## 148. Формирование Production Breakdown

### Цель
Свести сценарий, шоты, ассеты, отделы, зависимости, оценки и риски в единый производственный пакет для планирования.

### Обязательный результат
**Production Breakdown Package (PBP)**.

### Содержание
- approved script/version/hash;
- Scene Breakdown and Shot List;
- Asset Breakdown Package;
- work packages/departments;
- shot/asset complexity and effort estimates;
- cost ranges and assumptions;
- dependencies/critical path;
- risk register and contingencies;
- resource/capacity assumptions;
- technical requirements and PoC;
- quality gates and acceptance criteria;
- unresolved questions and change log.

### Операции
1. Сверить все breakdown inputs по версиям.
2. Сформировать work packages по отделам и deliverables.
3. Связать работы с predecessors/successors и resource needs.
4. Определить критический путь и bottlenecks.
5. Отметить неопределённости, требующие теста до baseline.
6. Проверить scope against Project Charter и доступную мощность команды.
7. Провести review с production management, department leads и technical leads.
8. Зафиксировать baseline candidate и открытые условия.
9. Обеспечить единый human-readable package и machine-readable manifest.

### Приёмка
- Пакет связывает scope, assets, shots, cost, schedule dependencies и risks.
- Нет конфликтующих версий входных документов.
- **Evidence:** PBP, dependency report, estimate assumptions, cross-discipline review.

### Failure modes
Breakdown собран из разных версий → синхронизировать snapshots. Не учтены мощности отделов → пересчитать capacity. Рискованные технологии включены без PoC → выделить pre-production spike.

---

## 149. Определение первоначальной очереди производства

### Цель
Сформировать предварительную, dependency-aware очередь работ, которая снижает блокировки и переделки и позволяет начинать с наиболее полезных подготовительных задач.

### Обязательный результат
**Initial Production Queue** и draft milestone map.

### Операции
1. Взять work packages из PBP и dependencies из графа.
2. Определить обязательные predecessors, readiness criteria и owners.
3. Разделить work на parallelizable, sequential и gated.
4. Приоритизировать по critical path, risk reduction, first-needed date, asset reuse и ограничению ресурсов.
5. Выделить ранние PoC/technical spikes для высокорисковых элементов.
6. Не начинать массовое производство ассетов, пока не закрыты критичные identity/style/technical requirements.
7. Определить milestone gates: breakdown approved, design inputs ready, asset first-pass, shot-ready, review-ready.
8. Указать capacity assumptions, WIP limits и точки синхронизации.
9. Сформировать draft schedule range, а не фиктивно точные даты без подтверждённых ресурсов.
10. Провести review с production owner и ответственными отделами; утвердить baseline отдельно.

### Приёмка
- Каждая очередь имеет dependencies, owner, priority и readiness criteria.
- Критические риски получают раннюю проверку.
- Параллельная работа не создаёт конфликтующих версий.
- **Evidence:** Production Queue, dependency graph, milestone draft, capacity review.

### Failure modes
Очередь построена по удобству, а не зависимостям → пересобрать critical path. Не учтён WIP → ограничить параллельные задачи. Даты объявлены без capacity → оставить range и запросить ресурсное подтверждение.

---

## 11. Сквозные gates G141–G149

| Gate | Условие прохождения | Fail-closed действие |
|---|---|---|
| G141 New Assets | Новые ассеты обоснованы и имеют требования/owners | Не запускать asset creation |
| G142 Dependencies | Граф зависимостей полон и без неразрешённых циклов | Не утверждать очередь |
| G143 Shot Complexity | Профиль сложности прозрачен и проверяем | Не фиксировать estimate |
| G144 Cost Estimate | Затраты имеют basis/range/confidence | Не утверждать budget baseline |
| G145 Risk Assessment | Критические риски имеют owner/mitigation/contingency | Эскалировать/блокировать baseline |
| G146 Shot List | Список шотов полный и трассируемый | Не передавать storyboard/layout |
| G147 Asset Breakdown | Canonical assets, rights, consumers и gates согласованы | Не передавать asset production |
| G148 Production Breakdown | Все inputs согласованы и cross-discipline reviewed | Не утверждать production plan |
| G149 Initial Queue | Очередь учитывает зависимости, ресурсы и readiness | Не запускать массовое производство |

Каждый gate хранит критерии и версию, reviewer, timestamp, evidence, результат, исключения и причину отказа.

## 12. Definition of Done этапа 6 (126–149)

- Сценарий полностью разложен по сценам и шотам.
- Shot count обоснован и имеет диапазон/статус зрелости.
- Персонажи, props, локации, окружение, взаимодействия и FX учтены.
- Сложные анимационные/технические действия имеют тесты или владельцев риска.
- Необходимые, повторно используемые и новые ассеты связаны canonical IDs.
- Зависимости и critical path видимы.
- Сложность и стоимость оценены с предпосылками, диапазонами и confidence.
- Риски имеют владельцев и mitigation/contingency.
- Shot List, Asset Breakdown и Production Breakdown согласованы по версиям.
- Первоначальная очередь производства учитывает capacity, WIP и readiness gates.
- Baseline не считается утверждённым до формального решения владельца производства.

**Документ задаёт процесс и критерии; он не означает, что фактическая смета, ресурсы или производственная очередь уже утверждены.**

## 13. Передача в этап 7 — режиссёрская концепция и визуальный язык

Передать:
- approved script snapshot;
- Shot List и Shot IDs;
- Asset Breakdown и canonical IDs;
- Production Breakdown, estimates и risk register;
- dependency graph и initial queue;
- технические spikes/PoC и результаты;
- визуальные/identity constraints и approved references;
- открытые вопросы и baseline conditions.

Этап 7 определяет режиссёрское видение, визуальный язык, camera/staging principles и применимые style/continuity решения. Он не должен переопределять утверждённый смысл истории без change control.

---
