# Production Cycle — Stage 06, items 126–140
## «А ПОЧЕМУ?» — декомпозиция сценария, шотов, персонажей и ассетов
**Версия:** 1.0  
**Статус:** предложено к ревью (не утверждено)  
**Исходные пункты:** 126–140 файла «ПРОИЗВОДСТВО.txt»  
**Вход:** утверждённый Script Snapshot со статусом READY_FOR_STAGE_06  
**Следующий пакет:** items 141–149 — новые ассеты, зависимости, оценка сложности/стоимости/рисков и производственные breakdowns

> Цель этапа — превратить утверждённый сценарий в измеримую производственную модель. Декомпозиция должна позволять оценить объём работ, найти повторное использование, увидеть технические риски и подготовить обоснованную очередь производства. Shot count не является самоцелью и не должен искусственно увеличиваться ради детализации.

---

## 0. Принципы декомпозиции

1. **Approved script is immutable input.** Любое изменение сценария после утверждения проходит change request и impact analysis.
2. **Stable IDs first.** Scene ID, Shot ID, Asset ID, Character ID, Location ID и Prop ID стабильны; display numbering может меняться.
3. **One source of truth.** Один canonical asset record ссылается из разных сцен/шотов; не создавать дубли ассетов без причины.
4. **Right-sized shots.** Шот определяется изменением действия, постановки, камеры, времени или производственной потребностью, а не только длиной строки сценария.
5. **Explicit uncertainty.** Неизвестные длительности, эффекты и зависимости отмечаются как estimates/risks.
6. **Reuse is conditional.** Повторное использование разрешено только при совпадении identity, прав, качества и технических требований.
7. **Separate complexity dimensions.** Персонажная анимация, FX, окружение, камера, симуляция и pipeline complexity оцениваются отдельно.
8. **Traceability.** Каждый shot и asset связан с Scene ID и исходным сценарием.
9. **No premature production lock.** Breakdown создаёт плановую модель; он не означает, что все ассеты уже утверждены или готовы.
10. **Reviewable outputs.** Любой объём/оценка имеет rationale, evidence, owner и версию.

## 1. Общие структуры данных

### Shot Record
Shot ID; Scene ID; sequence; purpose; duration estimate; action; characters; props; location; environment; camera intent; animation complexity; FX; technical requirements; asset references; dependencies; risk; estimate confidence; status.

### Asset Usage Record
Asset ID; asset type; canonical version; shot/scene usage; variant/context; quantity; reuse status; rights status; technical readiness; owner.

### Breakdown Issue
Issue ID; affected scene/shot/asset; category; severity; evidence; owner; resolution; downstream impact.

---

## 126. Разбор сценария по сценам

### Цель
Преобразовать утверждённый сценарий в полный индекс сцен, сохранив структуру, номера и связи с драматургическими beats.

### Обязательный результат
**Scene Breakdown Register**.

### Операции
1. Зафиксировать Script Version ID и hash.
2. Импортировать Scene IDs/номера из утверждённого сценария.
3. Для каждой сцены указать акт, sequence, место/время, участников и функцию.
4. Связать сцену с Story Beat/Event IDs, dialogue/narration, props и continuity state.
5. Отметить монтажные/временные эллипсисы и сцены, требующие уточнения.
6. Проверить, что ни одна сцена сценария не пропущена и не задублирована.
7. Зафиксировать изменение нумерации отдельно от стабильного Scene ID.
8. Выполнить сверку количества сцен с approved script snapshot.

### Приёмка
- 100% сцен утверждённой версии присутствуют в реестре ровно один раз.
- Каждая сцена имеет стабильный ID и трассировку.
- **Evidence:** Scene Breakdown Register, script-to-scene reconciliation report.

### Failure modes
Сцена пропущена/дублирована → блокировать breakdown handoff. Изменён сценарий без новой версии → остановить импорт и запросить change record.

---

## 127. Разбор сцен по шотам

### Цель
Разделить каждую сцену на постановочные шоты, достаточные для передачи действия, визуального смысла и монтажа.

### Обязательный результат
**Shot Breakdown** с Shot IDs и связью с Scene IDs.

