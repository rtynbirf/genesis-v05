# CA-019 — Character Rigging & Performance Intelligence

**Дата:** 2026-12-17  
**Статус:** PROPOSED — исследовательское досье; не утверждённый производственный цикл.  
**Область:** character rig architecture, deformation systems, animator-facing controls, body mechanics, pose-space correction, secondary motion, performance assembly, rig validation and character-specific animation constraints.

## 1. Исследовательский вопрос

Как создать устойчивую, удобную для аниматора и машинно-проверяемую систему исполнения персонажа, которая преобразует утверждённое движение в выразительную, технически корректную и соответствующую Character Identity Package анимацию?

Главная задача этого досье — не повторять MO-013 и FE-014, а определить недостающий уровень между постановкой движения и конкретным исполнением на риге: rig contract, deformation, control design, body mechanics refinement, secondary motion и validation.

## 2. Критически важное разграничение с существующими направлениями

В репозитории обнаружены и прочитаны:
- MO-013 — Motion Intelligence & Character Animation;
- FE-014 — Facial Animation & Emotional Intelligence;
- README AAPS и DECISIONS.md.

Следовательно, CA-019 не должен становиться вторым общим Motion Engine.

| Область | Владелец ответственности | Что CA-019 делает |
|---|---|---|
| Намерение действия, ключевые позы, траектория, тайминг и общая motion постановка | MO-013 | Принимает Motion Blueprint и проверяет, что rig способен его исполнить |
| Перенос движения между скелетами/морфологиями как motion задача | MO-013 | Предоставляет rig mapping, ограничения и диагностику деформации целевого персонажа |
| Лицевые эмоции, речь, visemes, взгляд и facial performance | FE-014 | Предоставляет facial rig interface и корректные точки подключения; не проектирует эмоциональное исполнение |
| Кто такой персонаж, неизменные черты и разрешённые вариации | I74 | Проверяет ограничения идентичности и критические формы |
| Визуальный стиль персонажа | I75 | Проверяет стилистические ограничения рига и деформации |
| Производство изображения | C16 | Получает валидированную сцену/анимацию как downstream input |
| Визуальная документация и continuity | C17 | Получает утверждённые reference poses, rig profile и continuity evidence при необходимости |

**Граница:** MO-013 отвечает за постановку и качество движения; CA-019 — за исполнимость на риге, качество деформации и производственную надёжность character performance; FE-014 — за лицевое исполнение. Пересечение допускается на интерфейсах, не на владении одним и тем же артефактом.

## 3. Проверенные мировые практики

### 3.1 Blender — rigging как интерфейс аниматора

Blender описывает rigging через armatures, constraints, object modifiers, shape keys и drivers. Риг определяет интерфейс управления персонажем: аниматор работает с понятными контроллерами, а сложные механизмы остаются внутри.

**Вывод:** риг — не просто иерархия костей. Это версионируемый пользовательский интерфейс, система ограничений и слой деформации. Нужно оценивать не только техническую корректность, но и удобство, предсказуемость и скорость работы.

Источники:
- https://docs.blender.org/manual/en/4.5/animation/introduction.html
- https://docs.blender.org/manual/en/4.5/animation/constraints/tracking/ik_solver.html

### 3.2 Inverse Kinematics и ограничения

IK позволяет управлять конечной точкой цепи, решая положение промежуточных костей. Blender документирует IK constraints, pole targets, chain length, iterations и ограничения solver. Важно, что IK влияет на несколько костей и имеет особое поведение в порядке вычисления constraints.

**Вывод:** AAPS должна учитывать solver order, pole stability, reach limits и конфликтующие ограничения. Нельзя считать, что наличие IK гарантирует правильный контакт или естественную позу.

Источник:
- https://docs.blender.org/manual/en/4.5/animation/constraints/tracking/ik_solver.html

### 3.3 Corrective deformation и shape keys

Blender показывает использование corrective shape keys, связанных с определёнными позами, чтобы исправлять деформации в суставах, которые не удаётся удовлетворительно решить только skin weights.

**Вывод:** deformation QA должен тестировать экстремальные и типовые позы. Нужен набор pose-space corrective shapes либо эквивалентный механизм в выбранном DCC.

Источник:
- https://docs.blender.org/manual/en/4.5/animation/drivers/workflow_examples.html

### 3.4 Autodesk HumanIK — retargeting и animation layers

HumanIK — full-body IK solver и retargeter. Для переноса анимации требуются определённые skeleton definitions; инструменты позволяют работать с персонажами разных пропорций и скелетных структур. Retargeting может оставаться неразрушающим через animation layers, а результат при необходимости bake-ится на skeleton или control rig.

