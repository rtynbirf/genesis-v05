# NAR-022 — Narrative Intelligence & Story Architecture

**Дата:** 2026-12-17  
**Статус:** PROPOSED — исследовательское досье; не утверждённый производственный цикл.  
**Область:** модель истории, причинность, структура сюжета, драматургические события, линии персонажей, управление информацией для зрителя, темп и повествовательная continuity.

## 1. Исследовательский вопрос

Как обеспечить целостность произведения на уровне всей истории, чтобы сцены не были набором красивых эпизодов, а формировали причинно связанную, эмоционально понятную и тематически осмысленную последовательность?

**Основной тезис:** AAPS должна хранить отдельно канонические события мира истории, причинную модель сюжета и порядок/способ раскрытия информации зрителю. Сценарий и раскадровка — важные представления этих моделей, но не единственный источник истины.

## 2. Выводы мировой практики и исследований

### 2.1 Pixar in a Box — Story Spine, beats и структура актов

Учебный курс Pixar/Khan Academy рассматривает Story Spine, major/minor beats, тему, три акта, желания, потребности, препятствия, ставки и character arc. Материал о beats подчёркивает, что beats фиксируют, ЧТО происходит, а не КАК это будет поставлено. В уроке о Story Spine также показано, как подчинённые сюжетные линии могут пересекаться с основной в выбранных точках.

**Вывод AAPS:** хранить драматургические события и beats отдельно от режиссёрской реализации и storyboard. Подсюжеты должны иметь собственную причинную логику, но их включение в основную линию должно быть мотивировано.

Источники:
- https://www.khanacademy.org/computing/pixar/storytelling
- https://www.khanacademy.org/computing/pixar/storytelling/story-structure/v/video1a-fine
- https://www.khanacademy.org/computing/pixar/storytelling/story-structure/a/activity-1-struc

### 2.2 Science Advances — эмпирическое исследование narrative arc

Boyd, Blackburn и Pennebaker (2020) анализировали около 40 000 традиционных повествований и около 20 000 нетрадиционных текстов. В традиционных повествованиях выявлены повторяющиеся процессы staging, plot progression и cognitive tension. Авторы не обнаружили свидетельства, что следование нормативной структуре само по себе связано с популярностью.

**Вывод AAPS:** структура — инструмент анализа и проектирования, а не универсальная формула успеха. Система должна помогать обнаруживать драматургическую динамику, но не принуждать каждую историю к одному шаблону.

Источник: https://pmc.ncbi.nlm.nih.gov/articles/PMC7413736/

### 2.3 Narrative analysis — персонажи, события, информация, причинность

Работа Cambridge по plot extraction описывает повествовательный поток через персонажей, события, информацию, причинность и структуру. Living Handbook of Narratology различает события истории и их расположение/подачу в повествовании.

**Вывод AAPS:** граф истории должен учитывать не только «что произошло», но и «кто знает об этом», «когда зритель узнаёт», «какая причина привела к событию» и «какой эффект оно вызывает».

Источники:
- https://www.cambridge.org/core/journals/natural-language-engineering/article/plot-extraction-and-the-visualization-of-narrative-flow/445A7A36F339A280AA1EA5A6612373A0
- https://www-archiv.fdm.uni-hamburg.de/lhn/node/115.html

### 2.4 STORYTELLER (Findings of ACL 2025) — структурное планирование

STORYTELLER предлагает представлять ключевые события в виде plot nodes и поддерживать взаимодействие между storyline и narrative entity knowledge graph. Авторы сообщают о результатах человеческой оценки на своём наборе задач; эти результаты нельзя автоматически переносить на анимационное производство.

**Вывод AAPS:** использовать явные сущности, действия и связи между событиями; сохранять редактируемую storyline и entity graph. Проверять качество на собственных историях.

Источник: https://aclanthology.org/2025.findings-acl.1071/

### 2.5 Knowledge-Graph-Guided Generative Storytelling (2025)

Работа исследует редактируемый knowledge graph в сочетании с генерацией LLM. В пользовательском исследовании участвовали 15 человек; улучшения были сосредоточены на action-oriented и structurally explicit narrative задачах, а не на интроспективных историях.

**Вывод AAPS:** граф знаний полезен для контроля персонажей, объектов, событий, состояний и причинных связей, но не заменяет авторское решение о подтексте, внутреннем переживании и художественной неоднозначности.

