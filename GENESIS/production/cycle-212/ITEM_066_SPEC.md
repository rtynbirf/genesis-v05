# GEN-PROD-066 — Проверка возможности развития идеи в серию или франшизу

Источник: пункт 66 SOURCE_ITEMS_001_1585.md. Применяется только если развитие предусмотрено.

## Назначение
Оценить документированные возможности продолжения и расширения мира, не подменяя самостоятельную завершённость исходного произведения прогнозом коммерческого успеха.

## Входной контракт
Обязательны project_id, work_title, concept_id, expansion_intent (yes/no/undecided), facilitator_id, team_member_ids, prepared_on. standalone_story: central_resolution, emotional_payoff, closure_evidence_ref.
expansion_paths: непустой список с уникальным path_id, format (sequel/series/prequel/spin_off/special/game/other), premise, new_value, continuity_link, creative_owner_id из команды и feasibility_evidence_ref.
franchise_assets: непустой список IP/world/character assets с asset_id, asset_type, description, ownership_status и evidence_ref.
ratings: семь критериев (world_expansion, character_longevity, story_engine_repeatability, thematic_sustainability, format_flexibility, audience_promise_clarity, creative_distinctiveness), каждый с оценкой 1–5, rationale и evidence_refs.
assumptions_and_risks — непустой список.

## Шлюз готовности
Проверки core_story_stands_alone, expansion_paths_documented, character_and_world_bible_reviewed, rights_and_ownership_checked, production_and_market_assumptions_reviewed должны быть pass. READY_FOR_REVIEW требует полного контракта и всех проверок. APPROVED дополнительно требует approved=true, approved_by из team_member_ids и decision_ref. NOT_APPLICABLE отражает явно заданное отсутствие намерения расширять концепцию; не трактуется как отказ или отрицательная оценка проекта.

## Ограничения
Оценки — экспертные, подтверждаемые ссылками команды. Модуль не проводит юридический поиск прав, market research, тестирование аудитории и не прогнозирует выручку. Продолжения не должны обесценивать завершённость оригинальной истории.
