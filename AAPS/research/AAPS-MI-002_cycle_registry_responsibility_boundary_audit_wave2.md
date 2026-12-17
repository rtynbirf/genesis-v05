# AAPS-MI-002 — Cycle Registry & Responsibility Boundary Audit (Wave 2)

**Дата:** 2026-12-17  
**Статус:** VERIFIED REPOSITORY SNAPSHOT / ARCHITECTURAL FINDINGS — proposals only; no cycle approval or runtime integration.  
**Каноническая область:** `rtynbirf/genesis-v05/AAPS/`  
**Область проверки:** AAPS README, DECISIONS, все 14 исследовательских досье RI-011…PROD-024, включая WLD-023; дерево `genesis-v05` и поиск GitHub по владельцу `rtynbirf` для Master Cycle Registry и полных спецификаций C12/C14/I74/I75/C17.

## 1. Главный результат

Вторая волна подтвердила важное расхождение между архитектурным контекстом, сформированным в работе над AAPS, и текущим состоянием канонического репозитория:

- AAPS README прямо говорит, что полная сверка с Master Cycle Registry ещё требуется.
- Каталоги `AAPS/architecture/`, `AAPS/cycles/` и `AAPS/integrations/` в паспорте обозначены как пока не заполненные.
- В дереве `genesis-v05` нет файла Master Cycle Registry и нет полных файлов спецификаций C12, C13, C14, C16, C17, I74 и I75.
- Поиск GitHub по владельцу `rtynbirf` по точным названиям Master Cycle Registry, Composition Design Engine v1.0, Character Identity Management v1.0, Style Identity Management v1.0 и Storyboard Animatic Production v1.0 не вернул совпадений.

Это **не доказывает**, что реестр нигде не существует: он может находиться в другом репозитории, ветке, приватном источнике, файле с иным названием или пока только в истории диалога. Но в текущем каноническом AAPS-проекте эти спецификации не являются проверяемыми файлами. Следовательно, нельзя считать их repository-verified и строить окончательные зависимости на непроверенных версиях.

## 2. Проверенный объём

Прочитаны:
- `AAPS/README.md`, `AAPS/DECISIONS.md`;
- RI-011, WM-012, MO-013, FE-014, AU-015, ED-016, RI-017, VFX-018;
- CA-019, ACT-020, CI-021, NAR-022, WLD-023, PROD-024.

Все перечисленные досье имеют статус исследовательских концепций / PROPOSED, если README не указывает иное. Их наличие и содержание подтверждены чтением файлов. Это не аудит каждого внешнего источника, не повторное выполнение экспериментов и не проверка каждого упомянутого инструмента на production-пригодность.

## 3. Карта пересечений и решений

| Области | Пересечение | Рекомендуемая граница | Решение этой волны |
|---|---|---|---|
| WM-012 ↔ WLD-023 | Мультимодальная модель сцены, постоянное состояние мира, сущности, пространственно-временная модель | WM-012 — базовая модель состояния сцены/мира; WLD-023 — расширение persistent entities, world canon и истории состояния | Сохранить WLD-023 как расширение/профиль WM-012, не считать самостоятельным параллельным владельцем world model |
| I74 ↔ CI-021 | Идентичность персонажа и профиль личности | I74 — визуальная/идентификационная истина и неизменяемые признаки; CI-021 — психология, мотивация, память, отношения и развитие характера | Сохранить разделение; CI-021 ссылается на I74, не переопределяет визуальную identity |
| ACT-020 ↔ MO-013 ↔ CA-019 ↔ FE-014 | Действие персонажа, движение тела, риг, лицевая анимация и performance | ACT-020 — драматургическое намерение и поведенческая постановка; MO-013 — движение/тайминг тела; CA-019 — rig/control/deformation; FE-014 — facial performance | Нужен единый handoff CAB → motion/rig/facial execution; не создавать четыре независимых планировщика исполнения |
| C14 ↔ AU-015 ↔ ED-016 | Тайминг, монтажная структура, dialogue markers, sound cues, ритм | C14 — исходная временная/драматургическая модель animatic; AU-015 — звуковая сцена и аудиодорожки; ED-016 — монтажная структура/редакционная сборка | Использовать общую временную шкалу и ссылки на shot/scene/event; не создавать конфликтующие таймлайны |
| RI-017 ↔ PROD-024 | Распределение render jobs, ресурсы, очереди, retries и scheduling | RI-017 — render-specific job planning, параметры, render backend и оптимизация; PROD-024 — сквозные производственные зависимости и приоритеты | PROD-024 не должен становиться вторым render manager; интеграция через backend adapter |
| RI-017 ↔ VFX-018 | OpenEXR, ACES/OCIO, цвет, render passes, compositing | RI-017 — корректный render output и цветовой pipeline; VFX-018 — compositing graph, passes, masks, depth и финальное сведение | Зафиксировать формат/цветовой контракт на границе рендер → композитинг |
| NAR-022 ↔ WM-012 ↔ CI-021 ↔ ACT-020 ↔ ED-016 | История, события мира, причинность, состояние персонажа, поведение, монтажное раскрытие | NAR-022 — story/plot causality и управление информацией для зрителя; WM-012 — фактическое состояние мира; CI-021 — состояние личности; ACT-020 — поведение в сцене; ED-016 — порядок/ритм предъявления | NAR-022 не владеет дубликатом world state, character memory или монтажным таймлайном |
| Все доменные досье ↔ Quality Intelligence | FE, AU, ED, RI, VFX, CA, ACT, CI, NAR и WM каждый описывают собственные QA-проверки | Общие evidence/status/approval semantics — инфраструктурная возможность; критерии художественного/доменного качества принадлежат владельцам соответствующих артефактов | Не создавать отдельный универсальный Quality Intelligence engine до Quality Coverage Matrix |
| RI-011 ↔ остальные досье | Каждый домен может исследовать инструменты и предлагать эксперименты | RI-011 — общий исследовательский процесс, реестр источников, гипотез, экспериментов и решений; доменные досье формулируют предметные вопросы | Не дублировать исследовательский lifecycle внутри каждого доменного цикла |

