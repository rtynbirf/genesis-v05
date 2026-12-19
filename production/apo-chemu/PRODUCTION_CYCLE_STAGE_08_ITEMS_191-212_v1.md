# Production Cycle — Stage 08, items 191–212
## «А ПОЧЕМУ?» — детали дизайна, character sheets, identity validation и approval
**Версия:** 1.0  
**Статус:** предложено к ревью (не утверждено)  
**Исходные пункты:** 191–212 файла «ПРОИЗВОДСТВО.txt»  
**Вход:** Character Registers, behavior/motion profiles, Head Shape Sheet и approved Visual Direction Bible (items 171–190)  
**Выход:** утверждённые Character Identity Packages и design baseline для производства

> Пакет переводит базовую модель персонажа в полный production-ready дизайн. Главная цель — не просто привлекательность концепт-арта, а узнаваемость, стабильность между ракурсами и эмоциями, техническая анимируемость и управляемые вариации.

---

## 0. Принципы character design

1. **Identity before decoration:** лицо, силуэт, пропорции и поведение должны сохранять узнаваемость до добавления мелких деталей.
2. **Canonical features:** критические признаки неизменны; допустимые вариации явно ограничены.
3. **Design for performance:** волосы, одежда, обувь и аксессуары проверяются в движении, контакте и мимике.
4. **Turnaround is a model contract:** виды должны описывать одну и ту же форму, а не набор независимых красивых изображений.
5. **Sheets are production tools:** каждый лист имеет задачу и единые IDs/версии.
6. **No visual drift:** все варианты ссылаются на Character ID и утверждённый Character Identity Package.
7. **Rights and provenance:** внешние визуальные референсы имеют источник и разрешённый scope.
8. **Rig-aware, not rig-led:** дизайн учитывает технические ограничения, но не теряет выразительность только ради простоты рига.
9. **Localization-ready:** рот/phoneme shapes и произношение учитывают языки проекта, если предусмотрена локализация.
10. **Formal approval:** ни один concept image не становится каноном без review и утверждения точной версии.

## 1. Единая Character Design Artifact Record

Character ID; artifact ID/type; version; canonical feature links; view/pose/expression; dimensions/proportions; palette; source/reference IDs; rights status; technical/rig notes; approved variants; owner; reviewers; status; hash; change history.

---

## 191. Разработка глаз

### Цель
Создать узнаваемую и технически реализуемую систему глаз, обеспечивающую направление взгляда, эмоции и выразительность персонажа.

### Обязательный результат
**Eye Design Sheet**.

### Операции
1. Определить форму, размер, посадку, расстояние, веки, зрачки/радужку и характерные особенности.
2. Разделить identity-critical features и допустимые expression deformations.
3. Проверить фронтальный, профильный и 3/4 ракурсы.
4. Определить правила gaze direction, eye darts, blinks и focus.
5. Проверить совместимость с мимикой, головой, rig controls и lip sync.
6. Проверить читаемость на целевом размере и без опоры на цвет.
7. Определить допустимый уровень exaggeration и крайние эмоциональные состояния.
8. Сверить с Character Identity и Visual Direction Bible.

### Приёмка
- Глаза узнаваемы и сохраняют форму в основных ракурсах/эмоциях.
- Взгляд управляем и технически анимируем.
- **Evidence:** Eye Sheet, angle/expression tests, rig feasibility review.

### Failure modes
Глаза меняют расстояние/форму между ракурсами → выполнить construction/turn test. Выражение нечитаемо → пересмотреть форму/контраст. Rig не поддерживает направление взгляда → technical spike.

---

## 192. Разработка носа, рта и других особенностей лица

### Цель
Зафиксировать отличительные черты лица и их взаимодействие с мимикой, речью и узнаваемостью.

### Обязательный результат
**Facial Feature Design Sheet**.

