# GEN-PROD-031 — Исследование темы произведения

**Исходный пункт 31:** «Исследование темы произведения».

## Назначение
Сформировать воспроизводимое исследовательское досье: вопросы, границы поиска, источники, атомарные находки, связь находок с источниками, тематический синтез, пробелы и противоречия. Это механизм организации исследования, а не генератор неподтверждённых фактов.

## Вход
- project_id, topic, research_brief_reviewed, team_member_ids;
- research_questions: question_id, question, priority, status, owner_id;
- scope: included, excluded, time_period, geography, languages;
- sources: source_id, title, creator, publisher, publication_date, source_type, url, accessed_at, access_status, reliability_assessment, notes;
- findings: finding_id, question_id, statement, source_ids, finding_type, confidence, limitations;
- synthesis: themes, contradictions, knowledge_gaps, next_questions;
- decision: отдельное человеческое утверждение досье.

## Правила
1. IDs уникальны; владельцы вопросов входят в team roster; ссылки findings на вопросы и источники валидны.
2. У каждого вопроса есть приоритет и явный статус; незакрытые вопросы остаются видимыми.
3. Источники хранят библиографические сведения и состояние доступа. Недоступный источник не может подтверждать находку.
4. Каждая finding требует хотя бы одного доступного source ID и ограничений; тип: fact, interpretation, hypothesis, opinion, unknown.
5. Confidence — заявленная оценка исследователя, а не вычисленная достоверность; модуль не проверяет истинность источника или содержания.
6. Синтез ссылается только на существующие finding IDs; противоречия указывают минимум две находки.
7. Нет вопросов, источников, находок или review — NEEDS_INPUT; открытые вопросы отражаются в статусе.
8. READY_FOR_APPROVAL означает полноту структурированного досье, а не истинность выводов. LOCKED требует отдельного человеческого утверждения.

## Выход
Theme Research Dossier: вопросы, scope, источники, findings, тематический синтез, contradictions, gaps, counts, status, missing_fields, warnings, approval и dossier_sha256.

## Ограничения
Модуль не выполняет интернет-поиск, не открывает URL, не подтверждает доступность URL, авторство, дату, независимость источников или достоверность содержания. Не смешивает факт, интерпретацию, гипотезу, мнение и неизвестное.
