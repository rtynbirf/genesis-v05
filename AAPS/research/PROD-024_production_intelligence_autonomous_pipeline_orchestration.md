# PROD-024 — Production Intelligence & Autonomous Pipeline Orchestration

**Дата:** 2026-12-17  
**Статус:** PROPOSED — исследовательское досье; не утверждённая спецификация цикла или production-архитектура.  
**Область:** планирование, зависимости, исполнение, координация специализированных исполнителей, ресурсы, восстановление, наблюдаемость, версии, approvals и контролируемая оптимизация анимационного производства.

## 1. Исследовательский вопрос

Как построить производственную нервную систему, которая координирует полный цикл AAPS, сохраняет прогресс при сбоях, понимает зависимости артефактов, выбирает подходящие ресурсы и обнаруживает узкие места — при этом не получает права незаметно менять художественный канон или обходить человеческое утверждение?

**Основной тезис:** отделить производственное состояние и оркестрацию от интеллектуальной работы отдельных циклов. Оркестратор управляет тем, *кто, что, когда и на каких условиях выполняет*; специализированные циклы отвечают за предметную работу и качество своих результатов. Автономность должна быть ограничена контрактами, политиками, бюджетами и approval gates.

## 2. Синтез мировых практик

### 2.1 Durable Execution — Temporal

Документация Temporal описывает долговечные workflow execution, которые могут переживать падения worker-процессов, сетевые таймауты и длительные ожидания человеческого решения. Результаты завершённых Activities сохраняются в истории исполнения; после восстановления workflow продолжает работу, не повторяя успешно завершённые действия. Важны границы Activities, retries, signals, timeouts и idempotency.

**Вывод AAPS:** производственный прогресс нельзя хранить только в памяти агента или в текущем чате. Нужен долговечный журнал исполнения и явные точки восстановления. Повторный запуск должен безопасно различать уже выполненную работу, незавершённую операцию и внешнее действие с неизвестным результатом.

Источники:
- https://docs.temporal.io/ai
- https://docs.temporal.io/workflow-execution
- https://temporal.io/pages/durable-agent-orchestration-white-paper
- https://temporal.io/blog/the-durable-execution-behind-always-on-agents

### 2.2 Human-in-the-loop — approval как состояние процесса

Reference architecture Temporal описывает one-shot approval gates и многошаговые взаимодействия с человеком через durable signals/updates. Workflow может ждать решения, возобновляться после него и применять timeout/expiry policy.

**Вывод AAPS:** approval — не комментарий в чате и не флаг, который агент может сам выставить. Это отдельное состояние, привязанное к точному артефакту, версии, diff, параметрам действия, полномочиям reviewer и сроку действия решения. Одобрение одной версии не одобряет последующие изменения.

Источник: https://go.temporal.io/platform-hub/ai-engineering/ai-reference-architecture

### 2.3 OpenCue — специализированное управление render farm

OpenCue — открытая render-management система для VFX и анимации. Она дробит задания на jobs/layers/frames, распределяет их по очередям и вычислительным ресурсам, поддерживает зависимости, метки узлов, параллельное исполнение и on-prem/cloud/hybrid deployment.

**Вывод AAPS:** не создавать собственный render farm scheduler без доказанной необходимости. Render execution должен быть адаптером к специализированному backend, а производственный оркестратор — управлять задачами более высокого уровня и принимать нормализованные статусы.

Источники:
- https://docs.opencue.io/docs/concepts/opencue-overview/
- https://docs.opencue.io/
- https://github.com/AcademySoftwareFoundation/OpenCue

### 2.4 Argo Workflows — DAG и параллельные вычисления

Argo Workflows — container-native workflow engine для Kubernetes. Поддерживает последовательные шаги и DAG-зависимости, а также параллельные вычислительные задания.

**Вывод AAPS:** независимые ветви производства можно выполнять параллельно, но только после проверки входных контрактов. DAG полезен для планируемых зависимостей; длительные ожидания, интерактивные approvals и сложное восстановление могут потребовать отдельного durable-workflow слоя. Не нужно насильно выбирать один инструмент для всех классов задач.

Источник: https://argoproj.github.io/argo-workflows/