### Операции
1. Определить форму/положение носа, рта, щёк, ушей, усов/вибрисс и других характерных элементов.
2. Установить identity-critical dimensions и допустимые вариации.
3. Проверить фронтальный, профильный и 3/4 виды.
4. Проверить deformation при улыбке, удивлении, речи и других ключевых эмоциях.
5. Согласовать с Mouth Shape Sheet и Expression Sheet.
6. Проверить читаемость без чрезмерной детализации.
7. Для животных/фантастических существ сверить анатомические допущения и функциональность.
8. Зафиксировать технические требования к topology/rig.

### Приёмка
- Лицевые признаки стабильны и поддерживают эмоции/речь.
- **Evidence:** Facial Feature Sheet, expression/angle tests, identity review.

### Failure modes
Черты лица «плавают» в ракурсах → turnaround construction. Рот мешает артикуляции → пересмотреть shape/rig. Детали теряются на экране → упростить/усилить primary forms.

---

## 193. Разработка причёски

### Цель
Создать форму волос/шерсти/перьев или иного покрова, поддерживающую силуэт, характер и движение.

### Обязательный результат
**Hair/Fur Design Sheet**.

### Операции
1. Определить основную массу, пряди/пучки, направление роста и характерный силуэт.
2. Разделить immutable silhouette cues и допустимые динамические изменения.
3. Определить, какие части статичны, деформируются или требуют secondary motion.
4. Проверить front/side/3/4/back views.
5. Проверить пересечения с лицом, одеждой, ушами и аксессуарами.
6. Оценить topology/rig/simulation needs и render cost.
7. Проверить читаемость в движении и отсутствие нежелательных артефактов.
8. Сверить с anatomy/style identity.

### Приёмка
- Причёска узнаваема в основных ракурсах и поддерживает движение.
- **Evidence:** Hair/Fur Sheet, motion tests, technical review.

### Failure modes
Силуэт меняется между видами → закрепить volume guide. Волосы закрывают эмоцию → изменить staging/design. Simulation чрезмерно дорогая → упростить форму или использовать controlled animation.

---

## 194. Разработка одежды

### Цель
Создать костюм, отражающий характер и функцию персонажа, оставаясь читаемым, непрерывным и анимируемым.

### Обязательный результат
**Costume Design Sheet**.

### Операции
1. Определить назначение одежды, характерные формы и связь с миром/ролью.
2. Зафиксировать слои, материалы, швы, застёжки и ключевые детали на нужном уровне.
3. Разделить immutable costume features и approved variants (сезон, сцена, состояние).
4. Проверить front/side/back и ключевые позы.
5. Проверить диапазон движения, деформацию, collisions и доступ к лицу/рукам.
6. Оценить cloth simulation vs rigged geometry vs stylized fixed shapes.
7. Проверить continuity, износ/намокание/загрязнение, если это влияет на историю.
8. Убедиться, что костюм не нарушает Character Identity и Visual Direction Bible.
9. Проверить культурную/возрастную уместность и отсутствие неосознанного копирования узнаваемого костюма.

### Приёмка
- Костюм узнаваем, функционален и поддерживает анимацию.
- Варианты и состояния документированы.
- **Evidence:** Costume Sheet, movement/collision tests, continuity and identity review.

### Failure modes
Костюм красив в покое, но ломается в движении → motion test. Неясно, какие детали постоянны → identity lock. Cloth simulation не оправдана → упростить/зафиксировать форму.

---

## 195. Разработка обуви

### Цель
Определить форму, конструкцию и поведение обуви/лап/опорных элементов, влияющих на силуэт, контакт с поверхностью и походку.

### Обязательный результат
**Footwear Design Sheet** либо N/A для персонажей, у которых обувь отсутствует по анатомии/концепции.

### Операции
1. Определить форму, подошву/опорную поверхность, материалы и отличительные признаки.
2. Проверить scale, foot roll, contact, bending и deformation.
3. Согласовать с характером движения и анатомией.
4. Проверить сцены ходьбы, бега, прыжка, остановки и взаимодействия с props.
5. Указать варианты и состояния.
6. Для персонажей без обуви документировать особенности стоп/лап и контакт с поверхностью.

