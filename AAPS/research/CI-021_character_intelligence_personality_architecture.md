# CI-021 — Character Intelligence & Personality Architecture

**Дата:** 2026-12-17  
**Статус:** PROPOSED — исследовательское досье; не утверждённый производственный цикл.  
**Область:** устойчивое внутреннее устройство персонажа, ценности и убеждения, мотивация, развитие характера, отношения, память о событиях, решения и долгосрочная continuity.

## 1. Исследовательский вопрос

Как моделировать персонажа как развивающуюся личность, чтобы он оставался узнаваемым, принимал мотивированные решения, помнил значимые события, менял взгляды под воздействием истории и не превращался ни в статичный набор черт, ни в непоследовательный генератор случайных реакций?

**Основной тезис:** постоянство личности не означает неизменность поведения. Узнаваемость возникает из устойчивого внутреннего ядра, а развитие — из накопленного опыта, конфликтов, отношений и осознанных выборов.

## 2. Главные выводы мировых практик и исследований

### 2.1 Pixar — внешнее и внутреннее устройство персонажа

Материал Pixar Storytelling на Khan Academy разделяет внешние характеристики (дизайн, внешность) и внутренние (эмоции, убеждения, желания); желания и препятствия запускают путешествие персонажа.

**Вывод AAPS:** визуальный образ, внутренние мотивы и наблюдаемое поведение должны быть связаны, но не смешаны в одном описательном поле. Персонаж не исчерпывается внешностью или списком прилагательных.

Источник: https://www.khanacademy.org/computing/pixar/storytelling/character/v/character-1

### 2.2 Cambridge University Press — персонаж и сюжет взаимно формируют друг друга

В главе о Character из *The Book You Need to Read to Write the Book You Want to Write* (Burton & Poster, 2022) подчёркивается, что характер раскрывается постепенно через желания и поступки. Правдоподобный персонаж может быть противоречивым и изменчивым; чрезмерное планирование способно лишить его способности удивлять.

**Вывод AAPS:** Character Model должен задавать границы и внутренние закономерности, но не предписывать каждую будущую реакцию. Нужны мотивированные исключения и пространство для открытия характера в ходе повествования.

Источник: https://doi.org/10.1017/9781009072571.004

### 2.3 FictionRAG (2026) — раздельная память и динамическое состояние

Исследование FictionRAG описывает stateful framework для долгих нарративов. Авторы разделяют фактические события, persona traits и worldview rules, отслеживают состояние повествования и используют метакогнитивный цикл для поиска доказательств при обнаружении противоречий.

**Вывод AAPS:** не сваливать всю историю в один текстовый профиль. Память должна различать: что произошло; что персонаж считает правдой; что он узнал; что изменилось в отношениях; какие убеждения остались неизменными. Заявленные результаты относятся к конкретному benchmark и не доказывают универсальное превосходство для анимационного производства.

Источник: https://doi.org/10.3390/a19050383

### 2.4 Interactive character research — согласованность сигналов

Исследование о consistency of personality in interactive characters обнаруживает значение согласованности вербальных и невербальных сигналов для того, как зрители распознают личность интерактивного персонажа.

**Вывод AAPS:** голос, слова, жесты, поза, реакция, привычки и решения должны быть согласованы с характером и текущим состоянием. Отдельно проверять мультимодальную согласованность, а не только текстовый профиль.

Источник: https://www.sciencedirect.com/science/article/pii/S1071581900903689

### 2.5 Affective agents и социальные модели

Исследования authoring affective agents описывают цели персонажей, эпизодический опыт и эмоциональные карты как элементы, помогающие моделировать реакции и социальные отношения. Работы по Theory of Mind в интерактивных нарративах рассматривают модели убеждений и ожиданий других персонажей.

**Вывод AAPS:** отношения должны содержать не только метку «друг/враг», но и историю взаимодействий, ожидания, доверие, обязательства, конфликты и неопределённость восприятия. Персонаж может ошибаться в отношении другого — это часть драматургии.

Источники:
- https://www.tandfonline.com/doi/full/10.1080/08839514.2014.923176
- https://onlinelibrary.wiley.com/doi/10.1155/2014/386928