### Операции
1. Определить шот по единству постановочного действия/камерного наблюдения и монтажной функции.
2. Для каждого шота указать входное состояние, действие, результат и выходное состояние.
3. Указать предполагаемый масштаб/тип кадра и camera intent на уровне, нужном для оценки.
4. Отделить реальную смену шота от движения внутри одного непрерывного кадра.
5. Проверить, что coverage достаточен для понимания действия, но не создаёт лишние шоты без функции.
6. Выделить сложные шоты, требующие previsualization или технического теста.
7. Связать каждый Shot ID с диапазоном сценария и storyboard beat.
8. Сохранить альтернативные постановочные решения, если выбор ещё не зафиксирован.

### Приёмка
- Каждый сценический beat, требующий экранного представления, покрыт одним или несколькими шотами.
- Нет необъяснимых gaps и дублирующих шотов.
- **Evidence:** Shot Breakdown, scene coverage map, director/board review.

### Failure modes
Шот описан только как «красивый кадр» → определить действие/функцию. Один шот содержит несовместимые временные действия → разделить или обосновать непрерывную постановку.

---

## 128. Определение количества шотов

### Цель
Получить обоснованное количество шотов для планирования storyboard, layout, animation, lighting, rendering и review.

### Обязательный результат
**Shot Count Estimate** с диапазоном неопределённости.

### Операции
1. Посчитать Shot IDs по сценам и последовательностям.
2. Разделить confirmed shots и provisional/optional coverage.
3. Указать основания дополнительных шотов: действие, реакция, читаемость, continuity, монтаж или техническое требование.
4. Сравнить плотность шотов между сценами и найти аномалии.
5. Не применять универсальную норму «шотов в минуту» без контекста стиля и сложности.
6. Оценить влияние на storyboard, layout, animation, render и review load.
7. Зафиксировать диапазон и confidence, пересмотреть после animatic.

### Приёмка
- Количество выводится из Shot Breakdown и воспроизводимо.
- Неопределённость и provisional shots обозначены.
- **Evidence:** Shot Count Report, breakdown version, estimate rationale.

### Failure modes
Число назначено сверху без постановки → выполнить shot breakdown. Избыточная coverage → проверить функцию и удалить лишнее. Оценка выдаётся за финальный факт до animatic → указать provisional status.

---

## 129. Определение персонажей в каждом шоте

### Цель
Зафиксировать присутствие, видимость и действия персонажей в каждом шоте для оценки анимации, continuity, озвучания и ассетов.

### Обязательный результат
**Shot–Character Matrix**.

### Операции
1. Указать on-screen characters, off-screen voices и background/crowd roles.
2. Для каждого персонажа отметить: speaking, acting, reacting, visible-only, silhouette/reflection или off-screen.
3. Связать Character ID с approved Character Identity Package и нужным rig/variant.
4. Указать эмоциональное/физическое состояние на входе и выходе шота.
5. Проверить screen position, orientation, eyeline и continuity.
6. Указать, требуется ли отдельная performance/animation pass.
7. Проверить, что персонаж не добавлен/исключён в шоте вопреки сценарию и постановочной логике.

### Приёмка
- Все персонажи в каждом шоте идентифицированы и имеют функцию/статус присутствия.
- Состояния и варианты связаны с canonical identity.
- **Evidence:** Shot–Character Matrix, identity/continuity cross-check.

### Failure modes
Неучтённый off-screen voice → добавить. Неверный variant/identity → исправить ссылки. Фоновый персонаж создаёт лишний объём → проверить необходимость.

---

## 130. Определение реквизита

### Цель
Выявить все предметы, которыми персонажи взаимодействуют или которые важны для действия, continuity и визуального смысла.

### Обязательный результат
**Prop Breakdown Register**.

### Операции
1. Выявить hero props, hand props, set dressing и recurring objects.
2. Назначить Prop ID и связать с canonical Asset ID, если предмет уже существует.
3. Для каждого использования указать владельца, состояние, местоположение и момент передачи.
4. Отметить props, влияющие на сюжет, физику, эксперимент или безопасность.
5. Указать варианты/состояния: чистый/повреждённый, включённый/выключенный, полный/пустой и т.п.
6. Проверить масштаб, хват, контакт, rig/physics needs и возможность анимации.
7. Различать реквизит и окружение по производственной функции; не дублировать asset records.