### Приёмка
- Обувь/опорные элементы поддерживают силуэт и механику движения.
- **Evidence:** Footwear Sheet, contact/motion tests, identity review.

### Failure modes
Стопа скользит/проваливается → исправить contact model. Обувь меняет масштаб → proportion check. N/A не обоснован → зафиксировать анатомическое решение.

---

## 196. Разработка аксессуаров

### Цель
Определить аксессуары, которые усиливают узнаваемость и характер, не создавая лишних continuity и animation risks.

### Обязательный результат
**Accessory Design Register**.

### Операции
1. Выявить аксессуары с реальной сюжетной/визуальной функцией.
2. Назначить Asset/Prop IDs и указать, являются ли они постоянной частью identity или съёмным реквизитом.
3. Определить размер, форму, материал, крепление и контакт с телом.
4. Проверить движение, collisions, secondary motion и риск потери/перемещения.
5. Установить approved variants и правила появления/снятия.
6. Проверить права на сторонние элементы/бренды, если применимо.
7. Не добавлять мелкие детали, которые не читаются и повышают стоимость без пользы.

### Приёмка
- Каждый аксессуар имеет функцию, ID и правила использования.
- **Evidence:** Accessory Register, attachment/motion tests, rights review.

### Failure modes
Аксессуар меняет положение без события → continuity rule. Деталь перегружает дизайн → удалить/упростить. Сторонний trademark используется без проверки → legal review.

---

## 197. Разработка цветовой палитры персонажа

### Цель
Создать стабильную палитру, которая поддерживает узнаваемость, разделение персонажей и согласованность с общей цветовой системой.

### Обязательный результат
**Character Color Palette Sheet**.

### Операции
1. Определить base, secondary, accent и optional/context colors.
2. Зафиксировать цветовые значения в выбранном color-managed pipeline после технической проверки.
3. Проверить персонажа на разных фонах, освещении и соседстве с другими персонажами.
4. Проверить различимость в grayscale и при особенностях цветовосприятия.
5. Установить, какие изменения цвета допустимы из-за света/среды, а какие нарушают identity.
6. Проверить совместимость с общим Color Direction Guide.
7. Подготовить palette swatches и material tests.

### Приёмка
- Палитра стабильна, различима и согласована с общей системой.
- **Evidence:** Palette Sheet, lighting/background tests, accessibility review.

### Failure modes
Персонажи сливаются по цвету → проверить value/silhouette separation. Палитра меняется от художника к художнику → закрепить canonical values. Цвет используется как единственный идентификатор → усилить форму/паттерн.

---

## 198. Создание Character Concept Art

### Цель
Визуально исследовать и выбрать цельный дизайн персонажа на основе утверждённых характеристик и визуального направления.

### Обязательный результат
**Character Concept Art Set** с вариантами, annotations и selection rationale.

### Операции
1. Подготовить design brief с Character ID, role, immutable features и visual constraints.
2. Создать варианты по крупным формам/силуэту/пропорциям до детализации.
3. Оценить варианты по узнаваемости, эмоциональности, анимируемости, story fit и production cost.
4. Проверить варианты в neutral pose и ключевых действиях.
5. Сохранить lineage: исходные идеи, выбранные элементы и причины отказа.
6. Не копировать конкретных чужих персонажей; проверять сходство и provenance референсов.
7. Выбрать concept direction через review, а не по одной эффектной иллюстрации.
8. Перевести выбранный вариант в construction/turnaround stage.

### Приёмка
- Концепт отражает character brief и visual direction.
- Выбор имеет rationale и не нарушает права/identity.
- **Evidence:** Concept Art Set, design brief, review matrix, originality/provenance notes.

### Failure modes
Детализация скрывает слабый силуэт → вернуться к shape design. Вариант не анимируем → провести motion/rig review. Дизайн слишком близок к существующему → изменить distinctive features.

---

## 199. Создание Character Turnaround

