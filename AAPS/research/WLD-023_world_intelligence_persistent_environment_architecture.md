# WLD-023 — World Intelligence & Persistent Environment Architecture

**Дата:** 2026-12-17  
**Статус:** PROPOSED — исследовательское досье; не утверждённый производственный цикл.  
**Область:** каноническое состояние мира, правила, пространство, время, постоянство объектов, окружение, история мира, физические взаимодействия и контроль continuity.

## 1. Исследовательский вопрос

Как сделать так, чтобы мир анимационного произведения существовал как проверяемая модель, а не пересоздавался из описания для каждой сцены?

**Основной тезис:** у мира есть канонические сущности, правила, пространство, время и история изменений. Генеративные модели могут создавать визуальное представление мира, но не должны незаметно переписывать его состояние. Сначала фиксируется состояние и допустимые переходы, затем создаётся визуализация.

Важно различать:
- **World Model** — структурированное представление мира и его состояния;
- **Simulation** — вычисление переходов состояния по правилам;
- **World Generation** — создание новых объектов/локаций/визуальных материалов;
- **Rendering** — получение изображения/видео из состояния и художественных решений.

Один инструмент может участвовать в нескольких этапах, но это не делает их одной ответственностью.

## 2. Что показала мировая разведка

### 2.1 State-aware world models: пикселей недостаточно

Работы 2026 года *From Pixels to States* и *StatePlay* рассматривают ограничение генеративных миров, которые могут выглядеть правдоподобно, но нарушать механику и долгосрочное состояние. В качестве важного принципа обсуждается цикл action → state transition → observation, где состояние хранится явно, а визуальное наблюдение строится на его основе.

**Вывод AAPS:** визуальная правдоподобность не является доказательством continuity. Для важных объектов и событий необходима явная модель состояния, а генерация должна быть обусловлена утверждённым состоянием.

Источники:
- https://arxiv.org/abs/2607.14076
- https://arxiv.org/abs/2607.26754

### 2.2 WorldRuler (2026): правила должны переживать сохранение и загрузку

WorldRuler предлагает исполняемый граф правил и объектов, совместное сохранение правил и состояния, а также привязку формальных объектов к визуальным экземплярам. Отдельно рассматривается ситуация, когда изменение правила затрагивает объект, который в текущем наблюдении не виден.

**Вывод AAPS:** правило и состояние объекта должны сохраняться независимо от того, присутствует ли объект в текущем кадре. Визуальная окклюзия не означает уничтожение или сброс объекта.

Ограничение: WorldRuler исследует интерактивные игровые среды и не доказывает прямую применимость каждого компонента к офлайн-анимации.

Источник: https://arxiv.org/abs/2611.24869

### 2.3 Persistent 3D state: пространственная память

PERSIST (*Beyond Pixel Histories: World Models with Persistent 3D State*) предлагает представлять эволюцию латентной 3D-сцены с постоянной пространственной памятью, а не полагаться только на ограниченное окно предыдущих кадров.

**Вывод AAPS:** долгосрочная геометрическая и пространственная continuity требует сохраняемых сущностей, трансформаций и отношений. Повторный кадр не должен заново «угадывать» планировку, положение реквизита и геометрию окружения.

Источник: https://www.alphaxiv.org/abs/2603.03482

### 2.4 Persistent worlds reconstructed from narratives

Работа 2026 года *Reconstructing Persistent Worlds from Narratives for Narrative-Grounded Interactive Experiences* предлагает реконструировать из описания истории явные сущности, локации, семантические связи и изменяющиеся состояния мира до генерации интерактивного пространства.

**Вывод AAPS:** полезно сначала собирать world representation, а уже потом создавать локации, сцены и визуальные варианты. Это снижает риск того, что генерация окружения случайно придумает новые канонические факты.

Источник: https://arxiv.org/abs/2608.04037

### 2.5 Digital twins и spatiotemporal models