### Приёмка
- Все сюжетно значимые предметы учтены с Prop IDs.
- Передачи и изменения состояния прослеживаются.
- **Evidence:** Prop Register, prop continuity map, asset links.

### Failure modes
Предмет появляется без asset record → добавить. Состояние меняется между шотами → continuity defect. Один объект имеет несколько несвязанных ID → canonical merge.

---

## 131. Определение локаций

### Цель
Определить все пространства действия и их повторное использование, варианты и производственные особенности.

### Обязательный результат
**Location Breakdown Register**.

### Операции
1. Назначить Location ID каждой уникальной локации.
2. Указать внутреннее/внешнее пространство, масштаб, географию и драматургическую функцию.
3. Связать локацию с шотами, сценами и временными/сезонными вариантами.
4. Зафиксировать ключевые ориентиры, входы/выходы и spatial continuity.
5. Выявить общие наборы и повторное использование окружения.
6. Указать требования к моделированию, matte/background, lighting, simulation и camera access.
7. Проверить, что разные названия не скрывают один и тот же canonical location, и наоборот.

### Приёмка
- Все локации учтены и связаны с Shot IDs.
- Варианты и повторное использование определены.
- **Evidence:** Location Register, location-to-shot map.

### Failure modes
Локация не имеет устойчивой географии → уточнить. Дубли локаций → объединить canonical record. Новый вариант среды ошибочно принят за новую локацию → разделить location и variant.

---

## 132. Определение окружения

### Цель
Определить элементы среды, необходимые для постановки, визуального повествования и взаимодействия персонажей с миром.

### Обязательный результат
**Environment Breakdown**.

### Операции
1. Разделить environment на architecture/terrain, set dressing, vegetation, atmosphere, background population и interactive elements.
2. Определить foreground/midground/background layers, если это влияет на композицию и глубину.
3. Указать элементы, которые взаимодействуют с персонажами или меняются в ходе сцены.
4. Выявить reusable environment kits и уникальные hero elements.
5. Указать требования к масштабу, плотности, детализации и camera coverage.
6. Отметить environmental FX: ветер, вода, пыль, дождь, снег, туман, растительность в движении.
7. Проверить, что окружение не перегружает кадр и не мешает чтению действия.
8. Связать все элементы с Location ID и Asset ID.

### Приёмка
- Окружение декомпозировано по функциям и слоям.
- Интерактивные и статические элементы различены.
- **Evidence:** Environment Breakdown, location/asset map, visual readability notes.

### Failure modes
Всё окружение описано одним неделимым ассетом → декомпозировать по необходимости. Лишняя детализация без экранной функции → снизить scope. Неучтённый интерактивный элемент → добавить в asset/FX list.

---

## 133. Определение сложных анимационных действий

### Цель
Рано выявить действия, которые требуют повышенной анимационной экспертизы, специальных rigs, simulation, choreography или технического теста.

### Обязательный результат
**Complex Animation Action Register**.

### Операции
1. Найти действия с большим числом персонажей, сложным контактом, деформацией, трансформацией, балансом, массой, взаимодействием с тканью/волосами/мягкими телами или сложной камерой.
2. Описать действие по фазам, ключевым позам и изменениям состояния.
3. Определить требования к rig controls, constraints, contact solving, secondary motion и handoff между отделами.
4. Разделить animation complexity и FX/simulation complexity.
5. Указать, где нужна reference capture, expert review, motion test или prototype.
6. Определить reusable motion/rig solutions и их ограничения.
7. Оценить риск для сроков и качество fallback.
8. Проверить читаемость действия в storyboard/rough animatic.

### Приёмка
- Сложные действия выявлены до начала массового производства.
- Для критичных действий определены test/owner/fallback.
- **Evidence:** Complex Action Register, pose/motion notes, test plan.

### Failure modes
Сложное действие обнаружено только после анимации → добавить early risk review. Решение требует неизвестного rig → провести technical spike. Стилизация скрывает контакт/механику → уточнить action design.