## 4. Ключевое архитектурное решение по Quality

В исследовательских досье повторяется термин Quality Intelligence и собственные блоки QA. Это не обязательно ошибка: качество лица, движения, звука, монтажа, рендера, композитинга, нарратива и непрерывности требует разных критериев.

Ошибка возникнет, если превратить это в несколько конкурирующих центров качества или в один универсальный балл.

Рекомендуемая модель:

1. **Domain owner** определяет свойства качества и критерии приёмки своего артефакта.
2. **Validator** проверяет конкретные формальные свойства и выдаёт машиночитаемые результаты.
3. **Independent reviewer** проверяет свойства, которые нельзя надёжно оценить тем же исполнителем.
4. **Approval authority** принимает решение там, где требуется человеческое суждение.
5. **Evidence view** агрегирует статусы, доказательства, блокеры и версии, но не становится новым источником истины.

Карта покрытия должна содержать: artifact type, owner, required properties, validator, independent review, human approval, evidence URI/hash, version, status, known blind spots. Один средний Quality Score не должен скрывать провал критического свойства.

**Вывод:** Quality Intelligence пока является сквозной архитектурной функцией/представлением над существующими проверками, а не обоснованным самостоятельным производственным циклом.

## 5. Уточнение границ доменов

### 5.1 Story / World / Character

- WM-012 владеет согласованной моделью состояния мира/сцены и ссылками на сущности.
- WLD-023 описывает долговременность, канон, пространственно-временные отношения и историю мира как расширение.
- NAR-022 описывает причинность, сюжетные события, драматургическую последовательность и раскрытие информации.
- CI-021 описывает личность, мотивацию, убеждения, память, отношения и character arc.
- ACT-020 превращает драматургическую задачу и текущее состояние персонажа в конкретное поведение в сцене.
- I74/I75 остаются отдельными источниками визуальной identity и style constraints.

Необходимо различать событие мира, знание персонажа об этом событии и информацию, которую в данный момент получает зритель.

### 5.2 Acting / Motion / Rig / Face

Рекомендуемая цепочка артефактов:
`Narrative/Scene Intent → Character Acting Blueprint → Motion/Body Performance + Rig Constraints + Facial Performance → Visual Production`.

Это не утверждённый pipeline, а предложенная граница для следующей спецификации. Точные владельцы входов/выходов должны быть подтверждены реестром и контрактами C12–C17/I74/I75.

### 5.3 Audio / Editing / Animatic

C14 должен оставаться источником временных и постановочных маркеров, если его текущая спецификация подтверждает ранее описанную роль. AU-015 и ED-016 должны ссылаться на общие идентификаторы сцен/шотов/событий и timebase, но владеть своими специализированными представлениями. Ни звуковой, ни монтажный процесс не должен молча менять утверждённый story/shot intent.

### 5.4 Rendering / Compositing / Production

RI-017 отвечает за корректную и воспроизводимую генерацию render outputs и профильные render resources. VFX-018 отвечает за композицию элементов изображения и compositing graph. PROD-024, если он будет утверждён, координирует work items и зависимости между владельцами, но не подменяет их специализированную логику.

## 6. Досье по статусам: что делать дальше

