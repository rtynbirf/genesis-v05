# VFX-018 — Compositing Intelligence & Visual Effects

**Дата:** 2026-12-17  
**Статус:** PROPOSED — исследовательское досье, не утверждённая спецификация цикла.  
**Область:** node-based compositing, render passes, mattes, depth, motion vectors, lighting integration, procedural VFX, particles, color, AI-assisted authoring и автоматический контроль композитинга.

## 1. Исследовательский вопрос

Как научить AAPS собирать финальное изображение из управляемых визуальных компонентов, сохраняя редактируемость, происхождение каждого элемента, согласованность пространства и света, визуальную идентичность и возможность локального пересчёта?

Композитинг — не просто наложение слоёв. Это построение причинно и визуально согласованного изображения из взаимосвязанных компонентов.

## 2. Главный вывод разведки

Ключевой тренд — переход от генерации flattened output к структурированным, редактируемым VFX-проектам.

Особенно показательная работа VFXGen (14 декабря 2026): агентный процесс генерирует редактируемые 2D/3D VFX-проекты After Effects через структурированное представление. Planner формирует план композиции, Executor преобразует его в операции и параметры. Авторы описывают benchmark из 200 сценариев и сообщают о снижении расхода токенов примерно на 90% относительно GUI/MCP-подходов в их экспериментальной постановке.

Вывод AAPS: нужно сохранять граф операций, слои, маски, параметры и зависимости. Финальный flattened image — результат, но не единственный артефакт.

Источник: https://arxiv.org/abs/2612.22765

## 3. Проверенные технологические основы

### 3.1 Blender Compositor и Render Passes

Blender 4.5 предоставляет Render Layers и compositor nodes для работы с промежуточными данными рендера. Passes могут включать Combined, Z, Mist, diffuse, lighting, normal и другие данные в зависимости от движка и конфигурации.

Важно: набор поддерживаемых passes зависит от render engine. Например, документация Blender отдельно указывает ограничения EEVEE для некоторых проходов, DOF, motion blur и transparent materials. Нельзя считать, что все проходы доступны одинаково в каждом движке.

Вывод AAPS: каждый Render Pass должен иметь capability declaration с указанием движка, версии, ограничений и downstream-потребителей.

Источники:
- https://docs.blender.org/manual/en/4.5/render/layers/passes.html
- https://docs.blender.org/manual/en/4.5/compositing/

### 3.2 Cryptomatte

Cryptomatte позволяет создавать маски объектов, материалов и групп ассетов по ID-данным, записанным при рендеринге. Blender 4.5 имеет Cryptomatte node, который может работать с render passes или многослойным OpenEXR. Документация указывает поддержку прозрачности, motion blur и depth of field в соответствующем Cycles workflow.

Foundry Nuke также предоставляет Cryptomatte для выделения объектов и областей изображения.

Вывод AAPS: маски должны создаваться по стабильным идентификаторам сущностей, а не только ручной раскраской или хрупкими цветными ID. Требуется проверять поддержку конкретного формата и metadata между приложениями.

Источники:
- https://docs.blender.org/manual/en/4.5/compositing/types/mask/cryptomatte.html
- https://learn.foundry.com/nuke/content/reference_guide/keyer_nodes/cryptomatte.html
- https://learn.foundry.com/nuke/content/comp_environment/cryptomatte/keying_with_cryptomatte.html

### 3.3 OpenEXR: multi-part, channels и Deep Data

OpenEXR поддерживает многоканальные и multipart-файлы, а также deep data — переменное число образцов на пиксель с данными по глубине. Deep data помогает композитингу перекрывающихся поверхностей и объёмных эффектов, включая некоторые fog workflows.

Это не означает, что Deep EXR следует использовать везде: размер данных, стоимость чтения/записи и поддержка инструментами должны оправдывать выбор.

Вывод AAPS: выбирать flat, multilayer/multipart или deep representation по конкретной задаче и требованиям downstream.

Источники:
- https://openexr.com/en/latest/TechnicalIntroduction.html
- https://openexr.com/en/latest/concepts.html
- https://openexr.com/en/latest/InterpretingDeepPixels.html

### 3.4 Node-based compositing: Foundry Nuke

Nuke описывает композитинг как сеть связанных узлов обработки изображений. Foundry указывает более 200 узлов в семействе Nuke и применение в анимации, кино и episodic VFX.

Вывод AAPS: внутреннее представление композитинга должно быть графом операций с явными входами, выходами, параметрами, зависимостями и версиями, а не непрозрачным набором ручных действий.