---

## 134. Определение взаимодействий персонажей

### Цель
Зафиксировать физические и драматургические взаимодействия персонажей, влияющие на блокинг, контакт, анимацию и continuity.

### Обязательный результат
**Character Interaction Matrix**.

### Операции
1. Отметить разговорные, пространственные, контактные, групповые и синхронные взаимодействия.
2. Указать инициатора, партнёра, цель, контактные точки и результат.
3. Определить blocking, eyelines, distance, relative scale и screen direction.
4. Выявить сложные взаимодействия: подъём/перенос, объятие, толчок, совместное действие, передача предмета, crowd choreography.
5. Проверить безопасность и отсутствие непреднамеренно опасной имитации.
6. Связать с Character IDs, rig variants, Shot IDs и continuity.
7. Указать, требуется ли interaction test или отдельная постановочная проверка.

### Приёмка
- Все значимые взаимодействия описаны и имеют участников/результаты.
- Контактные и пространственные зависимости ясны.
- **Evidence:** Interaction Matrix, blocking notes, contact test plan.

### Failure modes
Контакт не имеет ясной точки/результата → уточнить. Масштаб персонажей не учтён → исправить blocking. Сложное групповое действие недооценено → разделить на manageable beats.

---

## 135. Определение взаимодействий с предметами

### Цель
Зафиксировать все действия персонажей с реквизитом и объектами среды, критичные для анимации, физики и continuity.

### Обязательный результат
**Character–Prop Interaction Register**.

### Операции
1. Для каждого контакта указать персонажа, Prop ID, действие, точку контакта и состояние до/после.
2. Определить grip/handedness, weight impression, articulation, collision/contact и release.
3. Отметить передачу, падение, бросок, деформацию, открытие/закрытие, включение/выключение.
4. Проверить физическую правдоподобность в пределах стилизации и правил мира.
5. Указать, какие действия требуют rig/constraint/physics support.
6. Связать interaction с continuity ledger и shot coverage.
7. Проверить, что объект не меняет положение/состояние без события.

### Приёмка
- Значимые object interactions имеют однозначные входные/выходные состояния.
- Все props связаны с canonical IDs.
- **Evidence:** Interaction Register, prop state map, contact notes.

### Failure modes
Предмет «прилипает» к руке без действия → добавить contact/release beats. Вес/масштаб не читается → уточнить performance. Состояние объекта теряется → исправить state ledger.

---

## 136. Определение физических эффектов

### Цель
Выявить эффекты, основанные на физических процессах или взаимодействиях с материалами, которые требуют simulation, animation или stylized treatment.

### Обязательный результат
**Physical Effects Register**.

### Возможные категории
Жидкости, дым/газ, огонь/тепло, пыль/частицы, ткань, волосы/шерсть, мягкие тела, разрушение, деформация, столкновения, гравитация, ветер, осадки, плавучесть и другие динамические процессы.

### Операции
1. Описать эффект и его функцию в шоте.
2. Определить физические/визуальные свойства и допустимую стилизацию.
3. Указать масштаб, длительность, взаимодействующие объекты и камеру.
4. Выбрать вероятный метод: hand animation, procedural, simulation, hybrid или 2D/stylized treatment.
5. Проверить технические ограничения и возможность повторного использования.
6. Для критичного/дорогого эффекта запланировать low-cost test.
7. Определить fallback и уровень fidelity, необходимый на экране.
8. Проверить соответствие Research Package, если эффект объясняет научное явление.

### Приёмка
- Каждый физический эффект имеет owner, метод/варианты и оценку риска.
- Неопределённые эффекты помечены для PoC.
- **Evidence:** Physical FX Register, method rationale, test/fallback plan.

### Failure modes
Симуляция выбрана без необходимости → сравнить с hand animation. Эффект визуально противоречит явлению → исправить. Дорогой эффект не имеет fallback → не утверждать estimate.

---

## 137. Определение визуальных эффектов

### Цель
Определить стилизованные/графические эффекты, поддерживающие визуальное повествование, атмосферу и читаемость.

### Обязательный результат
**Visual Effects Breakdown**.

