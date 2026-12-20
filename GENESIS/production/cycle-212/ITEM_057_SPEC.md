# GEN-PROD-057 — Определение уникального отличия произведения

## Назначение
Сформулировать проверяемую гипотезу отличия проекта от сопоставимых произведений: в чём состоит отличие, в каких измерениях оно проявляется, какой творческий механизм его создаёт и почему оно значимо для аудитории. Не путать отличие с рекламным превосходством или доказанной абсолютной уникальностью.

## Входной контракт
Обязательны идентификаторы проекта, замысла, центральной идеи, темы, конфликта, исследовательского пакета и творческого брифа; facilitator_id, team_member_ids, prepared_on; distinctive_claim, audience_perceived_difference, creative_mechanism, category_or_comparison_frame, why_it_matters.
differentiator_dimensions: narrative, character_or_subject, world, visual_language, sound_or_music, format_or_structure, audience_experience.
primary_dimensions — непустой список измерений.
comparison_references — список work_or_reference + comparison_basis.
evidence_links — ссылки на исследовательские артефакты.
similarity_risks и risk_responses — обнаруженные сходства и способы осознанно их обработать.
validation_checks: specificity, traceability_to_concept, audience_legibility, meaningful_difference, feasibility, evidence_quality; значения pass/revise/not_assessed.
decision: approved, approved_by, decision_ref.

## Правила готовности
- Проверяются обязательные поля, состав команды, выбранные измерения, сравнения и структура рисков.
- Отсутствие источников или сравнительных референсов создаёт предупреждение: заявление об уникальности остаётся гипотезой.
- READY_FOR_REVIEW требует отсутствия ошибок и pass по всем шести критериям.
- APPROVED требует отдельного решения участника команды и decision_ref.
- Вычисляется детерминированный SHA-256 отпечаток записи.

## Выход
NEEDS_INPUT, IN_DEVELOPMENT, READY_FOR_REVIEW или APPROVED.

## Ограничения
Модуль не проводит автоматический поиск аналогов, проверку плагиата, патентную или юридическую экспертизу и не подтверждает абсолютную уникальность. Сходство и рыночное позиционирование требуют отдельного исследования. Пример в репозитории синтетический.
