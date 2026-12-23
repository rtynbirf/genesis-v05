# NAR-022 — Narrative Event Ledger (исполнимый исследовательский модуль)

## Назначение
Исполнимый слой драматургической интеграции GENESIS 3.1: единый граф Narrative Event Ledger, где каждое сюжетное событие несёт PRECONDITION(s_k) ∧ ACTION(u_k) ⟹ POSTCONDITION(s_{k+1}), а каждая драматургическая связь типизирована, доказана и ациклична. Реализует §3.4 ТЗ GENESIS 3.1 (Narrative Event Ledger) и исследовательское досье AAPS/research/NAR-022 (Story World / Plot / Narrative — три разные модели; §5.2 NEG; §7 причинность).

## Вход
project_id; concept_ref {concept_id, concept_package_ref — хеш утверждённого пакета GEN-PROD-069}; version; compiled_by; compiled_on (реальная дата ISO); entities (типы: character, object, place, organization); events (типы: event, action, decision, revelation, state_change, dramatic_beat, consequence; каждый с precondition_states, action, postcondition_states, participants, evidence_refs); links (связи: causes, enables, prevents, motivates, reveals, contradicts, precedes, pays_off, depends_on); human_review.

## Детерминированные правила
- Причинные связи (causes, enables, prevents, pays_off, depends_on) требуют evidence_refs: временное следование не доказывает причинность (§5.2 досье).
- Граф причинности/порядка (causes, precedes, depends_on) обязан быть ациклическим — цикл даёт ошибку VALIDATION_ERRORS.
- state_change и consequence обязаны объявлять postconditions.
- contradicts обязано соединять различные события.
- participants ссылаются только на известные сущности.
- События без связей дают предупреждение (orphan), но не блокируют компиляцию.

## Выход
Narrative Event Ledger: сущности, события и связи в каноническом порядке, counts, errors, warnings, human_review, статус (HUMAN_APPROVAL_REQUIRED до утверждения, IMPLEMENTED после), nar_ledger_sha256.

## Инварианты
- Модуль компилирует и проверяет, но не придумывает сюжет и не утверждает реестр сам.
- До подписи человека статус HUMAN_APPROVAL_REQUIRED.
- Связь с ТЗ 3.1: нарушение барьерной причинности (пост-условие не выполнено) в производстве отклоняет шот — здесь зафиксирован источник правды этих условий.

## Ограничения
Граница ответственности: мир — WM-012, личность персонажа — CI-021, storyboard/animatic — C14, монтаж — ED-016. NAR-022 — владелец причинности и раскрытия информации, не их дублёр.

## Непрерывность пространства состояний (волна 2, 2026-12-22)
Необязательный вход `initial_states` (список строк) включает проверку GOAP-непрерывности: каждое precondition-состояние события обязано быть либо объявленным начальным состоянием, либо пост-условием более раннего связанного события (связи-производители: causes, enables, precedes, pays_off, depends_on). Непокрытые пред-условия дают предупреждение `state continuity gaps` (не ошибку) — автоматический аналог класса дефектов «потеря предмета» из канареечной матрицы ревью (AS-RV-6).

## Мировая практика (проверено 2026-12-22)
- GOAP (Orkin, «Three States and a Plan: The A.I. of F.E.A.R.», GDC 2005; GameAIPro 2, гл. 13): планирование как поиск пути в пространстве состояний с preconditions/effects — промышленный стандарт игровых ИИ более двух десятилетий; пред-условие без производителя — сломанный план.
- Story Spine («Once upon a time… Every day… One day… Because of that… Until finally», Kenn Adams/Emily Coats) и Harmon Story Circle (8 шагов): причинная цепочка «because of that» — вековой стандарт драматургии; каждое событие с входящей связью требует источника причины — NAR-022 проверяет это исполнимо (orphan + no-incoming-causes warnings).
- Ограничение: `reveals`, `motivates`, `prevents` не переносят состояния и в проверке непрерывности производителями не считаются.