**Вывод:** mapping и retarget profile должны быть отдельными версиями; исходный motion не следует разрушительно переписывать при адаптации под персонажа.

Источники:
- https://help.autodesk.com/cloudhelp/2026/ENU/Maya-CharacterAnimation/files/GUID-EDBDA3DB-4715-40EF-9ADF-412F78BFF98E.htm
- https://help.autodesk.com/cloudhelp/2023/ENU/Maya-CharacterAnimation/files/GUID-B2E9F8B9-F188-4E27-8820-BB0C8541701F.html
- https://help.autodesk.com/cloudhelp/2026/ENU/Maya-CharacterAnimation/files/GUID-73463B4A-7B88-43F5-BA41-7908FD38E58A.htm

### 3.5 Unreal Engine IK Rig и IK Retargeter

Unreal Engine описывает retargeting через цепочки костей, которые могут различаться по количеству и именам костей. IK Retargeter позволяет настраивать перенос и поддерживать точные контакты рук и ног посредством IK. Дополнительно доступны override sets и переменные для адаптации конфигурации.

**Вывод:** универсальный mapping должен опираться на семантические цепи и функциональные роли, а не только на совпадение имён костей.

Источники:
- https://dev.epicgames.com/documentation/en-us/unreal-engine/ik-rig-animation-retargeting-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/retargeting-bipeds-with-ik-rig-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/rigging-with-control-rig-in-unreal-engine

### 3.6 OpenUSD UsdSkel — обмен skeletal data

UsdSkel определяет переносимые структуры Skeleton, SkelAnimation, Binding API, joint influences и blend shapes. Документация также подчёркивает границу: UsdSkel предназначен для представления и обмена skeletal/skinning data, но не является универсальной системой rigging execution behaviors.

**Вывод:** AAPS может использовать USD/UsdSkel как interchange contract для скелетов и анимации, но не должна предполагать, что control rig, solver logic и animator UI автоматически переносятся вместе с ним.

Источник:
- https://openusd.org/release/api/_usd_skel__intro.html

## 4. Предлагаемый артефакт: Character Rig Profile (CRP)

CRP — версионируемый контракт рига конкретного персонажа.

### 4.1 Identity и версия
- character_id — неизменяемая ссылка на I74;
- rig_id, rig_version, compatibility_version;
- style_identity_ref — ссылка на I75;
- mesh/geometry asset refs и hashes;
- source DCC, version, plugins;
- rig authoring status и approval state.

### 4.2 Skeleton contract
- joint hierarchy и stable joint IDs;
- semantic chains: root, spine, neck, head, arms, legs, hands, feet, tail/wings/other appendages;
- rest pose и bind pose;
- joint orientation, axis conventions и units;
- local/world/skeleton coordinate conventions;
- joint limits и preferred axes;
- root motion policy.

### 4.3 Control interface
- animator controls и semantic names;
- IK/FK modes и switching policy;
- pole vectors/targets;
- space switching;
- constraints и solver order;
- control shapes и animator-facing organization;
- supported motion features;
- unsupported operations и warnings.

### 4.4 Deformation
- skinning method и weights version;
- corrective shapes и pose-space rules;
- twist/volume preservation strategy;
- deformation test poses;
- mesh topology dependencies;
- known deformation limitations.

### 4.5 Secondary motion
- appendage definitions;
- follow-through/overlap controls;
- spring/dynamic simulation parameters;
- damping, limits and collision rules;
- deterministic seed/cache policy;
- stylization overrides and approved exaggeration ranges.

### 4.6 Validation
- rig health report;
- test pose suite;
- deformation heatmap/diagnostics;
- contact/constraint test results;
- retarget compatibility matrix;
- animator usability notes;
- identity/style checks;
- version provenance and human approval.

## 5. Предлагаемый производственный процесс

1. **Character Rig Intent** — определить задачи персонажа, диапазон действий, крупность планов и требования к производству.
2. **Identity & Style Constraints** — получить ограничения I74/I75.
3. **Skeleton & Semantic Mapping** — определить функциональные цепочки и координатные соглашения.
4. **Control Rig Design** — построить удобный интерфейс аниматора.
5. **IK/FK & Space Setup** — настроить solver, переключения и ограничения.
6. **Skinning & Deformation** — связать геометрию со скелетом.
7. **Corrective Deformation** — исправить проблемные позы и крайние диапазоны.
8. **Secondary Motion Setup** — определить управляемые вторичные движения.
9. **Rig Validation** — выполнить автоматизированный набор тестовых поз и движений.
10. **Motion Contract Integration** — проверить, что CRP может исполнить требования MO-013.
11. **Facial Rig Interface Integration** — предоставить FE-014 точки подключения без присвоения владения facial performance.
12. **Human Approval & Version Lock** — утвердить профиль рига и зафиксировать версию.