### Операции
1. Разделить physical FX и designed/stylized VFX.
2. Выявить glow, trails, impact shapes, magic/science visualization, graphic overlays, transitions и abstract visualizations.
3. Для каждого VFX cue указать цель, trigger, duration, screen space/world space и relationship to action.
4. Проверить, что визуализация не искажает научное содержание и не создаёт ложную причинность.
5. Указать style constraints, compositing needs, color management и delivery requirements.
6. Определить reusable templates и уникальные эффекты.
7. Проверить readability на целевом размере и на фоне сцены.
8. Зафиксировать временные референсы и права.

### Приёмка
- VFX cues имеют ясную функцию и техническую спецификацию на уровне breakdown.
- Стиль согласуется с approved visual identity (когда она доступна).
- **Evidence:** VFX Breakdown, reference manifest, readability review.

### Failure modes
Эффект украшает, но мешает действию → упростить. VFX дублирует physical FX → согласовать единый метод. Эффект не соответствует стилю → передать на visual direction review.

---

## 138. Определение специальных технических требований

### Цель
Выявить шоты и сцены, для которых нужны особые технические условия, pipeline tools, форматы, вычислительные ресурсы или специализированная экспертиза.

### Обязательный результат
**Special Technical Requirements Register**.

### Операции
1. Определить требования к resolution, frame rate, aspect ratio, color management, bit depth и delivery только в пределах утверждённого production spec.
2. Выявить сложную камеру, stereoscopic/multi-view, volumetrics, simulation, crowd, procedural systems, compositing и unusual render needs.
3. Зафиксировать software/tool/version dependencies и совместимость.
4. Определить interchange formats (например, OpenTimelineIO, OpenUSD, OpenEXR) только если они реально нужны выбранному pipeline.
5. Указать compute/storage/network needs и возможные bottlenecks.
6. Определить security, access, backup и archival requirements для критичных данных.
7. Провести technical spike для высокорисковых зависимостей до фиксации оценки.
8. Зафиксировать owner, evidence, fallback и acceptance criteria.

### Приёмка
- Специальные требования выявлены и связаны с конкретными shots/assets.
- Неизвестные зависимости имеют владельцев и план теста.
- **Evidence:** Technical Requirements Register, compatibility matrix, spike results.

### Failure modes
Формат выбран «потому что модный» → обосновать use case. Версия ПО несовместима → выполнить compatibility test. Compute не учтён → пересчитать scope и schedule.

---

## 139. Определение необходимых ассетов

### Цель
Сформировать полный перечень цифровых и производственных ассетов, необходимых для реализации сценария.

### Обязательный результат
**Required Asset Inventory** с canonical Asset IDs.

### Категории
Characters, rigs, props, environments, locations, set dressing, vehicles, FX, materials, textures, motion libraries, graphics, audio elements, fonts, source references и pipeline templates — по фактической необходимости.

### Операции
1. Свести asset usage из всех Scene/Shot/Character/Prop/Location/FX records.
2. Для каждого ассета определить type, purpose, owner, required variants и quality level.
3. Указать, в каких шотах/сценах он используется и какие требования к нему предъявляются.
4. Разделить production asset, research reference, licensed third-party asset и temporary placeholder.
5. Проверить права, provenance, identity/style requirements и техническую готовность.
6. Установить canonical Asset ID и версию; не создавать дубликаты из-за различия display names.
7. Определить dependencies: rig requires model, FX requires interaction geometry, lighting requires environment, etc.
8. Указать priority, first-needed date и criticality.

### Приёмка
- Все требуемые ассеты имеют ID, назначение и usage links.
- Нет production-use ассетов с неизвестными правами.
- **Evidence:** Asset Inventory, asset-to-shot coverage, rights/provenance report.

### Failure modes
Ассет пропущен → coverage audit. Placeholder ошибочно принят за final → status gate. Один asset имеет дублирующие ID → canonical merge.

---

## 140. Определение повторно используемых ассетов

### Цель
Найти ассеты, которые можно безопасно и качественно использовать повторно, снизив стоимость и время без потери непрерывности и выразительности.

### Обязательный результат
**Asset Reuse Assessment**.