### 2.5 MLflow — компоненты dependency-aware orchestration

Материалы MLflow перечисляют базовые компоненты оркестрации: dependency/asset graph, scheduler/executor, event-driven triggers, contract checks, idempotent runtimes, классифицированные retries, lineage/metadata store и tracing.

**Вывод AAPS:** задача не должна зависеть от неявного порядка запуска или только от имени файла. Её входы, выходы, версии и проверки должны быть объявлены в контракте. Событие изменения upstream-артефакта должно запускать анализ влияния, а не безусловную перегенерацию всего downstream.

Источник: https://www.mlflow.org/articles/tags/orchestrating-machine-learning-pipelines/

### 2.6 AYON — production tracking, publishing и версии

AYON позиционируется как pipeline platform для анимационных и VFX-студий. Включает publishing, versioning, naming, approval workflows, asset tracking, интеграции с DCC и API.

**Вывод AAPS:** изучить AYON как кандидат на production tracking и asset/publish management. AAPS не должна автоматически заменять готовый production-tracking продукт. Сначала проверить интеграционные API, лицензию, deployment, соответствие модели данных и стоимость эксплуатации.

Источники:
- https://ynput.io/ayon/
- https://docs.ayon.dev/

### 2.7 Специализированные агенты вместо монолитного суперагента

Документация Dapr Agents описывает сочетание специализированных агентов, центральной координации и workflow/event-driven подходов. Temporal также подчёркивает границы ответственности, полномочия, масштабирование и жизненный цикл отдельных capability.

**Вывод AAPS:** агент выделяется не потому, что «много агентов — современно», а когда у него есть самостоятельная ответственность, ограниченный набор инструментов, ясный контракт, отдельная политика безопасности и измеримое преимущество. Несколько ролей внутри одного процесса зачастую проще и надёжнее, чем несколько автономных агентов.

Источники:
- https://docs.dapr.io/developing-ai/dapr-agents/dapr-agents-core-concepts/
- https://temporal.io/pages/durable-agent-orchestration-white-paper

## 3. Архитектурная граница и предотвращение дублирования

По README AAPS подтверждены направления RI-011, WM-012, MO-013, FE-014, AU-015, ED-016, RI-017, VFX-018, CA-019, ACT-020, CI-021 и NAR-022. Полный Master Cycle Registry и полные спецификации всех циклов не были доступны для окончательной сверки.

| Существующая область | Предлагаемая ответственность |
|---|---|
| RI-011 Research Intelligence | Исследование технологий и предложения по интеграции |
| RI-017 Rendering Intelligence | Специфика рендеринга, render jobs, ресурсы рендера и оптимизация |
| WM-012 World Model | Модель мира и Scene State Model |
| NAR-022 Narrative Intelligence | Причинность и драматургическая модель истории |
| C12/C13/C14 | Композиция, камера, storyboard/animatic |
| C16/C17 | Визуальное производство и документация/continuity |
| PROD-024 — кандидат | Сквозная координация задач, зависимостей, состояний, approvals, ресурсов и производственных событий |
| Внешний tracking/backend | Возможный исполнитель/система учёта через адаптер, не новый владелец канона |

**Правило границы:** PROD-024 не решает, хорош ли кадр художественно, как должен выглядеть персонаж, какой сюжет каноничен или как оптимизировать конкретный рендер. Он проверяет готовность входов, запускает профильный цикл, собирает результаты, управляет статусами и обеспечивает аудит.

## 4. Предлагаемая модель производственных объектов

### 4.1 Production Project
- project_id, project_version;
- production profile and scope;
- connected cycle registry version;
- policy set and budgets;
- artifact storage references;
- owners and approval roles;
- lifecycle state.

### 4.2 Work Item
- work_item_id, type, owner_cycle;
- objective and acceptance criteria;
- required input contracts;
- expected output artifacts;
- dependency IDs;
- priority and deadline;
- resource class and budget;
- retry/timeout/cancellation policy;
- idempotency key;
- approval requirements;
- provenance and execution history.