### Цель
Зафиксировать единую трёхмерную/пространственную форму персонажа в согласованных ракурсах для моделирования, rigging и визуальной continuity.

### Обязательный результат
**Character Turnaround Sheet**.

### Операции
1. Создать front, side, back и 3/4 views; дополнительные углы — по необходимости.
2. Согласовать масштаб, baseline, camera/projection и neutral pose.
3. Сохранить единые proportions, feature placement, silhouette и costume details.
4. Проверить соответствие головы/лица/волос/одежды/обуви/аксессуаров.
5. Добавить construction lines и измеримые контрольные точки, если нужны.
6. Проверить, что виды представляют один объём, а не отдельные иллюстрации.
7. Сверить с Character ID и approved concept version.

### Приёмка
- Все ракурсы геометрически согласованы и узнаваемы.
- **Evidence:** Turnaround Sheet, alignment overlay, proportion audit.

### Failure modes
Ракурсы не совпадают → повторить construction. Back view не разработан → дополнить. Perspective distortion выдана за форму → стандартизировать projection.

---

## 200. Создание Character Model Sheet

### Цель
Собрать рабочую спецификацию дизайна персонажа для моделирования/рисования и контроля постоянства формы.

### Обязательный результат
**Character Model Sheet**.

### Содержание
Canonical views; proportion marks; silhouette; facial construction; costume/accessories; palette references; material notes; scale; identity-critical features; allowed variations; do-not-change features; technical notes.

### Операции
1. Свести утверждённые turnaround и design sheets.
2. Указать размеры/пропорции и важные landmarks.
3. Отметить critical features и допустимые context-specific variations.
4. Указать материал/цвет/детали, которые нельзя угадывать по референсу.
5. Добавить do/don't examples.
6. Связать каждую страницу с Character ID и version.
7. Провести review художником, моделлером/аниматором и identity owner.

### Приёмка
- Model Sheet достаточен для воспроизведения персонажа без устных догадок.
- **Evidence:** Model Sheet, feature checklist, cross-department review.

### Failure modes
Критические признаки не отмечены → добавить identity map. Лист противоречит turnaround → определить canonical source и исправить. Материалы/цвет не определены → дополнить.

---

## 201. Создание Expression Sheet

### Цель
Показать диапазон лицевых выражений и переходов, необходимых для сценария и эмоционального диапазона персонажа.

### Обязательный результат
**Expression Sheet**.

### Операции
1. Выбрать эмоции, реально нужные истории и персонажу.
2. Показать subtle/medium/strong intensity там, где это оправдано.
3. Сохранить identity-critical features между выражениями.
4. Проверить разные ракурсы и взаимодействие глаз/рта/бровей/ушей.
5. Отметить expression controls и технические ограничения.
6. Проверить, что выражения не становятся карикатурными/неуместными для возраста и тона.
7. Связать выражения с emotional beats и Character ID.

### Приёмка
- Выражения различимы, узнаваемы и анимируемы.
- **Evidence:** Expression Sheet, angle tests, facial rig notes.

### Failure modes
Все эмоции отличаются только ртом → пересмотреть facial acting. Выражения ломают лицо → определить deformation limits. Нет subtle states → добавить диапазон.

---

## 202. Создание Pose Sheet

### Цель
Зафиксировать ключевые позы, раскрывающие характер, силуэт, вес, баланс и типичные действия персонажа.

### Обязательный результат
**Pose Sheet**.

### Операции
1. Выбрать poses из сценарных действий и character signature.
2. Включить neutral, action, reaction, emotional, interaction и recovery poses по необходимости.
3. Проверить силуэт и линию действия.
4. Сохранить пропорции и identity-critical features в экстремальных позах.
5. Проверить баланс, контакт и анимируемость.
6. Указать, какие позы являются canonical examples, а какие — exploratory.
7. Связать с Shot IDs и action beats.

### Приёмка
- Поза читается в силуэте и поддерживает действие.
- **Evidence:** Pose Sheet, silhouette tests, action references.