Современные обзоры цифровых двойников подчёркивают сложность согласования статических и динамических объектов, временных масштабов, пространственных систем координат и разнородных данных. При этом цифровой двойник реального объекта не тождественен вымышленному миру, но архитектурные уроки о синхронизации, происхождении данных и версиях модели полезны.

**Вывод AAPS:** у каждой пространственной/временной величины должны быть система координат, единицы, временная база и источник. Нельзя безоговорочно смешивать координаты из разных инструментов.

Источник: https://www.tandfonline.com/doi/full/10.1080/27525783.2025.2610851

### 2.6 Procedural environments и production workflows

Исследование 2026 года о процедурной генерации городов в Unreal и Unity рассматривает, как архитектура универсальных игровых движков и их встроенные инструменты влияют на производство больших 3D-сред.

**Вывод AAPS:** процедурная генерация может ускорить создание вариаций окружения и больших пространств, но ограничения движка, его представления данных и встроенные предположения могут влиять на результат. Процедурный результат должен проходить проверку против World Blueprint и художественного направления.

Источник: https://www.tandfonline.com/doi/full/10.1080/14626268.2026.2692347

## 3. Граница с существующими системами

В README подтверждено существование WM-012 — *Multimodal Intelligence & World Models*. Его текущий артефакт Scene State Model (SSM) уже содержит сущности, трансформации, состояние объектов, отношения, действия, контакты, состояние камеры, provenance и неопределённость.

Поэтому WLD-023 **не должен создавать второй World Model или второй Scene State Model**. Предлагается расширить и уточнить WM-012 на уровне долгосрочной канонической модели мира, а WLD-023 пока считать исследовательским досье/кандидатом на интеграцию, а не новым производственным циклом.

| Существующее направление | Контракт и граница |
|---|---|
| WM-012 | Владелец мультимодального восприятия, Scene State Model и прогнозируемых состояний; кандидат на расширение до persistent world state |
| NAR-022 | История событий, причинность и раскрытие информации; использует канонические факты мира |
| CI-021 | Личность, память и субъективные знания персонажа; не владеет объективным состоянием мира |
| I74 / I75 | Идентичность персонажа и визуальный стиль |
| C12 / C13 / C14 | Композиция, камера, storyboard/animatic; используют world/scene constraints |
| C16 / C17 | Визуальное производство и документация; визуализация не меняет канон автоматически |
| MO-013 / CA-019 / FE-014 | Движение, риггинг и мимика; исполняют локальные действия в рамках пространства/состояния |

Полные спецификации всех владельцев в этом исследовании не проверены. Перед интеграцией необходима сверка Master Cycle Registry и контрактов.

## 4. Предлагаемые уровни World Intelligence

### 4.1 World Canon Layer
- world_id и version;
- утверждённые правила мира;
- каноническая география и топология;
- временная модель;
- культурные, социальные и технологические ограничения;
- физические/магические/условные законы;
- provenance и human approval;
- deliberate exceptions с областью действия.

### 4.2 Persistent Entity Layer
- entity_id, entity_type;
- identity_ref и canonical description;
- lifecycle: planned / active / damaged / inactive / destroyed / unknown;
- ownership / containment / attachment;
- spatial anchor;
- state history;
- visibility отдельно от existence;
- provenance и version.

Объекты не должны исчезать из модели только потому, что вышли из кадра. Удаление, уничтожение, перемещение и временная недоступность — разные события.

### 4.3 Spatial Layer
- coordinate systems и преобразования;
- units and scale;
- hierarchy: world → region → location → set → room → local area;
- geometry and topology;
- adjacency, containment, support, connectivity;
- navigation constraints;
- camera-independent spatial anchors;
- approved set layouts and variants.

### 4.4 Temporal Layer
- story time;
- production/shot time;
- frame/timecode domain;
- event ordering and duration;
- time zones/calendar only where story needs them;
- time jumps, flashbacks and parallel timelines;
- state snapshots and event history;
- causal vs merely temporal relations.

