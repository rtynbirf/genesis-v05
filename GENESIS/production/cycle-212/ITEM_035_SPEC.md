# GEN-PROD-035 — Изучение аналогичных произведений

**Исходный пункт 35:** «Изучение аналогичных произведений».

## Назначение
Сформировать Comparative Works Dossier: набор явно выбранных аналогичных произведений, критерии сопоставления, source-backed характеристики, оценки применимости, ограничения и производственные выводы. Аналог не означает копирование или автоматическое доказательство коммерческого/творческого успеха.

## Вход
- project_id, comparison_reviewed, team_member_ids;
- comparison_scope: target_work_description, selection_rationale, selection_limitations;
- works: work_id, title, creator, year_or_period, medium, format, genre_tags, theme_tags, narrative_structure, visual_language, sound_language, audience, production_approach, outcome_claims, source_ids, selection_reason;
- criteria: criterion_id, label, description, weight, evaluation_question;
- assessments: assessment_id, work_id, criterion_id, observation, assessment_type (fact/interpretation/hypothesis/opinion/unknown), confidence, evidence_ids, limitations;
- sources: source_id, title, source_type, creator, reference, access_status, method, scope, limitations;
- insights: insight_id, statement, work_ids, criterion_ids, evidence_ids, applicability, proposed_use, validation_method, status;
- open_questions, synthesis, optional decision.

## Правила
1. Все идентификаторы уникальны; ссылки на произведения, критерии и источники проверяются.
2. Сравнение опирается на явный scope и причины включения произведений. Не объявлять выбранные аналоги исчерпывающими.
3. Характеристики и утверждения о результатах имеют source/evidence references. Недоступные источники не подтверждают утверждения.
4. Различать fact, interpretation, hypothesis, opinion и unknown; confidence — качественная оценка, не вероятность.
5. Вес критерия конечен и неотрицателен; веса не создают автоматический «объективный рейтинг». Итоговый балл не вычисляется.
6. Выводы ссылаются на конкретные произведения, критерии и свидетельства, указывают применимость к целевой работе и способ валидации.
7. Нельзя делать причинные выводы о коммерческом успехе по совпадению формата, жанра или отдельных свойств.
8. Недостаток входов — NEEDS_INPUT; открытые вопросы/гипотезы/непроверенные выводы — OPEN_COMPARISON; полное reviewed-досье — READY_FOR_APPROVAL; LOCKED — только после отдельного решения человека.
9. SHA-256 подтверждает целостность сериализованного досье, но не подлинность источников и не истинность сравнительных оценок.

## Выход
Comparative Works Dossier: works, criteria, assessments, sources, insights, synthesis, warnings, status, comparison_sha256.

## Ограничения
Компилятор не ищет произведения во внешних каталогах, не смотрит и не анализирует медиа автоматически, не подтверждает авторство, даты, бюджеты, аудиторию или кассовые результаты. Он структурирует предоставленные данные и их доказательные ограничения.