### 2.6 Character arcs и внутренний конфликт

Материалы о Pixar storytelling подчёркивают важность желаний, препятствий, внутреннего конфликта и изменения персонажа в процессе истории.

**Вывод AAPS:** Character Arc не должен быть обязательной прямой линией «плохой → хороший». Возможны укрепление убеждения, частичное изменение, отказ меняться, трагическая деградация, восстановление, ложное изменение или осознанное сохранение ценности.

Источник: https://www.awn.com/animationworld/secret-pixar-storytelling

## 3. Граница с существующими направлениями

В репозитории прочитаны README AAPS, DECISIONS.md, ACT-020 и CA-019. Изучены исследовательские материалы CI-021 и источники по характеру и долгосрочной памяти. До окончательного проектирования необходимо сверить полный Master Cycle Registry и полные спецификации I74/I75.

| Направление | Предлагаемый владелец ответственности |
|---|---|
| Кто персонаж на уровне визуальной/идентификационной истины, неизменные признаки и разрешённые вариации | I74 |
| Каков визуальный стиль | I75 |
| Драматургическое намерение конкретного действия/сцены и актёрская постановка | ACT-020 |
| Устойчивое внутреннее устройство, мотивы, ценности, отношения, история опыта и развитие личности | CI-021 — кандидат |
| Motion Blueprint, позы, траектории и тайминг | MO-013 |
| Rig, IK/FK, деформация и исполнение на скелете | CA-019 |
| Facial performance | FE-014 |
| События истории, причинность и мир | соответствующие Story/World Model циклы после сверки реестра |
| Сценовая continuity и документация | C14/C17 в пределах утверждённых контрактов |

**Ключевая граница:** CI-021 хранит и развивает внутреннюю модель персонажа; ACT-020 использует её для конкретной драматургической задачи. CI-021 не подменяет режиссуру сцены, актёрскую постановку, визуальную идентичность или генерацию движения.

## 4. Предлагаемый артефакт: Character Intelligence Profile (CIP)

CIP — версионируемая модель внутренней личности и развития персонажа.

### 4.1 Identity anchors
- character_id — ссылка на неизменяемый ID I74;
- identity_package_ref и style_package_ref;
- immutable_identity_facts;
- core_personality_anchors;
- allowed_development_dimensions;
- prohibited_or_unapproved_changes;
- provenance и human approval.

### 4.2 Personality tendencies
- temperament tendencies;
- social orientation;
- habitual coping strategies;
- curiosity / caution / risk tolerance;
- communication tendencies;
- humor and play patterns;
- preferred problem-solving approaches;
- strengths, limitations and blind spots.

Не использовать один числовой профиль как полное описание личности. Психометрические модели могут быть исследовательскими координатами, но не заменяют авторское описание персонажа и культурно/сюжетный контекст.

### 4.3 Values, beliefs and worldview
- core values;
- priorities and value conflicts;
- beliefs about self, others and world;
- knowledge claims with evidence/provenance;
- misconceptions and false beliefs;
- confidence/uncertainty;
- rules the character follows;
- circumstances that could revise a belief.

Разделять факты мира, убеждения персонажа и мнение автора. Персонаж может ошибаться; ошибочное убеждение не должно автоматически становиться фактом мира.

### 4.4 Motivation architecture
- needs, wants and long-term aspirations;
- short-term goals;
- fears and avoidance patterns;
- stakes;
- unresolved needs;
- competing motives;
- commitment strength;
- current active goals;
- goal completion, abandonment or transformation conditions.

### 4.5 Relationship model
Для каждой связи:
- subject_character_id и target_character_id;
- relationship type and context;
- shared history event refs;
- trust / familiarity / affection / rivalry as qualitative dimensions;
- expectations and perceived obligations;
- unresolved conflict;
- asymmetric knowledge;
- uncertainty and source of belief;
- relationship changes with cause and timestamp/story position.

Не выводить отношения только из одного диалога или одного жеста. Нужны история и контекст.