Время истории, время показа и время производства не должны смешиваться.

### 4.5 Environment & Ecology Layer
По необходимости проекта:
- weather and climate;
- lighting/time-of-day conditions;
- seasons;
- vegetation and growth;
- water, fire, dust, snow and other environmental processes;
- resource and population dynamics;
- environmental constraints;
- state update rules and timescales.

Для стилизованной короткометражки не нужно симулировать всю планету. Модель должна быть минимальной и достаточной для задач истории и кадров.

### 4.6 Object State & Interaction Layer
- transform;
- material/appearance state;
- damage, dirt, wetness, wear;
- contents and attachments;
- open/closed, on/off, charged/depleted;
- contact and support relations;
- interaction preconditions;
- action effects;
- persistence and reset rules.

### 4.7 World History & Lore Layer
- canonical historical events;
- institutions, customs, technology and social rules;
- origin stories and myths with truth status;
- source and reliability;
- who knows what;
- disputed/unknown lore;
- links to NAR-022 and CI-021.

Миф персонажа не становится фактом мира без канонического подтверждения.

## 5. World Blueprint — предлагаемый основной артефакт

World Blueprint (WB) — версионируемое описание мира, его правил, географии, времени и значимых постоянных сущностей.

Минимальные компоненты:
1. World Manifest — ID, scope, version, status, owners.
2. Canon Rules — законы и исключения.
3. Spatial Atlas — регионы, локации, сеты, координаты и топология.
4. Temporal Model — календарь, длительности, временные шкалы.
5. Entity Registry — постоянные сущности и идентификаторы.
6. State Ledger — история изменений состояния.
7. Environment Model — только нужные проекту процессы.
8. Lore Registry — исторические и культурные факты с provenance.
9. Visual Environment References — утверждённые визуальные источники.
10. Change Log — причины, версии, approvals и impact analysis.

WB не заменяет WM-012 SSM. WB задаёт долгосрочный канон и структуру; SSM фиксирует состояние конкретной сцены/момента.

## 6. State Ledger и правила переходов

Каждое значимое изменение записывается как событие:
- event_id;
- entity_id;
- prior_state_ref;
- action / transition;
- resulting_state_ref;
- story_time and production_time;
- actor/cause;
- rule_ref;
- evidence/provenance;
- approval status;
- affected artifacts.

Пример: чашка стоит на столе → персонаж берёт чашку → чашка переносится в руку персонажа. Если следующая сцена показывает чашку на подоконнике, система должна найти подтверждающее событие или отметить continuity issue.

Состояние должно восстанавливаться из подтверждённого журнала изменений либо из проверяемого snapshot с lineage. Не следует хранить только последний текстовый summary.

## 7. Rule Engine — предлагаемый принцип

Для каждого правила:
- rule_id and version;
- scope;
- preconditions;
- affected entity types/attributes;
- transition function or declarative constraint;
- priority and conflict policy;
- exceptions;
- validation tests;
- approval status.

Правила могут быть:
- physical — гравитация, контакт, инерция, если применимо;
- spatial — границы, проходимость, поддержка;
- temporal — длительности, расписание, причинный порядок;
- social/cultural — нормы мира;
- narrative-specific — условные законы вымышленной вселенной;
- visual continuity — ограничения утверждённых сетов и реквизита.

**Не всё обязано быть физически реалистичным.** Фэнтези и комедия могут нарушать реальную физику, но должны соблюдать собственные явно определённые правила и область исключений.

## 8. World Evolution Cycle — предлагаемый процесс