### 4.3 Artifact
- artifact_id, type, version;
- immutable content hash;
- producer cycle and execution ID;
- parent input references;
- schema/contract version;
- validation results;
- approval state;
- storage URI;
- lineage and supersession links.

### 4.4 Execution
- execution_id, work_item_id;
- workflow definition/version;
- attempt number;
- worker/tool/model/backend identity;
- started/updated/completed timestamps;
- state and progress events;
- logs, metrics, errors;
- resource usage;
- retry/compensation history;
- final artifact references.

### 4.5 Approval Record
- approval_id;
- exact artifact/version/diff;
- requested action and parameters;
- reviewer role and identity;
- decision, rationale and timestamp;
- expiry and revocation policy;
- scope of authorization.

## 5. Production State Machine

Предлагаемые состояния work item:

DRAFT → READY → QUEUED → RUNNING → VALIDATING →  
- SUCCEEDED  
- NEEDS_APPROVAL → APPROVED / REJECTED  
- RETRY_WAIT → QUEUED  
- BLOCKED  
- FAILED  
- CANCEL_REQUESTED → CANCELLED  
- SUPERSEDED

Состояния не должны быть свободным текстом. Для каждого перехода задаются:
- допустимый источник и целевое состояние;
- инициирующее событие;
- проверяемые preconditions;
- actor/authority;
- side effects;
- audit record;
- timeout и recovery policy.

FAILED не равнозначен RETRY_WAIT: неисправимая ошибка, исчерпание бюджета, отмена и временная недоступность требуют разных действий.

## 6. Dependency & Artifact Graph

Граф должен представлять:
- task dependencies;
- artifact dependencies;
- version relationships;
- data contracts;
- validation gates;
- approval gates;
- resource constraints;
- cross-cycle triggers.

Для каждого ребра:
- producer and consumer;
- required artifact type/version;
- schema compatibility;
- freshness policy;
- invalidation rule;
- optional/required status;
- reason and provenance.

### Impact Analysis

При изменении upstream-артефакта система:
1. определяет его точную версию и diff;
2. находит downstream consumers;
3. проверяет, какие поля/семантические контракты затронуты;
4. вычисляет затронутую часть графа;
5. помечает результаты как valid / needs review / stale / invalid;
6. предлагает минимальный набор повторных работ;
7. получает approval, если затронуты защищённые решения;
8. сохраняет связь между старым и новым результатом.

Не пересчитывать всё «на всякий случай»; не оставлять устаревшие артефакты незаметно активными.

## 7. Durable Orchestration & Execution

Предлагаемые компоненты:
- **Workflow Coordinator** — долговечное состояние процесса;
- **Scheduler** — выбор времени и очереди запуска;
- **Dispatchers** — передача задач backend-исполнителям;
- **Workers/Adapters** — вызов DCC, render manager, AI tools, validators;
- **Artifact Registry** — ссылки, версии и lineage;
- **Event Log** — append-only история;
- **Policy & Approval Service** — полномочия и human gates;
- **Observability** — метрики, логи, traces и production dashboard.

Длительная операция должна иметь durable execution record. Перезапуск координатора не должен сбрасывать завершённые шаги или терять ожидание внешнего события.

## 8. Idempotency, retries, timeouts и recovery

### 8.1 Idempotency
Каждое внешнее действие получает ключ идемпотентности, основанный на идентичности намерения и версии входов. Повторная доставка команды не должна создавать второй publish, дублирующий файл или повторно списывать ресурс.

### 8.2 Retry classification
- transient infrastructure error — ограниченный retry с backoff/jitter;
- rate limit — retry после указанного окна;
- invalid input/schema — не повторять без исправления;
- deterministic content failure — отправить на диагностику/repair;
- authorization failure — остановить и запросить полномочие;
- unknown outcome — сначала проверить внешний side effect, затем решать, можно ли повторять.

### 8.3 Timeouts
Разделять:
- queue wait timeout;
- activity execution timeout;
- heartbeat/progress timeout;
- approval wait deadline;
- overall workflow deadline.

### 8.4 Recovery
- resume from durable checkpoint;
- isolate failed branch;
- reconcile unknown external outcome;
- compensate reversible side effects;
- mark non-reversible actions for manual recovery;
- preserve failed logs and artifacts for diagnosis.

