# GEN-PROD-065 — Проверка возможности создания выразительных анимационных сцен

## Назначение
Проверить, переводятся ли драматургические намерения в ясное, эмоционально выразительное и производственно осуществимое анимационное действие.

## Контракт
Обязательны project_id, work_title, concept_id, sequence_id, animation_format, facilitator_id, team_member_ids, prepared_on.
Каждая сцена содержит уникальный scene_id, dramatic_intent, animated_action, character_performance, staging, timing_plan, transition_in, transition_out, animation_method, production_estimate_ref, непустой reference_refs и список technical_risks.
production_constraints — непустой список ограничений производства.
ratings — семь критериев с оценкой 1–5, rationale и evidence_refs: motion_readability, acting_and_performance, staging_and_screen_direction, timing_and_rhythm, emotional_expression, technical_feasibility, sequence_continuity.

## Шлюз готовности
Проверки scene_intent_reviewed, motion_and_staging_reviewed, animation_method_selected, technical_risks_assessed, animatic_or_motion_test_reviewed должны быть pass. READY_FOR_REVIEW требует полного контракта и всех проверок. APPROVED дополнительно требует approved=true, approved_by из team_member_ids и decision_ref.

## Ограничения
Модуль проверяет полноту и фиксирует экспертные оценки; он не рендерит анимацию, не выполняет motion analysis и не заменяет animatic, layout, blocking или тест анимации. Сметные ссылки и оценки предоставляются производственной командой.