Источники:
- https://www.foundry.com/products/nuke-family/nuke
- https://learn.foundry.com/nuke/content/getting_started/using_interface/nuke_studio_environments.html

### 3.5 ACES 2.0 и OpenColorIO

Adobe After Effects 26.5 (согласно документации, обновлённой 18 сентября 2026) поддерживает OCIO 2.5.1 и ACES 2.0 workflows. Документация описывает выбор working color space и display color space как отдельные настройки.

Вывод AAPS: color configuration, working space, display transform и версия OCIO — зависимости проекта, которые должны быть зафиксированы и проверяться на каждом этапе. Нельзя смешивать display-referred и scene-referred операции без явного преобразования.

Источник:
- https://helpx.adobe.com/after-effects/desktop/adjust-colors/opencolorio-and-aces-color-management/opencolorio-aces-color-management.html

### 3.6 VFXGen — Procedural VFX Generation with AI Agents (14.12.2026)

Исследование предлагает агентную архитектуру генерации редактируемых VFX-проектов:
- Planner переводит prompt и reference image в compositing plan;
- Executor превращает план в операции и параметры;
- проект представляется структурированными данными;
- результат остаётся редактируемым в After Effects;
- benchmark включает 120 film-compositing и 80 game-style cases.

Авторы сообщают о 47,8% top-1 user preference и сокращении token consumption примерно на 90% в сравнении, описанном в работе. Эти цифры относятся к конкретному эксперименту и не гарантируют такое же преимущество в производстве AAPS.

Вывод AAPS: использовать двухэтапную архитектуру Plan → Execute и оценивать не только визуальный результат, но и качество структуры, редактируемость, повторяемость и корректность операций.

Источник:
- https://arxiv.org/abs/2612.22765

## 4. Предлагаемый артефакт: Compositing Blueprint (CBP)

CBP — версионируемая постановка композитинга, не привязанная к конкретному приложению.

### 4.1 Идентификация
- compositing_id, version, project_id, sequence_id, shot_id;
- source_render_manifest_ref;
- scene_version и visual_bible_ref;
- compositing_intent и target_delivery_profile.

### 4.2 Inputs и элементы
- render layers и passes;
- beauty/combined image;
- diffuse, specular, emission и другие доступные passes;
- Z/depth, normal, motion vectors;
- Cryptomatte/object/material/asset mattes;
- shadow, reflection и utility passes;
- 2D plates, matte paintings и generated elements;
- particles, volumes и procedural effects;
- reference images и approved look references.

### 4.3 Compositing graph
- nodes, node types и versions;
- inputs/outputs и connection map;
- parameters и parameter ranges;
- masks, mattes и channel routing;
- layer order и blend operations;
- color-space annotations;
- temporal dependencies;
- external assets и content hashes.

### 4.4 Интеграция и валидация
- lighting/shadow/reflection consistency;
- depth ordering и occlusion;
- edge/matte quality;
- motion continuity;
- color and exposure match;
- grain/noise consistency;
- identity/style constraints;
- render and cache dependencies;
- automated QA tests;
- human review и approval.

## 5. Предлагаемая архитектура производственного процесса

1. **Compositing Intent** — определить художественную функцию и целевой вид результата.
2. **Input Manifest Validation** — проверить passes, channels, IDs, color spaces и версии.
3. **Element & Layer Analysis** — определить элементы сцены, маски, перекрытия и зависимости.
4. **Compositing Plan** — сформировать порядок операций и ожидаемый результат.
5. **Graph Construction** — собрать редактируемый node graph.
6. **Lighting & Integration** — согласовать свет, тени, отражения, контакт и атмосферу.
7. **Depth & Motion Integration** — согласовать глубину, окклюзию, DOF и motion blur.
8. **Procedural VFX Assembly** — создать и интегрировать частицы, объёмные и процедурные эффекты.
9. **Color & Look Development** — выполнить операции в заданном цветовом пространстве.
10. **Preview & Iteration** — собрать preview и получить режиссёрские замечания.
11. **Compositing QA** — техническая и визуальная проверка.
12. **Final Composite & Archive** — финальный мастер, граф, исходники, manifest и отчёт.

## 6. Lighting Integration Intelligence

Для убедительной интеграции элементов система должна анализировать:
- направление и размер ключевого источника света;
- цветовую температуру и цвет света;
- интенсивность и falloff;
- контактные и падающие тени;
- отражённый и заполняющий свет;
- отражения в глазах и глянцевых поверхностях;
- атмосферную перспективу и haze;
- соответствие освещения переднего и заднего планов;
- локальные различия экспозиции.