Не использовать безусловный «retry forever». Для каждой операции есть лимит попыток, времени, стоимости и escalation path.

## 9. Resource & Scheduling Intelligence

Ресурсная модель учитывает:
- CPU/GPU type and memory;
- RAM and disk;
- software/DCC availability;
- licenses and concurrency;
- network/storage locality;
- expected duration and uncertainty;
- task priority and deadline;
- energy/cost budget;
- human specialist availability;
- queue fairness and starvation prevention.

Планировщик оптимизирует не только скорость. Целевая функция — компромисс между сроком, стоимостью, качеством, доступностью ресурсов, риском и справедливостью очередей.

Для AAPS важно разделить:
- render scheduling — RI-017/OpenCue adapter;
- general workflow scheduling — PROD-024;
- model/tool quota scheduling — соответствующий provider adapter;
- human scheduling — approval and review queue.

Автоматическая смена качества, разрешения, sample count или художественных настроек запрещена без явного policy и требуемого approval.

## 10. Multi-Agent Coordination

Предлагаемые роли, которые могут быть функциями, агентами или обычными сервисами:

- Production Planner — декомпозиция цели на work items;
- Dependency Analyst — построение/проверка графа;
- Scheduler — подбор очереди и ресурсов;
- Cycle Specialist — предметное выполнение;
- Quality Gate — независимая проверка результата;
- Recovery Coordinator — классификация отказа и план восстановления;
- Production Analyst — выявление узких мест;
- Human Supervisor — утверждение защищённых действий.

### Условия выделения отдельного агента

Отдельный агент оправдан, если:
1. у него отдельная область ответственности;
2. вход/выход формализуемы;
3. нужны особые инструменты или контекст;
4. его результат можно независимо проверить;
5. разделение снижает риск или стоимость;
6. есть владелец и операционная политика.

Иначе предпочесть модуль, функцию или этап workflow.

### Координационные правила
- typed contracts вместо обмена произвольными prompt-строками;
- минимально необходимые полномочия;
- ограниченные бюджеты и максимальное число handoffs;
- запрет бесконечной делегации;
- независимая проверка высокорисковых результатов;
- event log для каждого handoff;
- supervisor не может подменить approval человека.

## 11. Human Approval & Governance

Требовать approval для:
- изменения канонической истории, мира, идентичности и стиля;
- принятия новых архитектурных законов и изменения Master Cycle Registry;
- публикации/выпуска финального продукта;
- удаления или перезаписи утверждённых артефактов;
- изменения бюджета/политики выше делегированного лимита;
- изменения качества/содержимого, влияющего на художественное намерение;
- внешних действий с существенными последствиями.

Автоматически разрешать только заранее делегированные, обратимые и ограниченные действия: например, повторить временно упавшую проверку, создать диагностический отчёт или пересчитать затронутый промежуточный кэш.

Approval привязывается к точному diff и параметрам. Изменение входа после одобрения аннулирует решение, если policy не говорит обратного.

## 12. Observability & Production Intelligence

Для каждого Work Item показывать:
- текущее состояние;
- владельца и зависимые задачи;
- время в очереди и время исполнения;
- прогресс и heartbeat;
- текущий backend/worker;
- потреблённые ресурсы;
- попытки и причины retry;
- блокирующие approvals;
- lineage outputs;
- риск срыва deadline;
- ссылки на logs, traces, artifacts.

### Производственные метрики
- lead time / cycle time;
- queue wait time;
- throughput;
- work-in-progress;
- blocked time;
- first-pass success;
- retry and failure rates by class;
- recovery time;
- artifact invalidation/rework rate;
- resource utilization and cost per accepted output;
- approval latency;
- escaped defects;
- quality acceptance rate;
- stale dependency rate.

Не оптимизировать метрику в отрыве от качества: сокращение render time ценой ухудшения кадра не является улучшением системы.

## 13. Failure Detection & Self-Healing