### Failure modes
Поза эффектна, но не выражает действие → определить intent. Пропорции ломаются → revise pose/deformation. Нет опорных точек → добавить balance/contact notes.

---

## 203. Создание Gesture Sheet

### Цель
Зафиксировать характерные жесты и короткие поведенческие сигналы персонажа.

### Обязательный результат
**Gesture Sheet**.

### Операции
1. Выбрать жесты, поддерживающие личность, речь и взаимодействия.
2. Определить форму, амплитуду, направление, timing и контекст использования.
3. Различить habitual gestures и scene-specific gestures.
4. Проверить, что жесты не повторяются механически и не конфликтуют с dialogue/performance.
5. Проверить читаемость и совместимость с rig.
6. Сохранить варианты и ограничения по частоте.

### Приёмка
- Жесты помогают узнаваемости и исполнению.
- **Evidence:** Gesture Sheet, motion tests, character review.

### Failure modes
Жесты чрезмерно частые → определить triggers. Жест не читается → упростить. Разные персонажи используют один signature → дифференцировать.

---

## 204. Создание Mouth Shape Sheet

### Цель
Подготовить формы рта для речи и артикуляции с учётом языков, фонетики и визуального стиля.

### Обязательный результат
**Mouth Shape / Viseme Sheet**.

### Операции
1. Определить целевые языки и фонетические требования.
2. Сгруппировать фонемы в визуально различимые visemes по нужной системе.
3. Создать neutral, closed, open, wide, rounded, teeth/lip contact и другие необходимые формы.
4. Проверить синхронизацию с диалогом и диапазон движения челюсти/губ.
5. Сохранить identity-critical mouth proportions и допустимые exaggerations.
6. Проверить читаемость на фронтальном и 3/4 ракурсах.
7. Согласовать с facial rig, animator workflow и voice timing.
8. Не создавать избыточные shapes, если они не повышают качество lip sync.

### Приёмка
- Viseme set покрывает целевые языки и совместим с rig.
- **Evidence:** Mouth Shape Sheet, phoneme/viseme mapping, lip-sync test.

### Failure modes
Языки не учтены → расширить mapping. Рот меняет identity → зафиксировать proportions. Shapes слишком многочисленны без пользы → оптимизировать.

---

## 205. Создание Character Lineup

### Цель
Сравнить персонажей рядом, проверить различимость, пропорции, масштаб и визуальную гармонию ансамбля.

### Обязательный результат
**Character Lineup Sheet**.

### Операции
1. Собрать персонажей в одинаковом масштабе/условиях и neutral pose.
2. Проверить силуэтную и пропорциональную дифференциацию.
3. Указать рост/масштаб и важные отношения размеров.
4. Проверить цветовую separation и визуальную иерархию.
5. Проверить ensemble balance: персонажи различимы, но принадлежат одному миру.
6. Отметить дублирующие формы/роли и возможные continuity risks.
7. Сверить с approved character roster.

### Приёмка
- Персонажи узнаваемы рядом и не сливаются по форме/масштабу.
- **Evidence:** Lineup Sheet, silhouette/color/scale audit.

### Failure modes
Несколько персонажей визуально неразличимы → изменить крупные признаки. Разный масштаб в lineup → нормализовать. Ансамбль не выглядит единым миром → проверить art direction.

---

## 206. Создание Character Relationship Map

### Цель
Визуально зафиксировать отношения персонажей, связи, конфликты, доверие и драматургическую динамику.

### Обязательный результат
**Character Relationship Map** с canonical Character IDs.

### Операции
1. Перечислить всех значимых персонажей и связи между ними.
2. Для каждой связи указать тип, взаимность, уровень доверия/зависимости и драматургическую функцию.
3. Разделить стабильные отношения и episode/season-specific изменения.
4. Связать отношения с Story Bible и Character Arc Records.
5. Проверить, что схема не подменяет сложные отношения упрощёнными ярлыками.
6. Указать unresolved relationship questions и владельцев.