1. **World Intake** — получить story brief, NAR-022, WM-012 и производственные ограничения.
2. **Canon Extraction** — извлечь утверждённые факты и пометить гипотезы.
3. **Rule Definition** — сформировать правила и исключения.
4. **Spatial Structuring** — определить иерархию локаций, системы координат и связи.
5. **Entity Registration** — назначить устойчивые ID значимым объектам.
6. **Initial State** — зафиксировать исходное состояние.
7. **Transition Definition** — описать допустимые действия и последствия.
8. **Environment Modeling** — добавить необходимые природные/средовые процессы.
9. **Visual World Production** — создать и утвердить визуальные референсы/ассеты.
10. **State Update** — применить утверждённые события и переходы.
11. **Continuity Validation** — проверить состояние, пространство, время и правила.
12. **Revision Impact Analysis** — определить затронутые сцены, шоты, ассеты и документы.
13. **Versioned Commit** — сохранить новую версию с причиной и авторским подтверждением.

## 9. World Continuity QA

### 9.1 Entity Persistence
- постоянные ID;
- объект не исчезает без перехода состояния;
- visibility не приравнивается к existence;
- экземпляры не дублируются незаметно.

### 9.2 Spatial Integrity
- координаты имеют систему и единицы;
- геометрия и топология согласованы;
- перемещения физически/правилосообразно возможны;
- set layout соответствует утверждённой версии.

### 9.3 Temporal Integrity
- временные шкалы определены;
- события не нарушают обязательный порядок;
- длительности и переходы непротиворечивы;
- параллельные линии и flashback явно маркированы.

### 9.4 State Transition Integrity
- переход имеет причину и rule_ref;
- предусловия выполнены;
- последствия записаны;
- не затронутые атрибуты не изменились без причины.

### 9.5 Environment Integrity
- погода, освещение, сезон и другие состояния соответствуют времени/локации;
- изменения имеют причины и допустимые временные масштабы;
- стилистические условности зарегистрированы.

### 9.6 Visual-to-Canon Integrity
- генеративная вариация не меняет каноническую геометрию или состояние без разрешения;
- визуальный ассет привязан к entity_id / location_id;
- скрытый объект сохраняет состояние;
- approved visual bible и identity packages соблюдаются.

## 10. Предлагаемые архитектурные законы — PROPOSED

- WLD-L01: Canonical World State Is Separate from Its Rendered Observation.
- WLD-L02: Visibility Is Not Existence.
- WLD-L03: Persistent Entities Retain Stable IDs Across Shots and Scenes.
- WLD-L04: Significant State Changes Require Events, Causes and Provenance.
- WLD-L05: World Rules Are Versioned, Scoped and Explicit.
- WLD-L06: Exceptions Must Be Deliberate, Scoped and Testable.
- WLD-L07: Spatial Values Require Coordinate Systems and Units.
- WLD-L08: Story Time, Presentation Time and Production Time Are Distinct.
- WLD-L09: Generated Visuals Cannot Silently Rewrite Canonical State.
- WLD-L10: State Snapshots Must Preserve Lineage to Prior Events.
- WLD-L11: Object Persistence and Lifecycle Are Explicit.
- WLD-L12: World Simulation Detail Must Be Proportional to Production Need.
- WLD-L13: Contradictions Are Reported with Evidence, Not Silently Reconciled.
- WLD-L14: Canonical World Changes Require Human Approval.
- WLD-L15: World Revisions Trigger Downstream Impact Analysis.

Все пункты — предложения, не утверждённые законы AAPS.

## 11. Протокол испытаний

Собрать один небольшой сет (например, кухня) с тремя персонажами и 10–15 значимыми объектами. Подготовить 8–12 сцен и журнал событий.

Проверить:
1. объект уходит из кадра и появляется позже;
2. объект перемещён между сценами;
3. объект повреждён и состояние должно сохраниться;
4. локация показана с другого ракурса;
5. персонаж закрывает дверь, а следующий шот должен сохранить состояние;
6. flashback показывает прошлое состояние с явной временной меткой;
7. правило мира имеет локальное исключение;
8. новая генерация окружения пытается изменить утверждённую планировку;
9. скрытый объект меняет состояние по событию;
10. изменение ранней сцены требует пересмотра нескольких последующих сцен.