Предлагаемый контур:
1. Observe — событие, метрика, heartbeat или contract failure.
2. Diagnose — классификация ошибки и локализация владельца.
3. Contain — остановка только затронутой ветви или опасного действия.
4. Recover — retry, resume, rollback, compensation или manual escalation.
5. Verify — независимая проверка восстановленного состояния.
6. Learn — запись причины и предотвращающей меры.
7. Monitor — проверка повторного появления.

Автоматический ремонт должен быть ограничен известными безопасными классами. Если причина неясна или ремонт меняет художественный результат, система обязана остановиться и запросить решение.

## 14. Production Optimization & Evolution

Оптимизация проводится циклом:
- baseline;
- bottleneck hypothesis;
- proposed change;
- isolated experiment;
- measurable result;
- regression checks;
- approval;
- staged rollout;
- rollback criteria;
- monitoring.

Система может самостоятельно рекомендовать:
- переставить независимые задачи;
- изменить размер batch;
- перенаправить задачу на совместимый worker;
- повторно использовать проверенный кэш;
- предложить новый инструмент;
- обнаружить избыточную проверку;
- сократить ненужные handoffs.

Но не должна самостоятельно:
- менять художественные критерии;
- переписывать канонические данные;
- удалять исторические артефакты;
- повышать бюджет без лимита;
- публиковать финал без release approval;
- менять права или секреты.

## 15. Предлагаемые архитектурные законы — PROPOSED

- PROD-L01: Production Progress Must Be Durable and Recoverable.
- PROD-L02: Every Work Item Has Typed Inputs, Outputs and Acceptance Criteria.
- PROD-L03: Dependencies Are Explicit and Version-Aware.
- PROD-L04: Artifact Lineage Is Preserved.
- PROD-L05: External Side Effects Require Idempotency or Reconciliation.
- PROD-L06: Retries Are Classified, Bounded and Observable.
- PROD-L07: Workflow Orchestration Is Separate from Domain Execution.
- PROD-L08: Specialized Agents Are Created Only for Measurable Responsibility Boundaries.
- PROD-L09: Human Approval Is a Durable, Scoped and Auditable State.
- PROD-L10: Approval Applies Only to the Exact Reviewed Version and Parameters.
- PROD-L11: Resource Optimization Cannot Silently Reduce Artistic Quality.
- PROD-L12: Failures Are Isolated to the Smallest Safe Scope.
- PROD-L13: Autonomous Recovery Must Be Bounded and Verified.
- PROD-L14: Production Optimization Requires Baselines and Regression Tests.
- PROD-L15: Production Metrics Must Balance Throughput, Cost, Reliability and Quality.
- PROD-L16: No Autonomous Agent May Rewrite Canonical Project Truth.
- PROD-L17: All Important State Transitions Are Auditable.
- PROD-L18: Rollback and Supersession Are Designed Before Integration.

Все пункты — предложения, не утверждённые законы AAPS.

## 16. Предлагаемый пилот

Пилотировать не весь мультфильм, а небольшой end-to-end вертикальный срез:
- один sequence;
- 2–3 shots;
- несколько upstream artifacts;
- storyboard/animatic handoff;
- один visual generation task;
- один render job;
- automated validation;
- один human approval;
- один намеренно вызванный сбой;
- одна версия upstream-артефакта, меняющая downstream dependency.

Сравнить:
1. ручной запуск по чек-листу;
2. обычный DAG orchestration;
3. durable workflow + artifact graph + policy gates.

Тесты:
- worker падает после завершённой операции, но до ответа координатору;
- повторно приходит одно и то же событие;
- внешняя операция завершилась, но подтверждение потеряно;
- approval задерживается на сутки;
- upstream artifact изменён после downstream generation;
- одна ветвь падает, параллельная ветвь завершается;
- worker не имеет нужного GPU/плагина/лицензии;
- бюджет/дедлайн достигнут;
- попытка агента выполнить запрещённое действие.

Оценивать корректность восстановления, отсутствие дубликатов, полноту lineage, качество выходов, стоимость, latency, долю ручных вмешательств и понятность аудита.

## 17. Метрики и критерии