### Приёмка
- Все важные связи отражены и согласованы с историей.
- **Evidence:** Relationship Map, story/character consistency review.

### Failure modes
Связи не совпадают с текущей историей → синхронизировать. Карта слишком упрощает/стереотипизирует → добавить контекст. Неясно, кто источник истины → назначить canonical owner.

---

## 207. Создание Character Identity Package

### Цель
Собрать все утверждённые визуальные и поведенческие признаки в единый пакет идентичности, который предотвращает drift между изображениями, сценами, эпизодами и производственными отделами.

### Обязательный результат
**Character Identity Package (CIP)** — versioned, human-readable и machine-readable.

### Структура CIP
- immutable Character ID и canonical name;
- identity-critical features с criticality levels;
- approved canonical views и proportions;
- head/face/eye/nose/mouth/hair/fur/costume/footwear/accessory specs;
- palette/material references;
- personality/behavior/motion signatures;
- expression/pose/gesture/mouth shape sheets;
- lineup/relationship references;
- allowed variations by context;
- forbidden/unapproved changes;
- rig/model constraints and technical notes;
- source/reference provenance and rights;
- validation evidence, approvals, version/hash and change history.

### Операции
1. Собрать утверждённые артефакты 171–206.
2. Установить authoritative source для каждого атрибута.
3. Разделить immutable features, critical features, flexible features и context-specific variants.
4. Проверить отсутствие противоречий между model sheet, turnaround, expression, pose и rig requirements.
5. Создать machine-readable manifest с IDs, versions, links и validation status.
6. Установить LOCKED/APPROVED/IN_REVIEW/REJECTED status semantics.
7. Определить change control, owner и revalidation triggers.
8. Сохранить immutable snapshot после утверждения.

### Приёмка
- CIP самодостаточен для проверки и воспроизведения персонажа.
- Нет конфликтующих canonical values.
- **Evidence:** CIP, manifest, consistency audit, identity validation results.

### Failure modes
CIP — папка картинок без правил → добавить features/variations. Два документа спорят о canonical форме → определить authoritative source. Неучтённый variant используется в production → заблокировать до approval.

---

## 208. Проверка узнаваемости персонажа с разных ракурсов

### Цель
Проверить, что персонаж сохраняет идентичность при смене ракурса, перспективы, масштаба и позы.

### Обязательный результат
**Multi-Angle Identity Validation Report**.

### Операции
1. Проверить front, 3/4, profile, back и критичные camera angles.
2. Сравнить landmarks, silhouette, proportions и feature placement с CIP.
3. Проверить нейтральное и эмоциональное состояние.
4. Проверить малый размер и частичное перекрытие, если это встречается в шотах.
5. Отделить допустимую перспективную деформацию от identity drift.
6. Зафиксировать отклонения по feature criticality.
7. Повторить тест после исправлений.

### Приёмка
- Все critical features сохраняются в допустимых пределах.
- **Evidence:** angle comparison sheet, landmark report, defect closure.

### Failure modes
Ключевой признак исчезает в профиль → изменить construction/design. Перспектива используется как оправдание drift → определить допустимые bounds. Нет проверки back view → добавить.

---

## 209. Проверка сохранения пропорций

### Цель
Проверить стабильность пропорций персонажа между видами, позами, сценами и исполнителями.

### Обязательный результат
**Proportion Consistency Report**.

### Операции
1. Сравнить canonical proportion landmarks с turnaround/model sheet.
2. Проверить head/body ratio, limb lengths, spacing и scale relations.
3. Проверить extreme poses и deformation limits.
4. Проверить персонажа рядом с другими героями/props/environment.
5. Использовать tolerance ranges, а не требовать одинакового пиксельного совпадения при перспективе.
6. Зафиксировать отклонения и определить, являются ли они ошибкой или approved stylization.
7. Проверить rig/model controls, которые могут вызывать drift.

### Приёмка
- Пропорции сохраняются в пределах утверждённых допусков.
- **Evidence:** Proportion Report, overlay comparisons, rig/pose test.