Источник: https://www.tandfonline.com/doi/full/10.1080/10447318.2025.2603634

### 2.6 ConStory-Bench (2026) — проверка длинной истории на противоречия

Исследование Microsoft Research предлагает benchmark ConStory-Bench и ConStory-Checker для проверки long-form narrative consistency. В описании работы выделяются фактические и временные противоречия, проблемы с чертами персонажей и правилами мира.

**Вывод AAPS:** необходимы проверка утверждений с provenance, временные ограничения и объяснимые issue reports. Проверяющий должен показывать, какие именно установленные сведения конфликтуют, а не просто выставлять общий consistency score.

Источник: https://www.microsoft.com/en-us/research/publication/lost-in-stories-consistency-bugs-in-long-story-generation-by-llms/

### 2.7 ConWriter (EMNLP Findings 2026) — stateful scene-by-scene generation

ConWriter предлагает инкрементальную генерацию длинной истории по сценам, используя статические требования, динамическую narrative memory, символьное рассуждение о состоянии и сигналы неопределённости для выбора участков проверки и локального исправления.

**Вывод AAPS:** проектировать переходы между сценами явно. После каждой утверждённой сцены обновлять состояние истории и проверять, что новая сцена не нарушила инварианты. Локальный ремонт предпочтительнее безусловной регенерации всей истории.

Источник: https://aclanthology.org/2026.findings-emnlp.359/

### 2.8 CANVAS (2026) — визуальная continuity между кадрами

CANVAS исследует continuity-aware agentic storyboarding: согласованность персонажей, постоянные опорные элементы окружения и планирование локаций для плавных переходов между кадрами.

**Вывод AAPS:** визуальная continuity должна получать утверждённую модель событий, локаций и персонажей, а затем проверять визуальные переходы. Это не заменяет Story Model и не является владельцем драматургической причинности.

Источник: https://www.cs.umd.edu/~jbg/docs/2026_emnlp_canvas.pdf

## 3. Три разные модели: Story, Plot, Narrative

### 3.1 Story World / Event Model — что произошло

Каноническая последовательность событий в мире произведения:
- персонажи, места, объекты и организации;
- события и действия;
- фактическое состояние мира до/после события;
- время и место события;
- участники и последствия;
- причинные предпосылки;
- источник и статус утверждения.

### 3.2 Plot / Causal Model — почему это произошло

Драматургические отношения:
- причинные связи;
- цель и препятствие;
- конфликт и ставки;
- выбор и последствия;
- поворотные точки;
- сюжетные линии и их пересечения;
- setup, foreshadowing и payoff;
- открытые вопросы и обещания зрителю.

### 3.3 Narrative / Discourse Model — как зритель узнаёт

Подача истории:
- порядок сцен и событий;
- фокализация / точка зрения;
- доступная зрителю информация;
- доступная персонажам информация;
- скрытая информация;
- reveal, delay, flashback и parallel action;
- темп раскрытия;
- драматическая ирония;
- звук, изображение и монтаж как средства повествования.

Эти модели связаны, но не взаимозаменяемы. Хронологический порядок событий может отличаться от порядка сцен без нарушения канонической истории.

## 4. Граница с существующей архитектурой

По README AAPS подтверждены исследовательские направления WM-012, MO-013, ED-016, CI-021 и ACT-020, а также существующий контекст C12/C13/C14/C16/C17. Полный Master Cycle Registry и полные спецификации всех циклов в этой проверке не были доступны, поэтому окончательное распределение ответственности требует отдельной сверки.

| Область | Предлагаемая граница |
|---|---|
| Канонические объекты, состояния мира, пространственно-временной контекст | WM-012 — уточнить контракт |
| Долгосрочная личность, память и развитие персонажа | CI-021 |
| Намерение и актёрская постановка в конкретной сцене | ACT-020 |
| История, причинность, plotlines и раскрытие информации | NAR-022 — кандидат |
| Композиция и визуальная задача кадра | C12 |
| Камера | C13 |
| Storyboard и animatic, временная/пространственная реализация сцен | C14 |
| Монтаж и ритм собранного материала | ED-016 |
| Визуальная continuity и документация | C17 — уточнить точный контракт |
| Визуальное производство | C16 |

**Правило:** NAR-022 не должен дублировать WM-012 как владельца мира, CI-021 как владельца внутреннего состояния персонажа, C14 как владельца storyboard/animatic или ED-016 как владельца монтажа. NAR-022 — возможный слой драматургической интеграции и контроля причинности/раскрытия.

