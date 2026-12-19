# GEN-PROD-032 — Изучение исторического, научного, культурного или художественного контекста

**Исходный пункт 32:** «Изучение исторического, научного, культурного или художественного контекста».

## Назначение
Построить проверяемую контекстную модель темы произведения: контекстные объекты, периоды, события, школы/течения, научные концепции, культурные практики и произведения; связи между ними; временные и географические рамки; подтверждающие источники; спорные и неизвестные участки.

## Вход
- project_id, topic, context_brief_reviewed, team_member_ids;
- context_questions: question_id, question, owner_id, status;
- context_nodes: node_id, label, node_type, description, time_start, time_end, geography, source_ids, certainty, limitations;
- context_edges: edge_id, from_node_id, relation, to_node_id, source_ids, temporal_qualification, certainty;
- sources: source_id, title, source_type, access_status, url, accessed_at, notes;
- synthesis: context_themes, unresolved_issues, relevance_to_work, further_questions;
- decision: отдельное человеческое утверждение.

## Правила
1. IDs уникальны; владельцы вопросов входят в roster; все ссылки на узлы и источники разрешены.
2. Типы узлов: historical_event, period, person, institution, movement, scientific_concept, cultural_practice, artwork, technology, place, other.
3. Типы связей: occurred_during, influenced, developed_from, opposed, participated_in, located_in, represents, related_to, preceded, followed, enabled, other.
4. Каждая связь имеет направление и собственные источники; нельзя выводить причинность из простого временного соседства.
5. Временные значения — ISO date или явно обозначенные интервалы/приблизительность; неизвестное не подменяется выдуманной датой. Начало не может быть позже конца.
6. Каждая контекстная находка требует источника и ограничений; недоступный источник не подтверждает узел или связь.
7. Граф должен ссылаться только на объявленные узлы; циклы не запрещены автоматически, поскольку исторические и культурные отношения могут быть циклическими, но relation сохраняется направленным.
8. Синтез ссылается только на существующие узлы/связи. Релевантность к произведению — аргументированная оценка, а не факт.
9. Отсутствие базовых данных/review — NEEDS_INPUT; открытые вопросы — OPEN_CONTEXT; полнота — READY_FOR_APPROVAL; LOCKED только по отдельному человеческому решению.

## Выход
Context Study Dossier: узлы, связи, источники, синтез, временные и географические рамки, пробелы, предупреждения, статус и context_sha256.

## Ограничения
Модуль не проводит внешний поиск, не проверяет достоверность источников и не устанавливает причинность самостоятельно. Он компилирует предоставленные контекстные сведения и сохраняет их происхождение.
