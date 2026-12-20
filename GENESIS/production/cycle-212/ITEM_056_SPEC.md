# GEN-PROD-056 — Определение проблемы или конфликта

## Назначение
Перевести смысловое ядро, тему и основную мысль в конкретную драматическую проблему: кто или что стремится к цели, какая сила препятствует достижению, почему противоречие нельзя снять простым действием и что поставлено на карту.

## Входной контракт
Обязательны идентификаторы проекта, замысла, центральной идеи, темы, основной мысли, исследовательского пакета и творческого брифа; facilitator_id, team_member_ids, prepared_on; problem_statement, conflict_statement, protagonist_or_subject, protagonist_goal, opposing_force, stakes, irreconcilable_pressure, dramatic_question.
conflict_type: person_vs_person, person_vs_self, person_vs_society, person_vs_nature, person_vs_technology, person_vs_fate, group_vs_group, systemic или mixed.
escalation_and_turning_points — непустой список этапов эскалации. difficult_choices — список объектов choice/cost. possible_outcomes — непустой список вариантов исхода.
narrative_links фиксирует theme_connection, main_thought_connection, concept_connection. research_links — ссылки на исследовательские артефакты.
validation_checks: clarity, goal_obstacle_alignment, stakes_significance, causal_coherence, theme_integration, dramatic_potential; значения pass/revise/not_assessed.

## Правила готовности
- Проверяются обязательные поля, состав команды, тип конфликта и структура драматического развития.
- Отсутствие difficult_choices или research_links создаёт предупреждение, но не подменяется вымышленными данными.
- READY_FOR_REVIEW возможен только при отсутствии ошибок и pass по всем шести критериям.
- APPROVED требует отдельного решения участника команды и decision_ref.
- Вычисляется детерминированный SHA-256 отпечаток записи.

## Выход
NEEDS_INPUT, IN_DEVELOPMENT, READY_FOR_REVIEW или APPROVED.

## Ограничения
Модуль структурирует предоставленный конфликт, но не придумывает сюжет и не определяет автоматически его драматургическую силу. Он не разрешает реальные конфликты и не подтверждает фактические утверждения: для них нужны источники и профильная проверка. Художественные решения остаются за авторами.
