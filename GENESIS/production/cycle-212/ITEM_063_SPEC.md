# GEN-PROD-063 — Проверка драматургического потенциала

## Назначение
Структурированно оценить, способен ли story engine поддерживать развитие истории в заявленном формате и объёме. Проверяются центральный конфликт, развитие сюжета и персонажей, поворотные точки, эскалация ставок, кульминационный потенциал и устойчивость длинной формы.

## Входной контракт
Обязательны project_id, work_title, concept_id, format, intended_length, facilitator_id, team_member_ids, prepared_on.
story_engine содержит protagonist, dramatic_goal, opposing_force, central_conflict, stakes, resolution_direction.
turning_points — минимум три упорядоченных события с уникальным event_id, position, event, consequence, stakes_change и causal_link_refs.
character_arcs — минимум одна дуга с character_id, starting_state, pressure, change, arc_evidence_ref.
ratings — оценка 1–5, rationale и непустые evidence_refs для каждого из семи критериев: central_conflict_strength, plot_development_potential, character_arc_potential, turning_point_quality, stakes_escalation, climax_potential, long_form_sustainability.

## Шлюз готовности
Проверки story_premise_confirmed, causal_logic_reviewed, character_arcs_reviewed, stakes_and_escalation_reviewed, format_and_length_reviewed должны быть pass. READY_FOR_REVIEW требует полного контракта и всех проверок. APPROVED дополнительно требует approved=true, approved_by из team_member_ids и decision_ref.

## Ограничения
Оценки, причинные связи и доказательства предоставляются авторами/редакторами. Модуль не генерирует сюжет, не доказывает драматургическую состоятельность автоматически и не прогнозирует удержание аудитории. Средний балл — вспомогательная метрика, не заменяющая редакторское решение.