## 6. Body Mechanics — критерии исполнения

Риг должен позволять исполнить, а валидатор — диагностировать:
- перенос веса и баланс;
- anticipation и recovery;
- contact, recoil и release;
- arcs и читаемость силуэта;
- overlap и follow-through;
- squash/stretch в утверждённых пределах;
- асимметрию позы;
- ограничения суставов;
- устойчивость контакта стоп/кистей;
- взаимодействие с предметами;
- выразительные позы и крайние диапазоны.

Это критерии проверки исполнения, а не автоматическое предписание аниматору. Система не должна «исправлять» художественно намеренную стилизацию как физическую ошибку.

## 7. Secondary Motion Intelligence

Вторичное движение добавляет запаздывание, инерцию и реакцию дополнительных частей тела, одежды, волос, ушей, хвостов и аксессуаров.

Для каждого компонента определить:
- primary motion driver;
- attachment/parent relationship;
- mass/stiffness/damping или художественные аналоги;
- amplitude limits;
- collision policy;
- temporal lag;
- interaction rules;
- deterministic cache;
- approved stylization envelope.

Разделять:
1. keyframed secondary motion;
2. procedural/deterministic secondary motion;
3. physical simulation;
4. generative motion suggestions.

Автоматический solver не должен менять силуэт или характер персонажа за пределами Allowed Variations I74/I75.

## 8. Retargeting contract и compatibility

Retargeting должен иметь явный профиль:
- source rig ID/version;
- target rig ID/version;
- semantic chain mapping;
- source/target rest pose;
- scale and proportion adaptation;
- root motion mapping;
- IK end-effector policy;
- contact preservation rules;
- excluded or specially handled joints;
- retarget overrides;
- known limitations;
- preview and approval evidence.

Совпадение костей по имени не является достаточным условием совместимости. Результат должен проверяться по ключевым позам, контакту, силуэту, диапазону суставов и визуальной читаемости.

## 9. Rig Intelligence и автоматическая диагностика

Автоматические проверки:
- missing bones, broken hierarchy и duplicate IDs;
- invalid rest/bind transforms;
- unexpected scale, non-uniform transforms;
- unweighted/incorrectly weighted vertices;
- constraint cycles или invalid targets;
- IK pole flips и solver instability;
- deformation intersections;
- extreme pose volume loss;
- unsupported controls/features;
- broken drivers and missing dependencies;
- retarget chain coverage;
- unexpected changes in identity-critical silhouette.

Результаты должны быть локализованы: конкретный joint, chain, pose, frame, mesh region или control. Один общий rig score недостаточен.

## 10. Независимые контуры QA

### Технический
- корректная иерархия;
- валидные bind/rest poses;
- отсутствие неразрешённых ссылок;
- работа IK/FK и space switching;
- стабильность solver;
- корректная деформация тестовых поз;
- воспроизводимость procedural/simulation caches;
- валидные версии зависимостей.

### Художественный
- читаемость силуэта;
- выразительность ключевых поз;
- сохранение пропорций и узнаваемых форм;
- характерная походка/жесты в пределах Motion Blueprint;
- соответствие Style Identity;
- отсутствие нежелательных деформаций;
- удобство аниматора и предсказуемость контролов.

Критические identity/deformation failures блокируют выпуск независимо от среднего результата.

## 11. Предлагаемые архитектурные законы — PROPOSED

- CA-L01: Character Rig Profile Is a Versioned Contract.
- CA-L02: Character Identity Is Referenced, Never Re-authored by Rig.
- CA-L03: Semantic Joint Mapping Before Retargeting.
- CA-L04: Animator Controls Are a First-Class Interface.
- CA-L05: Rig Constraints and Solver Order Must Be Declared.
- CA-L06: Deformation Must Be Tested Across Approved Pose Ranges.
- CA-L07: Corrective Deformation Is Versioned and Traceable.
- CA-L08: Secondary Motion Must Have Bounded Stylization.
- CA-L09: Retargeting Is Non-Destructive Until Approved.
- CA-L10: Rig Interchange Does Not Imply Control-Rig Interchange.
- CA-L11: Technical and Artistic Rig QA Are Independent.
- CA-L12: Rig Changes Require Compatibility and Regression Tests.
- CA-L13: Identity-Critical Deformation Failures Block Approval.
- CA-L14: Every Approved Rig Version Has Reproducible Dependencies.

Все пункты — предложения, не утверждённые законы архитектуры.

## 12. Предлагаемые интерфейсы между направлениями

