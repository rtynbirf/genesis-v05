# GEN-PROD-054 — Определение главной темы

## Назначение
Сформулировать и зафиксировать главную тему произведения как устойчивую область человеческого, социального или философского исследования. Тема задаёт смысловое поле произведения, но не подменяет центральную идею (п. 52), конкретный творческий замысел (п. 53) или авторскую основную мысль/вывод (п. 55).

## Входной контракт
Обязательны: project_id, work_title, concept_id, central_idea_id, research_package_id, creative_brief_id, facilitator_id, prepared_on, team_member_ids, main_theme, theme_statement, thematic_scope, audience_relevance.
theme_dimensions: human_or_social_concern, value_or_tension, story_world_expression, recurring_motifs.
related_elements: central_idea_difference, thesis_difference, concept_connection.
validation_checks: clarity, alignment_with_concept, depth, audience_relevance, dramatic_expressibility (pass/revise/not_assessed).
Опционально research_links и decision.

## Правила
- Проверяются обязательные поля, состав команды, тематические измерения и связи с соседними производственными артефактами.
- Явно фиксируется отличие темы от центральной идеи и основной мысли, чтобы избежать смешения понятий.
- Отсутствие research_links создаёт предупреждение, но не имитирует подтверждение источниками.
- READY_FOR_REVIEW требует pass по всем пяти критериям.
- APPROVED требует отдельного решения участника команды и decision_ref.
- Вычисляется детерминированный SHA-256 отпечаток тематического документа.

## Выход
NEEDS_INPUT, IN_DEVELOPMENT, READY_FOR_REVIEW или APPROVED.

## Ограничения
Модуль структурирует и проверяет предоставленную формулировку; он не придумывает тему, не оценивает художественную глубину автоматически и не подменяет редакторское решение. Исследовательские ссылки должны быть разрешены внешней интеграцией.