### Failure modes
Масштаб плавает между шотами → проверить scene/shot references. Деформация ломает ratio → исправить rig/design. Нет tolerances → задать до массового производства.

---

## 210. Проверка эмоциональной выразительности

### Цель
Убедиться, что персонаж может ясно выражать требуемые эмоции и переходы без потери узнаваемости.

### Обязательный результат
**Emotional Expressiveness Validation**.

### Операции
1. Проверить эмоции из Expression Sheet на разных ракурсах.
2. Сопоставить лицо, позу, жест, взгляд и голос.
3. Проверить subtle/medium/strong intensities и transitions.
4. Проверить, что эмоции читаются на целевом размере и без чрезмерной деформации.
5. Проверить отсутствие uncanny/unintended expressions.
6. Сверить с character emotional arc и сценарием.
7. Получить feedback от режиссёра/аниматора и при необходимости audience proxy test.

### Приёмка
- Ключевые эмоции читаются и соответствуют персонажу.
- **Evidence:** Expression Validation, performance test, review notes.

### Failure modes
Эмоция читается только крупным планом → усилить форму/позу. Выражение ломает identity → скорректировать deformation. Голос и лицо конфликтуют → performance review.

---

## 211. Проверка возможности анимации

### Цель
Подтвердить, что дизайн можно эффективно и качественно анимировать в рамках выбранного pipeline и производственных ограничений.

### Обязательный результат
**Animation Feasibility Report** и representative rig/motion tests.

### Операции
1. Проверить topology/deformation zones, joints, facial controls, hair/cloth/accessory interactions.
2. Протестировать основные действия из Shot List: walk/run/turn, acting, contact, interaction, extremes и эмоции.
3. Проверить rig controls, animator usability и consistency across shots.
4. Оценить secondary motion/simulation requirements и fallback.
5. Проверить, что design complexity соответствует cost/quality tier.
6. Выявить элементы, которые ломаются при перспективе/контакте/мимике.
7. Согласовать изменения дизайна с Character Identity owner; не упрощать критические признаки молча.
8. Зафиксировать known limitations и допустимые workarounds.

### Приёмка
- Ключевые действия воспроизводимы в rig/animation pipeline.
- Нет неразрешённых критических technical blockers.
- **Evidence:** Rig tests, motion tests, Animation Feasibility Report, issue log.

### Failure modes
Красивый дизайн не деформируется → redesign/rig change. Тестируется только neutral pose → добавить action tests. Workaround нарушает identity → change request.

---

## 212. Утверждение дизайна персонажей

### Цель
Получить формальное утверждение точных версий Character Identity Packages и разрешить переход к производству персонажей/ассетов.

### Обязательный результат
**Character Design Approval Record** и immutable approved CIP snapshots.

### Approval workflow
1. Проверить полноту items 171–211.
2. Убедиться, что concept art, turnaround, model sheet и все supporting sheets согласованы.
3. Проверить multi-angle identity, proportions, emotional expressiveness и animation feasibility.
4. Получить review art director, director, character design lead, animation/rig lead и identity owner по применимости.
5. Проверить rights/provenance референсов и отсутствие недопустимого сходства.
6. Утвердить каждый Character ID и точную CIP version/hash отдельно.
7. Принять одно решение:
   - `APPROVED_FOR_CHARACTER_PRODUCTION`;
   - `APPROVED_WITH_CONDITIONS`;
   - `RETURN_FOR_REVISION`;
   - `REJECTED`.
8. Зафиксировать owner, reviewers, timestamp, rationale, conditions и dissent.
9. Сохранить immutable snapshot и запретить незаметное изменение canonical features.
10. Перевести Character Design в `READY_FOR_STAGE_09` только после закрытия блокирующих условий.

### Приёмка
- Каждый production character имеет утверждённый CIP и версию.
- Критические identity/animation/rights blockers отсутствуют.
- **Evidence:** Approval Record, CIP snapshots/hashes, review sign-offs, condition closure.