### 4.6 Episodic and semantic memory
- event_id, timeline position, participants and location;
- observed event vs reported event vs inferred event;
- character's interpretation;
- emotional significance (qualitative, not universal numeric truth);
- confidence and source;
- consequences and commitments;
- recall triggers;
- contradictions and later reinterpretations;
- memory retention policy for story continuity.

Память персонажа не равна полной памяти зрителя или автора. У персонажа ограниченная перспектива и возможны ошибки.

### 4.7 Character arc state
- initial state;
- pressure events;
- turning points;
- decisions and sacrifices;
- belief/value shifts;
- relationship shifts;
- skills/understanding acquired;
- regressions and relapses;
- current state;
- unresolved arc questions;
- final or intentionally open state.

## 5. Четыре временных слоя личности

Предлагаемая модель разделяет состояние по скорости изменения.

| Слой | Содержимое | Скорость изменения |
|---|---|---|
| Identity Core | ID, неизменные признаки, базовые границы идентичности | Только контролируемая версия |
| Personality & Values | Устойчивые склонности, ценности, мировоззрение | Медленная, сюжетно мотивированная |
| Episodic Memory & Relationships | События, опыт, обещания, конфликты и отношения | Пополнение по мере истории |
| Current Character State | Текущие цели, внимание, эмоциональная ситуация, активные решения | Быстрая, сцена/момент |

Слои должны иметь разные правила обновления. Событие не должно автоматически менять Identity Core; единичная эмоция не должна переписывать Personality; забытое или неизвестное событие не может использоваться как достоверное воспоминание персонажа.

## 6. Предлагаемый цикл обновления характера

1. **Event Ingestion** — получить утверждённое событие истории.
2. **Perspective Filter** — определить, что персонаж реально видел, слышал или узнал.
3. **Interpretation** — зафиксировать, как персонаж понял событие; отделить факт от интерпретации.
4. **Memory Encoding** — создать эпизод с источником, временем, участниками и уверенностью.
5. **Motivation Update** — проверить, меняются ли цели, ставки или обязательства.
6. **Relationship Update** — обновить конкретные связи с причинным объяснением.
7. **Belief/Value Conflict Check** — определить, возникло ли противоречие или повод для изменения убеждений.
8. **Arc Evaluation** — проверить, является ли изменение значимым для долгосрочной дуги.
9. **Identity Guard** — проверить, не затронуты ли неизменные характеристики без утверждённого основания.
10. **Human/Story Approval** — для значимых поворотных точек получить авторское/режиссёрское подтверждение.
11. **Versioned State Commit** — записать новое состояние, сохранив предыдущую версию и причину изменения.
12. **Downstream Invalidation** — уведомить ACT-020, MO-013, FE-014 и continuity-системы о затронутых сценах.

Не каждое событие обязано менять личность. Большинство событий просто добавляют опыт; некоторые меняют текущую цель; немногие меняют ценности или мировоззрение.

## 7. Character Decision Intelligence

Предлагаемая логика принятия решений:

**Контекст → Восприятие → Воспоминания → Интерпретация → Активные мотивы → Конфликт ценностей → Выбор → Действие → Последствие → Обновление опыта.**

Для каждого важного решения сохранять:
- доступные персонажу факты;
- недоступные ему факты;
- убеждения и ошибочные предположения;
- конкурирующие цели;
- ожидаемые последствия;
- выбранную стратегию;
- отвергнутые альтернативы (если это полезно для драматургии);
- причинное объяснение;
- последствие для будущих сцен.

Это не означает, что каждая сцена должна содержать длинный внутренний монолог. Подробный след нужен для авторского контроля, а не обязательно для отображения зрителю.

## 8. Character Development Intelligence

Возможные формы дуги:
- transformation — устойчивое изменение;
- growth — развитие способности/понимания;
- disillusionment — отказ от прежнего убеждения;
- positive or negative change;
- flat arc — герой сохраняет ценность и меняет окружающих;
- tragic arc — разрушительное следствие выбора;
- recovery — восстановление после ошибки;
- relapse — временный возврат к старой стратегии;
- ambiguous/open arc — изменение намеренно не завершено.