Автоматическая оценка не должна делать вывод только из средней яркости изображения. Необходимы пространственные и семантические связи, а при нехватке данных — явная неопределённость и ручное утверждение.

## 7. Depth, Motion и Occlusion

Depth pass, motion vectors, mattes и deep data могут помогать:
- выстраивать порядок перекрытия;
- интегрировать туман и объёмные эффекты;
- управлять глубиной резкости;
- применять motion-aware эффекты;
- отделять передний план от заднего;
- восстанавливать маски отдельных объектов.

Но каждый pass имеет ограничения: Z-pass может быть шумным при DOF и motion blur; motion vectors зависят от движка и метода расчёта; 2D depth estimation может быть неоднозначной. AAPS должна сохранять происхождение каждого такого канала и confidence.

## 8. Procedural VFX и Particle Systems

Каждый эффект должен иметь:
- effect_id и version;
- source entity/action/shot;
- spatial anchor и coordinate system;
- start/end time и temporal behavior;
- emitter/particle parameters;
- simulation seed и deterministic policy;
- collision/interaction constraints;
- material, lighting и compositing requirements;
- cache manifest и dependencies;
- preview/final quality settings.

Примеры эффектов: пыль, искры, дым, пар, дождь, снег, брызги, магические частицы, стилизованные линии движения.

Система должна отличать физически симулируемые эффекты от художественно условных. Для детской стилизованной анимации визуальная читаемость может быть важнее физической реалистичности, если это соответствует утверждённому стилю.

## 9. AI-assisted Compositing

Предлагаемая схема:
- Planner анализирует задачу, референсы и доступные passes;
- Graph Builder строит редактируемую сеть операций;
- Executor создаёт проект через API или структурированный формат;
- Validator проверяет граф, входы, параметры и результат;
- Artist/Director Review утверждает художественный результат.

Ограничения:
- агент не должен выдавать неизвестные или отсутствующие passes за существующие;
- операции должны быть обратимыми и журналироваться;
- запрещено молча flatten-ить проект;
- неизвестные операции и плагины требуют изоляции и проверки;
- любые изменения вне declared edit scope блокируют автоматическое утверждение.

## 10. Независимые контуры QA

### Технический QA
- все входы доступны и соответствуют manifest;
- граф не содержит разорванных соединений;
- нет циклических зависимостей, если они не поддерживаются;
- форматы и каналы корректны;
- маски и alpha корректно интерпретируются;
- цветовые преобразования явны;
- нет missing plugins/nodes;
- итоговый файл читается и имеет ожидаемые параметры.

### Визуальный QA
- отсутствуют matte halos и edge contamination;
- тени и отражения соответствуют сцене;
- нет очевидных floating elements;
- глубина и перекрытия читаются;
- эффекты не скрывают важное действие;
- grain/noise и резкость согласованы;
- нет временного flicker;
- Character Identity и Style Identity сохранены;
- итог соответствует approved visual intent.

Критические дефекты блокируют выпуск. Средний общий score не может компенсировать потерю персонажа, неправильную окклюзию или разрушение визуального стиля.

## 11. Предлагаемые архитектурные законы — PROPOSED

- VFX-L01: Compositing Intent Before Graph Construction.
- VFX-L02: Compositing Blueprint Required.
- VFX-L03: Editable Graph Is a First-Class Artifact.
- VFX-L04: Every Input Pass Has a Declared Contract.
- VFX-L05: Entity Mattes Prefer Stable IDs.
- VFX-L06: Lighting and Spatial Integration Must Be Validated.
- VFX-L07: Depth and Motion Data Must Carry Provenance.
- VFX-L08: Procedural Effects Must Be Parameterized and Versioned.
- VFX-L09: Color Management Is Explicit and Versioned.
- VFX-L10: No Silent Flattening of Editable Projects.
- VFX-L11: Compositing Changes Must Be Reversible.
- VFX-L12: Technical and Visual QA Are Independent.
- VFX-L13: Human Approval for Uncertain or High-Impact Changes.
- VFX-L14: Final Composite Must Be Traceable to Its Inputs and Graph.

Все пункты — предложения для последующего архитектурного рассмотрения, не принятые законы AAPS.

## 12. Возможные циклы-кандидаты — PROPOSED