## 5. Предлагаемые артефакты

### 5.1 Story World State (SWS)
- canonical entities and IDs;
- locations and world rules;
- canonical event facts;
- time model;
- object/character state snapshots;
- source/provenance;
- confidence and approval state.

Возможный владелец базовой модели — WM-012; NAR-022 использует её по контракту, не создавая вторую копию мира.

### 5.2 Narrative Event Graph (NEG)
Узлы:
- event;
- action;
- decision;
- revelation;
- state change;
- dramatic beat;
- consequence.

Связи:
- causes;
- enables;
- prevents;
- motivates;
- reveals;
- contradicts;
- precedes;
- pays_off;
- depends_on.

Каждая связь должна иметь evidence/provenance и тип связи. Простое временное следование не доказывает причинность.

### 5.3 Plotline Blueprint (PB)
Для каждой линии:
- plotline_id;
- protagonist/participants;
- dramatic question;
- objective and stakes;
- initiating event;
- escalating complications;
- turning points;
- climax;
- resolution or intentionally open state;
- links to other plotlines;
- required audience knowledge.

### 5.4 Narrative Sequence Map (NSM)
- scene order;
- event time vs presentation time;
- viewpoint/focalization;
- audience knowledge state;
- character knowledge boundaries;
- reveal/withhold schedule;
- parallel/intercut sequences;
- pacing intent;
- transition rationale.

### 5.5 Narrative Contract / Story Requirements
- premise and theme hypotheses;
- genre and audience expectations;
- approved story questions;
- must-happen / must-not-happen constraints;
- character and world invariants;
- ending constraints, if approved;
- open creative questions;
- version and approvals.

## 6. Предлагаемый процесс

1. **Story Intake** — получить premise, brief, world model, персонажей и аудиторию.
2. **Story Question Definition** — сформулировать центральный драматический вопрос и обещание зрителю.
3. **Event & Entity Extraction** — собрать сущности, события и состояния, не додумывая неподтверждённые факты.
4. **Causal Graph Construction** — определить причины, условия, выборы и последствия.
5. **Plotline Design** — сформировать основную и дополнительные сюжетные линии.
6. **Character Arc Integration** — связать события с мотивацией и изменениями CI-021.
7. **Theme & Meaning Review** — проверить, как решения и последствия воплощают тему, не сводя её к морализаторству.
8. **Narrative Order Design** — выбрать порядок сцен, точку зрения, reveals и withheld information.
9. **Beat & Sequence Handoff** — передать смысловые beats и ограничения в C14; C12/C13 получают только свои постановочные входы.
10. **Continuity & Contradiction Review** — проверить факты, время, знания персонажей, правила мира и причинные зависимости.
11. **Audience Comprehension Review** — проверить ясность ключевых причин и ставок на целевой аудитории.
12. **Revision Impact Analysis** — при изменении события определить затронутые сюжетные линии, сцены, персонажей, кадры и downstream artifacts.

## 7. Причинность и драматургическая логика

Для каждого ключевого события фиксировать:
- preconditions;
- initiating stimulus;
- responsible agent or natural cause;
- character knowledge at decision time;
- decision/action;
- resulting world state;
- intended dramatic consequence;
- downstream dependencies.

Проверки:
- «после этого» не означает «из-за этого»;
- у важного решения есть доступная персонажу причина;
- последствия не появляются без механизма;
- совпадения допустимы, но не маскируются под причинность;
- случайность может запускать событие, но дальнейшие решения должны быть понятны;
- причинная цепочка может быть вероятностной или многопричинной, а не только линейной.

## 8. Темп, напряжение и эмоциональная динамика

Не сводить темп к одному графику напряжения. Хранить раздельно:
- cognitive tension / uncertainty;
- emotional intensity;
- action intensity;
- information density;
- scene duration;
- pause and recovery opportunities;
- comedic rhythm;
- suspense and reveal timing.

Проверять контраст: постоянная максимальная интенсивность утомляет, а постоянная низкая интенсивность лишает историю движения. Паузы и восстановление могут быть содержательными событиями, а не пустым временем.

Для детской аудитории особенно важны ясность причин, эмоциональная безопасность, возможность осмыслить событие и отсутствие перегруза второстепенными линиями. Проверка должна учитывать совместный просмотр со взрослым, если это предполагаемый способ потребления.

## 9. Foreshadowing, setup и payoff

