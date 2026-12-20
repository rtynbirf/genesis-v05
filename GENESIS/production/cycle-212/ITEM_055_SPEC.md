# GEN-PROD-055 — Определение основной мысли

## Назначение
Сформулировать тезис произведения: какое осмысленное утверждение автор предлагает аудитории вынести из истории. Основная мысль отличается от темы (область исследования) и центральной идеи (конкретное смысловое ядро замысла). Она не должна превращаться в назидательный слоган или упрощать сложность конфликта.

## Вход
Обязательны: project_id, work_title, theme_id, central_idea_id, concept_id, research_package_id, creative_brief_id, facilitator_id, prepared_on, team_member_ids, main_thought, thesis_statement, reasoning, audience_takeaway, nuance_or_counterpoint.
supporting_claims — список объектов claim/source_ref. scope_boundaries — список границ применимости тезиса.
validation_checks: clarity, consistency_with_theme, supportability, audience_relevance, nuance, dramatic_integration; значения pass/revise/not_assessed.
decision: approved, approved_by, decision_ref.

## Правила
- Проверяются обязательные поля, состав команды, структура подтверждающих тезис утверждений и критерии оценки.
- Отсутствие supporting_claims даёт предупреждение и не считается доказательством.
- READY_FOR_REVIEW требует pass по всем шести критериям.
- APPROVED требует отдельного решения участника команды и decision_ref.
- Вычисляется детерминированный SHA-256 отпечаток документа.

## Выход
NEEDS_INPUT, IN_DEVELOPMENT, READY_FOR_REVIEW или APPROVED.

## Ограничения
Модуль фиксирует и валидирует тезис, но не пишет его автоматически, не подтверждает достоверность источников и не навязывает аудитории единственную интерпретацию. Оценка глубины и драматической интеграции остаётся человеческой.