| Кандидат | Ответственность |
|---|---|
| Compositing Intent & Blueprint | CBP и художественная задача |
| Render Pass & Layer Resolver | Проверка и нормализация входов |
| Matte & Object Isolation | Маски и стабильные ID |
| Compositing Graph Builder | Создание редактируемого графа |
| Lighting Integration | Свет, тени и отражения |
| Depth & Motion Integration | Глубина, окклюзия и motion |
| Procedural VFX Production | Частицы и процедурные эффекты |
| AI-assisted Compositing | Планирование и исполнение операций |
| Color & Look Integration | Цвет и финальный look |
| Compositing QA | Техническая и визуальная проверка |
| Graph Version & Provenance | Версии, зависимости и история |

ID и границы ответственности назначаются только после сверки с полным Master Cycle Registry.

## 13. Протокол испытаний

Пилотная сцена:
- один персонаж на фоне;
- отдельный объект переднего плана;
- прозрачный или полупрозрачный элемент;
- контактная тень;
- отражающая поверхность;
- один объёмный или particle effect;
- два источника света;
- motion blur на движущемся объекте;
- отдельные passes и Cryptomatte;
- approved reference frame.

Сравнить:
1. ручной композитинг как baseline;
2. заранее подготовленный node graph;
3. AI-generated plan и graph;
4. повторную сборку после локального изменения одного элемента.

Измерять:
- визуальное соответствие референсу;
- качество matte edges;
- корректность occlusion;
- lighting/shadow consistency;
- temporal stability;
- сохранение редактируемости;
- число ручных исправлений;
- время и стоимость;
- точность dependency invalidation.

Проверить открытие и повторный рендер проекта в целевом приложении, а не только просмотр экспортированного изображения.

## 14. Ограничения и риски

- Наличие pass не гарантирует, что он одинаково интерпретируется в разных движках.
- Cryptomatte требует корректных ID и metadata на стадии рендера.
- Deep data может значительно увеличить объём и сложность данных.
- Автоматический relighting не всегда восстанавливает физически правильное освещение.
- AI-агент может создать визуально убедительный, но технически хрупкий граф.
- Разные приложения и версии могут не поддерживать одинаковые node types и plugins.
- Автоматические метрики не заменяют просмотр последовательности кадров.
- Генеративный эффект может нарушить силуэт, идентичность или читаемость действия.
- Для финального производства необходимо проверять лицензии, права на ассеты и плагины.

## 15. Решение исследования

**Рекомендация:** принять Compositing Blueprint как кандидат на независимый контракт композитинга. Для первого пилота использовать Blender Compositor и OpenEXR passes, а Nuke рассматривать как референс профессиональной node-based архитектуры, не предполагая обязательной покупки или внедрения.

Отдельно провести воспроизводимый эксперимент с VFXGen: проверить качество структуры проекта, редактируемость, совместимость и стоимость, а не переносить опубликованные benchmark-цифры напрямую на AAPS.

**Не утверждено:** производственные циклы и их ID, выбор окончательного compositing application, универсальный набор render passes, автоматическое relighting, генеративные VFX в production и новые архитектурные законы.

## 16. Источники

1. VFXGen — Procedural VFX Generation with AI Agents (14 Dec 2026): https://arxiv.org/abs/2612.22765
2. Blender 4.5 — Render Passes: https://docs.blender.org/manual/en/4.5/render/layers/passes.html
3. Blender 4.5 — Cryptomatte Node: https://docs.blender.org/manual/en/4.5/compositing/types/mask/cryptomatte.html
4. Foundry Nuke — Cryptomatte: https://learn.foundry.com/nuke/content/reference_guide/keyer_nodes/cryptomatte.html
5. Foundry Nuke — Product overview: https://www.foundry.com/products/nuke-family/nuke
6. OpenEXR — Technical Introduction: https://openexr.com/en/latest/TechnicalIntroduction.html
7. OpenEXR — Concepts: https://openexr.com/en/latest/concepts.html
8. OpenEXR — Deep Pixels: https://openexr.com/en/latest/InterpretingDeepPixels.html
9. Adobe — OCIO and ACES color management, updated 18 Sep 2026: https://helpx.adobe.com/after-effects/desktop/adjust-colors/opencolorio-and-aces-color-management/opencolorio-aces-color-management.html

**Доказательная оговорка:** возможности инструментов подтверждены их документацией. Результаты VFXGen являются результатами конкретной исследовательской работы и не гарантируют такой же эффективности на других проектах. Все интеграции должны быть проверены на реальных сценах, версиях приложений и производственных лицензиях.
