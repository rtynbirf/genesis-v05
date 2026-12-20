# GEN-PROD-064 — Проверка визуального потенциала

## Назначение
Оценить, насколько концепция допускает выразительный, цельный и узнаваемый визуальный язык и насколько он осуществим в заявленном формате производства.

## Контракт
Обязательны project_id, work_title, concept_id, visual_direction_id, format, facilitator_id, team_member_ids, prepared_on.
visual_direction: style_description, visual_world, palette_direction, composition_principles, reference_summary.
design_targets: непустой список уникальных target_id с target_type, visual_description, design_evidence_ref.
visual_scenes: непустой список уникальных scene_id с dramatic_purpose, visual_action, audience_read, visual_evidence_ref.
production_constraints: непустой список ограничений (технологии, бюджет, сроки, компетенции, доступность).
ratings: семь критериев с целой оценкой 1–5, rationale и evidence_refs: visual_identity, style_coherence, visual_storytelling, character_environment_design, color_and_composition, recognizability, animation_realizability.

## Шлюз готовности
Проверки visual_references_reviewed, style_direction_defined, design_language_reviewed, production_constraints_assessed, visual_risks_reviewed должны быть pass. READY_FOR_REVIEW требует полного контракта и всех проверок. APPROVED дополнительно требует approved=true, approved_by из team_member_ids и decision_ref.

## Ограничения
Оценки и ссылки на визуальные референсы предоставляются командой. Модуль не анализирует изображения компьютерным зрением, не создаёт концепт-арт и не доказывает оригинальность. Средний балл — вспомогательная метрика; финальное решение остаётся за художником-постановщиком и продюсером.