| Досье | Рекомендуемое действие |
|---|---|
| RI-011 | Оставить общей исследовательской функцией; не дробить на обязательных агентов |
| WM-012 | Считать базовым кандидатом для world/scene state contract; проверить совместимость с C12–C17 |
| WLD-023 | Свернуть в расширение WM-012 или профиль persistent-world; не создавать второй world owner |
| MO-013 | Уточнить границу с ACT-020 и CA-019; определить измеримые motion acceptance properties |
| FE-014 | Сохранить facial specialization; связать с ACT-020, I74/I75 и C16 без второго общего QA |
| AU-015 | Сохранить audio specialization; согласовать timebase и handoff с C14/ED-016 |
| ED-016 | Сохранить editing specialization; проверить OpenTimelineIO как обменный контракт, не как замену всей архитектуры |
| RI-017 | Сохранить render specialization; выбрать backend только после workload/infra/license pilot |
| VFX-018 | Сохранить compositing specialization; определить output contract RI-017 и review boundary |
| CA-019 | Сохранить rig specialization; rig profile не становится источником character identity |
| ACT-020 | Сохранить acting-intent specialization; он не должен дублировать motion/face/rig execution |
| CI-021 | Сохранить character-personality model; identity anchor — внешний неизменяемый ref на I74 |
| NAR-022 | Сохранить narrative causality/discourse; использовать world/character state через контракты |
| PROD-024 | Не утверждать как новый цикл; перепроектировать как тонкий orchestration/governance layer поверх существующих execution, graph, gate и evidence mechanisms |

## 7. Master Cycle Registry — блокирующая зависимость

До следующей архитектурной спецификации требуется найти и импортировать канонический реестр, содержащий как минимум:
- полный список ID, имён, категорий, статусов и версий;
- владельцев артефактов и циклов;
- required/optional inputs и outputs;
- producer/consumer dependencies;
- execution mode и human approval boundaries;
- acceptance criteria и escalation;
- supersession/deprecation history.

Для C12/C13/C14/C16/C17/I74/I75 нужны полные текущие спецификации, а не только их описания из истории диалога.

Если реестр живёт в другом репозитории, его следует подключить ссылкой/снимком с точным commit SHA и владельцем, а не копировать неактуальную версию. Если он существует только в истории диалога, его нужно восстановить из исходных утверждённых спецификаций и явно пометить происхождение/дату.

**До закрытия этой зависимости запрещено:**
- присваивать новые production IDs;
- менять существующие зависимости;
- объявлять доменные досье утверждёнными циклами;
- интегрировать PROD-024 или Quality Intelligence в production.

## 8. Следующие действия

1. Получить точный источник Master Cycle Registry и версии C12–C17/I74/I75.
2. Перенести или связать их с AAPS как внешние канонические источники с SHA/version.
3. Построить Registry Reconciliation Matrix: registry entry ↔ repository spec ↔ chat decision ↔ evidence.
4. Построить Artifact Ownership & Interface Matrix для всех перечисленных направлений.
5. Построить Quality Coverage Matrix из существующих валидаторов GENESIS и доменных критериев AAPS.
6. Выбрать один вертикальный пилот на небольшой последовательности/нескольких шотах, не меняя production canon.
7. Только после этого подготовить revised PROD-024 boundary specification и решение о необходимости новых циклов.

## 9. Ограничения проверки

- Проверены все 14 исследовательских файлов, присутствующих в AAPS README на момент чтения.
- Проверены README и DECISIONS AAPS.
- Проверено дерево `genesis-v05`; искомые файлы реестра/спецификаций в нём не найдены.
- Поиск GitHub по владельцу `rtynbirf` по пяти точным названиям/ID не вернул результатов.
- Не проверены все 91 репозиторий вручную, приватные/недоступные источники, все ветки и возможные альтернативные имена файлов.
- Не выполнены тесты и не запускались производственные интеграции.
- Все предлагаемые границы в этом документе — рекомендации, не утверждённые архитектурные законы.

## 10. Источники в каноническом репозитории

- `AAPS/README.md`
- `AAPS/DECISIONS.md`
- `AAPS/research/RI-011_autonomous_research_intelligence.md`
- `AAPS/research/WM-012_multimodal_world_models.md`
- `AAPS/research/MO-013_motion_intelligence.md`
- `AAPS/research/FE-014_facial_animation_emotional_intelligence.md`
- `AAPS/research/AU-015_audio_intelligence_sound_design.md`
- `AAPS/research/ED-016_editing_intelligence_intelligent_montage.md`
- `AAPS/research/RI-017_rendering_intelligence_pipeline_optimization.md`
- `AAPS/research/VFX-018_compositing_intelligence_visual_effects.md`
- `AAPS/research/CA-019_character_rigging_performance_intelligence.md`
- `AAPS/research/ACT-020_character_acting_behavioral_intelligence.md`
- `AAPS/research/CI-021_character_intelligence_personality_architecture.md`
- `AAPS/research/NAR-022_narrative_intelligence_story_architecture.md`
- `AAPS/research/WLD-023_world_intelligence_persistent_environment_architecture.md`
- `AAPS/research/PROD-024_production_intelligence_autonomous_pipeline_orchestration.md`

**Bottom line:** AAPS already has a broad set of domain proposals. The next high-value work is not adding more cycles; it is recovering the authoritative registry, resolving ownership boundaries, and connecting existing mechanisms through explicit artifact contracts.