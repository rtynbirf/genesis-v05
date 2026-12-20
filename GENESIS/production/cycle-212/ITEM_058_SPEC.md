# GEN-PROD-058 — Формирование логлайна

## Назначение
Зафиксировать короткое, ясное и драматически содержательное представление произведения. Логлайн сообщает, о ком история, чего герой добивается, какая сила ему противостоит, что поставлено на карту и чем замысел отличается от типового сюжета.

## Входной контракт
Обязательны: project_id, work_title, genre, intended_audience; concept_id, central_idea_id, theme_id, conflict_id, differentiator_id; facilitator_id, team_member_ids, prepared_on; protagonist, protagonist_goal, inciting_situation, opposing_force, stakes, distinctive_hook, logline.
word_limit — целое число от 10 до 100, по умолчанию 40.
source_artifact_ids — список upstream ID; alternate_loglines — необязательный список вариантов.
validation_checks: protagonist_agency, goal_clarity, conflict_clarity, stakes_clarity, distinctiveness, genre_and_audience_fit, brevity_and_cohesion; значения pass/revise/not_assessed.
decision: approved, approved_by, decision_ref.

## Правила
- Проверяются обязательные данные, состав команды, лимит длины и формат ссылок.
- Превышение лимита блокирует READY_FOR_REVIEW; короткий/длинный текст дополнительно сопровождается предупреждением.
- Отсутствие upstream ссылок создаёт предупреждение о неполной прослеживаемости.
- READY_FOR_REVIEW требует отсутствия ошибок, соблюдения лимита и pass по всем семи критериям.
- APPROVED требует отдельного решения участника команды и decision_ref.
- Вычисляется детерминированный SHA-256 отпечаток записи.

## Выход
NEEDS_INPUT, IN_DEVELOPMENT, READY_FOR_REVIEW или APPROVED.

## Ограничения
Модуль валидирует подготовленный логлайн, но не сочиняет его автоматически, не гарантирует коммерческую привлекательность и не проверяет юридическую чистоту сходств. Оценка художественной точности и пригодности для конкретного рынка остаётся за авторами и продюсерами.