Не создавать единый Production Intelligence Score. Измерять:
- successful resume rate;
- duplicate side-effect rate;
- dependency correctness;
- stale artifact detection;
- recovery time;
- failure isolation;
- approval correctness;
- unauthorized action count;
- queue fairness;
- throughput;
- cost per accepted artifact;
- quality regression rate;
- audit completeness;
- human intervention rate;
- maintenance burden.

Пороговые значения определять по baseline пилота. Любое нарушение авторизации или изменение канона без approval — блокирующий дефект, а не усредняемая метрика.

## 18. Риски и ограничения

- Durable workflow engine сам по себе не гарантирует корректность внешних side effects.
- Exactly-once execution в распределённой среде нельзя предполагать; нужны idempotency и reconciliation.
- Слишком мелкая декомпозиция создаёт overhead и увеличивает число отказов.
- Агентные handoffs могут размножать ошибки и стоимость.
- Метрики могут стимулировать нежелательное поведение, если игнорировать художественное качество.
- Универсальный оркестратор может дублировать функции AYON, OpenCue или DCC pipeline.
- Vendor lock-in и эксплуатационная сложность должны оцениваться заранее.
- Облачные workers и модели требуют контроля секретов, лицензий, данных и стоимости.
- Человеческие approvals могут стать узким местом; нужно улучшать качество review, а не обходить его.
- Автоматический self-healing не должен маскировать повторяющуюся первопричину.
- Полный Master Cycle Registry пока не проверен, поэтому финальная карта зависимостей предварительна.

## 19. Предлагаемое решение

**Рекомендация:** исследовать PROD-024 как сквозной Production Orchestration & Governance layer, не как монолитного «главного агента» и не как замену существующим специализированным циклам.

Архитектурный принцип:
- durable workflow — управляет жизненным циклом;
- dependency/artifact graph — определяет готовность и влияние изменений;
- specialized cycles — выполняют предметную работу;
- adapters — связывают DCC, render manager, storage и внешние инструменты;
- policy/approval service — ограничивает автономию;
- observability/event log — делает процесс объяснимым и восстанавливаемым.

Кандидаты для ограниченного изучения/пилота: Temporal для durable orchestration; OpenCue для render scheduling; AYON для production tracking/publishing; Argo Workflows для контейнерных DAG-задач. Не выбирать технологический стек до проверки требований, интеграций, лицензий, стоимости и операционной нагрузки.

**Не утверждено:** производственный ID PROD-024, новые архитектурные законы, обязательное использование Temporal/AYON/OpenCue/Argo, права автономных агентов, интеграции в Master Cycle Registry и запуск production-пилота.

## 20. Источники

1. Temporal — Durable AI: https://docs.temporal.io/ai
2. Temporal — Workflow Execution: https://docs.temporal.io/workflow-execution
3. Temporal — Durable agent orchestration white paper: https://temporal.io/pages/durable-agent-orchestration-white-paper
4. Temporal — Durable execution behind always-on agents (Dec 11, 2026): https://temporal.io/blog/the-durable-execution-behind-always-on-agents
5. Temporal Platform Hub — AI Reference Architecture / Human-in-the-loop: https://go.temporal.io/platform-hub/ai-engineering/ai-reference-architecture
6. OpenCue — Overview: https://docs.opencue.io/docs/concepts/opencue-overview/
7. OpenCue — Documentation: https://docs.opencue.io/
8. Argo Workflows — Official documentation: https://argoproj.github.io/argo-workflows/
9. MLflow — Dependency-aware orchestration concepts: https://www.mlflow.org/articles/tags/orchestrating-machine-learning-pipelines/
10. AYON — Pipeline platform: https://ynput.io/ayon/
11. AYON — Developer documentation: https://docs.ayon.dev/
12. Dapr Agents — Core concepts: https://docs.dapr.io/developing-ai/dapr-agents/dapr-agents-core-concepts/

**Доказательная оговорка:** документация Temporal, OpenCue, Argo и AYON подтверждает описанные возможности соответствующих продуктов, но не доказывает, что какой-либо из них автоматически подходит AAPS. Материалы поставщиков имеют продуктовый интерес. Архитектурные предложения требуют проверки на пилоте с реальными DCC, форматами артефактов, версиями, лицензиями и бюджетами. PROD-024 остаётся исследовательской концепцией.
