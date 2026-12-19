# GEN-PROD-052 — Поиск центральной идеи произведения

## Назначение
Зафиксировать смысловое ядро произведения — центральное утверждение/идею, тематический вопрос и драматический двигатель. Этот артефакт служит опорой для последующего формирования уникального творческого замысла (п. 53), темы (п. 54), основной мысли (п. 55) и конфликта (п. 56).

## Входной контракт
Обязательны: project_id, work_title, research_package_id, creative_brief_id, facilitator_id, prepared_on, team_member_ids, central_idea, thematic_question, intended_audience_takeaway, why_now, dramatic_engine, validation_checks.
Dramatic engine: protagonist_or_subject, desire_or_goal, obstacle_or_tension, stakes, transformation_or_discovery.
Validation checks: clarity, cohesion, audience_relevance, distinctiveness, dramatic_potential. Допустимые значения: pass, revise, not_assessed.
Дополнительно: research_links, creative_boundaries, decision.

## Правила
- Проверяются обязательные смысловые поля и состав драматического двигателя.
- Фасилитатор должен быть участником команды.
- Отсутствие research_links вызывает предупреждение, а не фиктивное подтверждение.
- Любой revise/not_assessed не позволяет перейти в READY_FOR_REVIEW.
- READY_FOR_REVIEW требует pass по всем пяти критериям.
- APPROVED требует READY_FOR_REVIEW и отдельного решения участника команды с decision_ref.
- Вычисляется детерминированный SHA-256 содержимого центральной идеи.

## Выход
IN_DEVELOPMENT, NEEDS_INPUT, READY_FOR_REVIEW или APPROVED.

## Ограничения
Модуль структурирует смысловую разработку и проверяет полноту полей; он не придумывает идею автоматически, не оценивает художественную ценность объективно и не доказывает оригинальность. Связи с research package передаются идентификаторами; их разрешение и проверка выполняются внешней интеграцией.