Для каждого значимого обещания зрителю:
- setup_id;
- first appearance;
- intended interpretation;
- payoff event;
- expected delay/window;
- visibility level;
- status: planted / reinforced / paid_off / intentionally_unresolved;
- evidence that payoff is fair.

Проверять:
- payoff имеет предшествующую подготовку;
- подготовка не раскрывает сюрприз слишком рано;
- важные элементы не забыты;
- ложные следы являются намеренными;
- unresolved threads помечены и имеют владельца/решение.

## 10. Независимые контуры QA

### 10.1 Canonical Fact QA
- нет конфликтующих фактов мира;
- каждое изменение состояния имеет событие-основание;
- источники и статусы утверждения сохранены.

### 10.2 Temporal QA
- порядок событий возможен;
- flashback и параллельный монтаж не смешивают время истории и время подачи;
- персонажи не реагируют на события, которые ещё не могли знать.

### 10.3 Causal QA
- ключевые повороты имеют причины;
- последствия следуют из действий/условий;
- обнаружены скачки причинности и deus ex machina без подготовки.

### 10.4 Plotline QA
- у линии есть драматический вопрос;
- линия развивается или намеренно удерживается;
- пересечения с главной линией мотивированы;
- открытые линии зарегистрированы.

### 10.5 Narrative Information QA
- зритель получает необходимую информацию вовремя;
- раскрытие не уничтожает задуманный suspense;
- точка зрения выдержана;
- зрительская и персонажная осведомлённость различаются корректно.

### 10.6 Theme & Arc QA
- тема проявляется через действия и последствия;
- персонажные изменения причинно мотивированы;
- система не навязывает одну моральную трактовку.

### 10.7 Production Handoff QA
- beats однозначно связаны с sequence/scene IDs;
- C14 получает смысловые и временные ограничения;
- C12/C13 получают свои отдельные контракты;
- изменения story model вызывают impact analysis, а не молчаливое обновление storyboard.

## 11. Предлагаемые архитектурные законы — PROPOSED

- NAR-L01: Story Facts, Plot Causality and Narrative Presentation Are Separate Models.
- NAR-L02: Temporal Order Does Not Automatically Imply Causation.
- NAR-L03: Every Major Event Has Provenance and Canonical Status.
- NAR-L04: Character Knowledge Is Bounded by Experience and Information Access.
- NAR-L05: Major Plot Turns Require Causal or Deliberately Coincidental Rationale.
- NAR-L06: Plotlines Have Explicit Dramatic Questions and Resolution States.
- NAR-L07: Narrative Order May Differ from Chronology Without Rewriting Canonical Events.
- NAR-L08: Setup/Payoff Relationships Must Be Traceable.
- NAR-L09: Story Structure Is a Tool, Not a Mandatory Formula.
- NAR-L10: Theme Is Expressed Through Choices and Consequences, Not Only Labels.
- NAR-L11: Scene-Level Generation Must Respect Global Story Constraints.
- NAR-L12: Story Revisions Trigger Cross-Artifact Impact Analysis.
- NAR-L13: Contradictions Must Be Surfaced with Evidence, Not Silently Reconciled.
- NAR-L14: Human Author/Director Approval Owns Canonical Story Decisions.
- NAR-L15: Audience Comprehension Is Validated, Not Assumed from Model Confidence.

Все пункты — предложения, не утверждённые законы AAPS.

## 12. Протокол испытаний

Создать короткую историю из 8–12 сцен с тремя персонажами и двумя сюжетными линиями. Проверить:
1. событие, причина которого скрыта от зрителя;
2. flashback, который меняет интерпретацию, но не канон;
3. персонаж получает ложную информацию;
4. причинная цепочка с двумя независимыми предпосылками;
5. subplot пересекается с основной линией;
6. setup получает payoff через несколько сцен;
7. одна линия намеренно остаётся открытой;
8. изменение одной ранней сцены требует пересмотра нескольких поздних;
9. персонаж не знает факт, известный зрителю;
10. новая сцена локально исправляется без перегенерации всей истории.

Сравнить:
- свободную последовательную генерацию;
- outline + scene-by-scene generation;
- event graph + plotline map + narrative order + stateful validation.

Оценивать экспертным и зрительским ревью: причинную ясность, continuity, драматургическую эффективность, эмоциональный ритм, понятность информации, число конфликтов и стоимость исправлений.

## 13. Метрики и критерии

