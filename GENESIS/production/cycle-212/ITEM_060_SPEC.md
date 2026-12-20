# GEN-PROD-060 — Разработка нескольких вариантов концепции

## Назначение
Создать не менее трёх содержательно различных вариантов концепции на общей основе творческого брифа. Каждый вариант описывает premise, героя, цель, конфликт, мир, драматургический двигатель, визуальную идентичность и обещание аудитории.

## Контракт
Обязательны project_id, work_title, concept_brief_id, central_idea_id, жанр, аудитория, facilitator_id, team_member_ids, prepared_on.
variants — минимум три объекта с уникальным variant_id, title, premise, protagonist, goal, central_conflict, world, dramatic_engine, visual_identity, audience_promise, production_feasibility (low/medium/high/unknown), dimension_notes и evidence_refs.
comparison_matrix содержит семь критериев: variant_distinctness, concept_alignment, dramatic_potential, audience_fit, production_feasibility, differentiator_clarity, research_support. Каждая строка — отображение variant_id в пояснение.
source_artifact_ids — upstream ссылки. decision содержит selected_variant_id, validation_checks, approved, approved_by, decision_ref.

## Статусы
NEEDS_INPUT — контрактные ошибки. IN_DEVELOPMENT — критерии не пройдены/не оценены. READY_FOR_REVIEW — структура полна и все семь критериев pass. APPROVED — READY_FOR_REVIEW плюс выбран вариант, решение участника команды и decision_ref.

## Ограничения
Инструмент структурирует и сравнивает предоставленные варианты, но не генерирует концепции, не выполняет внешнее исследование аналогов и не прогнозирует успех. Сходство вариантов отмечается эвристически по трём текстовым полям; семантическая оригинальность требует человеческой оценки.