Система не должна требовать, чтобы каждый персонаж менялся в каждой серии. Устойчивость тоже может быть драматургически значимым выбором.

## 9. Long-Term Memory & Continuity

Предлагается разделить память на:
- **Canonical Story Facts:** утверждённые факты истории;
- **Character-Known Facts:** что персонаж действительно знает;
- **Episodic Memories:** пережитые/вспомненные события;
- **Interpretations & Beliefs:** субъективные выводы;
- **Commitments:** обещания, долги, намерения;
- **Relationship State:** состояние отношений;
- **Arc State:** долгосрочные изменения.

При поиске памяти использовать точные ссылки на события и временные позиции. Сводка без provenance недостаточна для критических сюжетных решений. Если сведения конфликтуют, система должна показать конфликт, а не незаметно усреднить его.

## 10. Независимые контуры QA

### 10.1 Identity Continuity
- immutable identity anchors сохранены;
- изменения имеют версию и основание;
- нет непреднамеренного смешения с визуальным стилем.

### 10.2 Personality Coherence
- решения объяснимы мотивами и контекстом;
- поведение не сводится к одной черте;
- исключения имеют сюжетную причину;
- разные персонажи не получают одинаковую личность.

### 10.3 Memory Integrity
- событие отделено от интерпретации;
- персонаж не знает того, чего не мог узнать;
- временной порядок не нарушен;
- воспоминание имеет источник и статус достоверности.

### 10.4 Relationship Continuity
- изменения отношений имеют причины;
- сохранены обещания и нерешённые конфликты;
- разные персонажи могут иметь разные представления об одной связи.

### 10.5 Arc Integrity
- изменения не происходят без давления/выбора/последствия;
- развитие не форсируется искусственно;
- возврат к старому поведению допустим, если мотивирован;
- финальное состояние соответствует утверждённому замыслу.

### 10.6 Multimodal Consistency
- слова, голос, жест, мимика и действия не противоречат CIP без намеренного драматургического основания;
- ACT-020 получает актуальный state snapshot;
- MO-013 и FE-014 получают свои конкретные исполнительские задачи, а не весь профиль без фильтрации.

## 11. Предлагаемые архитектурные законы — PROPOSED

- CI-L01: Identity Core Is Not Ordinary Mutable Memory.
- CI-L02: Character Knowledge Is Separate from Canonical World Facts.
- CI-L03: Events, Interpretations and Beliefs Must Be Distinguishable.
- CI-L04: Personality Is a Structured Set of Tendencies, Not a Single Score.
- CI-L05: Behavior May Vary While Character Remains Recognizable.
- CI-L06: Meaningful Character Change Requires Causal Provenance.
- CI-L07: Relationship State Is Pair-Specific and History-Dependent.
- CI-L08: Memory Updates Must Preserve Source and Temporal Position.
- CI-L09: Character Decisions Must Respect Knowledge Boundaries.
- CI-L10: Arc Progression Allows Growth, Regression and Stasis.
- CI-L11: No Automatic Identity Rewrite from a Single Event.
- CI-L12: Major Value/Belief Changes Require Human Story Approval.
- CI-L13: Contradictory Memory Must Be Surfaced, Not Silently Merged.
- CI-L14: Character State Changes Trigger Downstream Impact Analysis.
- CI-L15: Personality, Memory, Relationship and Current State Have Separate Update Policies.

Все пункты — предложения, не утверждённые законы AAPS.

## 12. Протокол испытаний

Проверить одного главного персонажа и двух персонажей из его окружения на короткой истории из 8–12 сцен.

Тестовые ситуации:
1. персонаж узнаёт новый факт, который противоречит его убеждению;
2. персонаж получает ложную информацию;
3. персонаж даёт обещание и позже сталкивается с ценой его выполнения;
4. два персонажа по-разному запоминают одно событие;
5. персонаж ошибочно интерпретирует намерение друга;
6. персонаж возвращается к старой привычке под стрессом;
7. персонаж меняет стратегию, но сохраняет ценность;
8. персонаж отказывается меняться и несёт последствия;
9. персонаж узнаёт, что его прежняя интерпретация была неверной;
10. поздняя сцена проверяет, помнит ли персонаж важное событие, но не знает скрытых от него фактов.