| Producer | Contract | Consumer |
|---|---|---|
| I74 | Character Identity Package | CA-019 |
| I75 | Style Identity Package | CA-019 |
| MO-013 | Motion Blueprint | CA-019 |
| CA-019 | Character Rig Profile + Rig Validation Report | MO-013, C16 |
| CA-019 | Facial Rig Interface | FE-014 |
| FE-014 | Facial Performance Blueprint | соответствующий facial execution adapter |
| CA-019 | Approved Rig/Deformation Evidence | C17, если требуется continuity documentation |

Важно: CA-019 не становится владельцем Motion Blueprint или Facial Performance Blueprint.

## 13. Протокол испытаний

Пилот — один стилизованный персонаж и один утверждённый rig profile.

Набор действий:
1. нейтральная поза и поворот корпуса;
2. ходьба с переносом веса;
3. остановка и разворот;
4. прыжок и приземление;
5. приседание и подъём предмета;
6. взаимодействие двумя руками;
7. движение с заметным overlap ушей/волос/хвоста, если такие элементы есть;
8. крайние позы плеч, локтей, коленей и запястий;
9. retarget на второго персонажа с отличающимися пропорциями;
10. изменение rig version и regression suite.

Для каждого теста фиксировать:
- CRP version;
- Motion Blueprint version;
- I74/I75 package versions;
- DCC/solver/plugin versions;
- test poses и expected constraints;
- deformation/contact diagnostics;
- visual review;
- runtime and authoring effort;
- reproducibility.

Сравнить ручной baseline с автоматизированной проверкой и адаптацией.

## 14. Ограничения и риски

- Универсальный риг может быть хуже нескольких специализированных ригов.
- Автоматический weight painting требует тщательной проверки суставов и крайних поз.
- IK solver может давать flips и неожиданные решения при конфликтующих ограничениях.
- Retargeting сохраняет не все художественные особенности исходной анимации.
- Secondary motion может разрушать силуэт и визуальную идентичность.
- USD переносит skeletal/skinning data, но не гарантирует перенос всей логики control rig.
- Сложный риг повышает стоимость поддержки, обучения и рендеринга.
- Не все персонажи требуют реалистичной анатомии или физической симуляции.
- Для детской стилизованной анимации читаемость и характер часто важнее физической точности.

## 15. Решение исследования

**Рекомендация:** сохранить MO-013 как владельца общего Motion Blueprint и motion постановки; FE-014 — как владельца лицевого исполнения; CA-019 исследовать как специализированный Rig & Deformation Intelligence layer.

Первый практический эксперимент — один персонаж, один простой control rig, 10–15 контрольных поз, тесты деформации и контактов, затем один retarget на персонажа с другими пропорциями.

**Не утверждено:** производственный ID цикла, окончательные границы ответственности, конкретный DCC, rig interchange format, автоматическое создание ригов и любые архитектурные законы.

## 16. Источники

1. Blender 4.5 — Animation and Rigging overview: https://docs.blender.org/manual/en/4.5/animation/introduction.html
2. Blender 4.5 — Inverse Kinematics Constraint: https://docs.blender.org/manual/en/4.5/animation/constraints/tracking/ik_solver.html
3. Blender 4.5 — Corrective Shape Keys via Drivers: https://docs.blender.org/manual/en/4.5/animation/drivers/workflow_examples.html
4. Autodesk HumanIK 2026: https://help.autodesk.com/cloudhelp/2026/ENU/Maya-CharacterAnimation/files/GUID-EDBDA3DB-4715-40EF-9ADF-412F78BFF98E.htm
5. Autodesk HumanIK retargeting: https://help.autodesk.com/cloudhelp/2023/ENU/Maya-CharacterAnimation/files/GUID-B2E9F8B9-F188-4E27-8820-BB0C8541701F.htm
6. Autodesk bake retargeted animation: https://help.autodesk.com/cloudhelp/2026/ENU/Maya-CharacterAnimation/files/GUID-73463B4A-7B88-43F5-BA41-7908FD38E58A.htm
7. Unreal Engine 5.9 IK Rig Retargeting: https://dev.epicgames.com/documentation/en-us/unreal-engine/ik-rig-animation-retargeting-in-unreal-engine
8. Unreal Engine 5.9 Retargeting Bipeds: https://dev.epicgames.com/documentation/en-us/unreal-engine/retargeting-bipeds-with-ik-rig-in-unreal-engine
9. Unreal Engine 5.9 Control Rig: https://dev.epicgames.com/documentation/en-us/unreal-engine/rigging-with-control-rig-in-unreal-engine
10. OpenUSD UsdSkel Introduction: https://openusd.org/release/api/_usd_skel__intro.html

**Доказательная оговорка:** документация описывает возможности конкретных инструментов, но не доказывает, что один инструмент является лучшим для всех производств. Все интеграции требуют проверки версий, лицензий, совместимости, производительности и качества на реальных персонажах.