Не объединять качество в один score. Измерять:
- canonical fact contradiction rate;
- temporal consistency;
- causal-link coverage for major events;
- unsupported causal inference rate;
- character knowledge violations;
- plotline progression/resolution coverage;
- setup/payoff traceability;
- narrative information clarity;
- revision impact coverage;
- scene repair locality;
- audience comprehension;
- author/director approval;
- production overhead.

Пороговые значения определять после пилота. Benchmark results из публикаций не переносить напрямую на AAPS.

## 14. Риски и ограничения

- Чрезмерно жёсткий граф может сделать историю механической.
- Граф не способен сам по себе оценить художественную ценность, подтекст или эмоциональную правду.
- Причинность иногда намеренно неоднозначна.
- Структурные шаблоны могут подавлять экспериментальные формы.
- Автоматический QA может путать намеренную загадку с ошибкой continuity.
- Knowledge graph может устаревать и дублировать WM-012.
- Избыточные агенты и проверки повышают задержки и стоимость.
- Детская аудитория неоднородна; понимание требует тестирования.
- Модель может оптимизировать метрики и производить предсказуемые клише.
- Канонические изменения и художественные решения должны оставаться под человеческим контролем.

## 15. Предлагаемое решение

**Рекомендация:** исследовать NAR-022 как Narrative Integration & Causal Validation layer, а не как ещё один универсальный генератор сценариев.

Его уникальная функция — поддерживать согласованную связь между каноническими событиями, причинной структурой сюжета, сюжетными линиями и порядком раскрытия информации зрителю.

Предлагаемые основные артефакты: Narrative Event Graph (NEG), Plotline Blueprint (PB) и Narrative Sequence Map (NSM). Каноническую модель мира следует переиспользовать через контракт с WM-012; состояние личности — через CI-021; конкретную постановку сцен — через ACT-020/C14.

**Не утверждено:** производственный ID, обязательность NEG для всех проектов, владельцы контрактов, новые архитектурные законы, интеграции в Master Cycle Registry и автоматическое принятие канонических решений.

## 16. Источники

1. Pixar in a Box / Khan Academy — The Art of Storytelling: https://www.khanacademy.org/computing/pixar/storytelling
2. Pixar Story Spine: https://www.khanacademy.org/computing/pixar/storytelling/story-structure/v/video1a-fine
3. Boyd, Blackburn & Pennebaker (2020), *The narrative arc: Revealing core narrative structures through text analysis*, Science Advances: https://pmc.ncbi.nlm.nih.gov/articles/PMC7413736/
4. Cambridge, *Plot extraction and the visualization of narrative flow*: https://www.cambridge.org/core/journals/natural-language-engineering/article/plot-extraction-and-the-visualization-of-narrative-flow/445A7A36F339A280AA1EA5A6612373A0
5. Kukkonen, *Plot*, Living Handbook of Narratology: https://www-archiv.fdm.uni-hamburg.de/lhn/node/115.html
6. Li et al. (2025), *STORYTELLER: An Enhanced Plot-Planning Framework for Coherent and Cohesive Story Generation*, Findings of ACL: https://aclanthology.org/2025.findings-acl.1071/
7. *Guiding Generative Storytelling with Knowledge Graphs* (2025): https://www.tandfonline.com/doi/full/10.1080/10447318.2025.2603634
8. Li et al. (2026), *Lost in Stories: Consistency Bugs in Long Story Generation by LLMs*, Microsoft Research: https://www.microsoft.com/en-us/research/publication/lost-in-stories-consistency-bugs-in-long-story-generation-by-llms/
9. Li et al. (2026), *ConWriter: Transition-Constrained Stateful Long-Form Story Generation*, Findings of EMNLP: https://aclanthology.org/2026.findings-emnlp.359/
10. Mondal et al. (2026), *CANVAS: Continuity-Aware Narratives via Visual Agentic Storyboarding*: https://www.cs.umd.edu/~jbg/docs/2026_emnlp_canvas.pdf

**Доказательная оговорка:** Pixar/Khan Academy — профессионально-образовательный материал; narratology — теоретическая база; Science Advances — корпусное исследование; STORYTELLER, ConWriter, ConStory-Bench, CANVAS и KG-storytelling — исследовательские системы с ограниченными задачами и оценочными наборами. Они дают проверяемые идеи и методы, но не доказывают, что одна архитектура оптимальна для всех жанров и форматов анимации.