### Failure modes
Утверждена только concept art, а не production sheets → approval не завершён. Разные персонажи утверждены по разным несовместимым правилам → выполнить ensemble consistency review. Условия не закрыты → блокировать production handoff.

---

## 11. Сквозные gates G191–G212

| Gate | Условие прохождения | Fail-closed действие |
|---|---|---|
| G191 Eyes | Глаза стабильны и анимируемы | Пересмотреть eye design |
| G192 Facial Features | Черты лица согласованы и узнаваемы | Повторить face/angle tests |
| G193 Hair/Fur | Покров стабилен и поддерживает motion | Motion/rig review |
| G194 Costume | Одежда функциональна и continuity-safe | Переработать costume |
| G195 Footwear | Опора/обувь поддерживает механику | Contact test |
| G196 Accessories | Аксессуары имеют IDs и правила | Уточнить register |
| G197 Palette | Палитра различима и согласована | Повторить color tests |
| G198 Concept Art | Выбранный концепт соответствует brief и originality | Повторить design review |
| G199 Turnaround | Ракурсы геометрически согласованы | Исправить construction |
| G200 Model Sheet | Спецификация воспроизводима | Дополнить canonical data |
| G201 Expression Sheet | Эмоции читаемы и сохраняют identity | Facial review |
| G202 Pose Sheet | Позы читаемы и поддерживают действие | Pose/silhouette test |
| G203 Gesture Sheet | Жесты различимы и функциональны | Переработать gestures |
| G204 Mouth Shape | Visemes покрывают целевые языки | Lip-sync test |
| G205 Lineup | Ансамбль различим и масштаб согласован | Ensemble review |
| G206 Relationship Map | Связи соответствуют Story Bible | Синхронизировать canon |
| G207 Identity Package | CIP полный и без конфликтующих canonical records | Блокировать identity lock |
| G208 Multi-Angle | Узнаваемость сохраняется в ракурсах | Исправить critical features |
| G209 Proportions | Пропорции в допустимых пределах | Исправить model/rig |
| G210 Expressiveness | Эмоции читаемы и соответствуют character | Повторить performance tests |
| G211 Animation Feasibility | Ключевые действия проходят rig/motion tests | Блокировать production readiness |
| G212 Design Approval | Утверждена точная CIP version/hash | Не переводить в READY_FOR_STAGE_09 |

Каждый gate хранит критерии и версию, reviewer, timestamp, evidence, результат, исключения и причину отказа.

## 12. Definition of Done этапа 8 (171–212)

- Полный состав персонажей классифицирован по драматургической функции.
- Для каждого значимого персонажа есть Character ID и canonical definition.
- Внешность, лицо, волосы/шерсть, костюм, обувь, аксессуары и палитра разработаны.
- Character Concept Art, Turnaround и Model Sheet согласованы.
- Expression, Pose, Gesture и Mouth Shape Sheets проверены.
- Lineup и Relationship Map согласованы с ансамблем и Story Bible.
- Character Identity Package содержит immutable features, допустимые вариации и технические ограничения.
- Multi-angle, proportion, expressiveness и animation feasibility tests пройдены.
- Референсы имеют provenance/rights status.
- Уполномоченный owner утвердил точную версию каждого CIP.
- Открытые вопросы и условия approval имеют owners; блокеры не скрыты.

**Документ задаёт процесс и критерии; он не означает, что персонажи фактически нарисованы, смоделированы, зариггованы или утверждены.**

## 13. Передача в этап 9 — окружение, локации и реквизит

Передать:
- approved Character Identity Packages и hashes;
- Character Lineup и Relationship Map;
- scale/proportion charts;
- motion/rig constraints;
- Shot List и character/prop/environment interaction maps;
- approved Visual Direction Bible;
- reference provenance/rights manifest;
- known limitations, variants и approval conditions.

Этап 9 разрабатывает пространства и предметы с учётом масштаба, взаимодействий и continuity персонажей.

---