### Операции
1. Сопоставить Required Asset Inventory с существующей canonical library.
2. Проверить identity, style, topology/rig compatibility, scale, texture/material setup, license scope и техническую версию.
3. Разделить reuse без изменений, reuse с approved variant, rebuild/update и not reusable.
4. Оценить стоимость адаптации против создания нового ассета.
5. Проверить, не создаёт ли повторение визуальную монотонность или continuity conflicts.
6. Определить допустимые контекстные вариации и ограничения.
7. Зафиксировать источник, владельца, version/hash и downstream usage.
8. Повторно использовать только после technical/visual/rights review.

### Приёмка
- Для каждого потенциально повторного ассета есть обоснованный статус.
- Повторное использование не нарушает identity, стиль, права и техническую совместимость.
- **Evidence:** Reuse Assessment, compatibility check, rights check, cost comparison.

### Failure modes
Ассет визуально похож, но технически несовместим → адаптация/пересоздание. Лицензия не покрывает новый проект → блокировать reuse. Повторение ухудшает storytelling → создать variant/new asset.

---

## 11. Сквозные gates G126–G140

| Gate | Условие прохождения | Fail-closed действие |
|---|---|---|
| G126 Scene Breakdown | Все сцены учтены и связаны с approved script | Блокировать дальнейшую декомпозицию |
| G127 Shot Breakdown | Шоты покрывают сценическое действие | Вернуть на постановочный разбор |
| G128 Shot Count | Количество обосновано breakdown и confidence | Не использовать как production baseline |
| G129 Character Matrix | Персонажи и состояния учтены в каждом шоте | Исправить coverage |
| G130 Props | Реквизит и состояния имеют IDs | Блокировать asset estimate |
| G131 Locations | Локации канонизированы и связаны с шотами | Исправить location map |
| G132 Environment | Элементы среды декомпозированы по функции | Уточнить environment scope |
| G133 Complex Actions | Сложные действия выявлены и имеют test/fallback | Не фиксировать оценку без проверки |
| G134 Character Interactions | Контакты и blocking определены | Исправить interaction breakdown |
| G135 Prop Interactions | Взаимодействия и состояния объектов прослеживаются | Исправить state map |
| G136 Physical FX | Физические эффекты имеют метод и риск | Запросить PoC/перепроектировать |
| G137 Visual FX | VFX cues функциональны и читаемы | Упростить/пересогласовать |
| G138 Technical Requirements | Особые требования и зависимости подтверждены | Не утверждать technical baseline |
| G139 Required Assets | Инвентарь полный и имеет canonical IDs | Блокировать asset planning |
| G140 Reuse Assessment | Повторное использование проверено по identity/rights/tech | Не включать неподтверждённый reuse |

Каждый gate хранит критерии и версию, reviewer, timestamp, evidence, результат, исключения и причину отказа.

## 12. Definition of Done для пакета 126–140

- Все сцены утверждённого сценария декомпозированы и сверены.
- Shot Breakdown имеет стабильные IDs и обоснованный shot count.
- Персонажи, props, locations и environment связаны с каждым релевантным шотом.
- Сложные действия и взаимодействия выявлены с test/fallback plans.
- Physical FX и designed VFX разделены и имеют владельцев.
- Специальные технические требования привязаны к реальным задачам, а не к моде.
- Required Asset Inventory имеет canonical IDs, usage и rights status.
- Потенциальное reuse проверено по identity, стилю, технической совместимости и лицензиям.
- Неопределённости и оценочные допущения имеют owner и confidence.
- Результаты готовы к оценке новых ассетов, зависимостей, сложности, затрат и рисков в items 141–149.

**Документ задаёт процесс и критерии; он не означает, что конкретный сценарий уже декомпозирован или ассеты уже созданы.**

## 13. Передача в items 141–149

Передать Scene Breakdown, Shot Breakdown, Shot Count Estimate, Shot–Character Matrix, Prop/Location/Environment Registers, Complex Action Register, Interaction Registers, Physical/Visual FX Breakdowns, Technical Requirements, Required Asset Inventory и Reuse Assessment. Следующий пакет завершит production analytics и подготовит первоначальную очередь производства.

---