Сравнить:
- статичный character sheet;
- character sheet + episodic memory;
- многослойный CIP с provenance и state updates.

Оценивать слепым авторским ревью: continuity, мотивационную ясность, индивидуальность, корректность знания, качество развития, стоимость подготовки и число исправлений. Автоматические оценки не считать доказательством зрительского понимания.

## 13. Метрики и критерии

Не объединять качество в один «personality score». Отдельно измерять:
- identity anchor preservation;
- motivation traceability;
- knowledge-boundary violations;
- memory retrieval precision;
- event/interpretation separation;
- relationship continuity;
- arc causality;
- character distinctiveness;
- multimodal signal consistency;
- revision impact coverage;
- author/director approval;
- production overhead.

Пороговые значения определять только после пилота и baseline. Не переносить численные результаты одной научной работы на собственное производство без репликации.

## 14. Риски и ограничения

- Чрезмерно жёсткая модель сделает персонажа предсказуемым и плоским.
- Слишком свободная генерация разрушит continuity.
- Психометрические шкалы не являются полной моделью личности.
- Культурный контекст меняет трактовку поведения, ценностей и отношений.
- Ошибочные воспоминания могут быть художественно нужны, но должны быть маркированы как субъективные.
- Система может спутать авторский факт и знание персонажа.
- Слишком сложная память повысит стоимость поддержки и риск противоречий.
- Не каждый персонаж нуждается в подробной биографии или дуге.
- Развитие не должно навязываться алгоритмом ради «динамики».
- Память персонажа должна обновляться только на основании утверждённых событий истории.

## 15. Предлагаемое решение

**Рекомендация:** исследовать CI-021 как Character State & Development Intelligence layer. Его уникальная ответственность — долговременная модель внутреннего устройства персонажа, мотивов, убеждений, отношений и накопленного опыта.

Основной артефакт — Character Intelligence Profile (CIP), с четырьмя временными слоями и раздельными политиками обновления.

ACT-020 использует актуальный срез CIP для постановки конкретного поведения; I74 остаётся владельцем identity constraints; сюжетные системы — владельцами канонических событий. Начать с малого пилота на трёх персонажах и 8–12 сценах.

**Не утверждено:** производственный ID, обязательность CIP для каждого персонажа, интеграции с Master Cycle Registry, новые архитектурные законы, конкретная модель памяти и автоматическое принятие решений без авторского контроля.

## 16. Источники

1. Pixar Storytelling / Khan Academy — Character Development: https://www.khanacademy.org/computing/pixar/storytelling/character/v/character-1
2. Sarah Burton & Jem Poster, Cambridge University Press (2022), *Character*: https://doi.org/10.1017/9781009072571.004
3. Deng et al. (2026), *FictionRAG: A Stateful Metacognitive Framework for High-Fidelity Long-Narrative Role-Playing*: https://doi.org/10.3390/a19050383
4. *Consistency of personality in interactive characters: verbal cues, non-verbal cues, and user characteristics*: https://www.sciencedirect.com/science/article/pii/S1071581900903689
5. *Authoring vs. Configuring Affective Agents for Interactive Storytelling*: https://www.tandfonline.com/doi/full/10.1080/08839514.2014.923176
6. *Encoding Theory of Mind in Character Design for Pedagogical Interactive Narrative*: https://onlinelibrary.wiley.com/doi/10.1155/2014/386928
7. *The Secret of Pixar Storytelling*, Animation World Network: https://www.awn.com/animationworld/secret-pixar-storytelling

**Доказательная оговорка:** FictionRAG — исследование long-form role-playing, а не доказанная производственная система для офлайн-анимации. Его memory lanes и regulatory loop рассматриваются как полезные архитектурные идеи, которые требуется адаптировать и испытать. Художественные выводы Pixar/Cambridge и экспериментальные результаты interactive-character studies имеют разные типы доказательности; они не объединяются в одну универсальную теорию личности.