Сравнить:
- prompt-only generation;
- scene state snapshots;
- persistent WB + event ledger + rule validation.

Оценивать: object persistence, spatial consistency, state transition correctness, visual continuity, repair cost, human review effort и долю ложных предупреждений.

## 12. Метрики и критерии

Не сводить всё к одному World Consistency Score. Измерять:
- entity ID continuity;
- unexplained state-change rate;
- object persistence accuracy;
- spatial reference validity;
- temporal contradiction rate;
- rule violation rate;
- transition provenance coverage;
- visual-to-canon deviation;
- impact analysis coverage;
- false-positive/false-negative QA rate;
- author approval;
- setup/maintenance cost.

Пороговые значения определять после baseline и пилота.

## 13. Риски и ограничения

- Слишком подробная симуляция увеличивает стоимость без художественной пользы.
- Генеративные world models могут ошибаться в долгосрочной геометрии и физике.
- Детерминированная модель не всегда нужна для условного или сказочного мира.
- Смешение канона и гипотез создаёт ложные факты.
- Граф правил может стать неуправляемым без владельцев и версионирования.
- Процедурная генерация способна создавать красивые, но несовместимые с каноном варианты.
- Избыточная фиксация деталей может мешать режиссёрской свободе.
- Цифровой двойник реального мира и художественная модель мира имеют разные критерии истинности.
- Память мира не должна подменять субъективную память персонажа (CI-021).
- Состояние мира не должно подменять причинную модель истории (NAR-022).

## 14. Предлагаемое решение

**Рекомендация:** не создавать сейчас отдельный production cycle WLD-023. Развивать WM-012 в сторону persistent canonical world state через расширение SSM и согласованный контракт с NAR-022.

Предлагаемые дополнения к WM-012:
- World Blueprint reference;
- persistent Entity Registry;
- State Ledger / event-sourced history;
- versioned Rule Registry;
- spatial and temporal coordinate contracts;
- lifecycle and visibility separation;
- world continuity QA;
- revision impact analysis.

Сначала пилот на одном небольшом сете и ограниченном наборе объектов. После измерения качества и затрат решить, нужны ли отдельные циклы для World Canon, Environment Simulation и Procedural World Generation.

**Не утверждено:** производственный ID WLD-023, новая система-владелец мира, изменения WM-012, обязательная физическая симуляция, новые архитектурные законы и автоматическое изменение канона.

## 15. Источники

1. Li et al. (2026), *From Pixels to States: Rethinking Interactive World Models as Game Engines*: https://arxiv.org/abs/2607.14076
2. Lin et al. (2026), *StatePlay: State-Aware Game World Models for Mechanics-Consistent Generation*: https://arxiv.org/abs/2607.26754
3. Zhai et al. (2026), *WorldRuler: Interactive World Modeling under Configurable Rules*: https://arxiv.org/abs/2611.24869
4. Garcin et al. (2026), *Beyond Pixel Histories: World Models with Persistent 3D State*: https://www.alphaxiv.org/abs/2603.03482
5. Chen (2026), *Reconstructing Persistent Worlds from Narratives for Narrative-Grounded Interactive Experiences*: https://arxiv.org/abs/2608.04037
6. Jia et al. (2025), *Advances, challenges and prospective research when geographical information science meets digital twin*: https://www.tandfonline.com/doi/full/10.1080/27525783.2025.2610851
7. Mirocha & Charrieras (2026), *Crafting virtual cities: procedural generation of 3D urban environments with general-purpose game engines*: https://doi.org/10.1080/14626268.2026.2692347

**Доказательная оговорка:** большинство новых world-model papers изучают интерактивные игровые или робототехнические среды, а не офлайн-анимационные пайплайны. Их результаты используются как архитектурные ориентиры, а не как доказательство готовой производственной технологии. Пилот AAPS должен подтвердить пользу на собственных задачах и учитывать лицензии, доступность моделей, стоимость и воспроизводимость.
