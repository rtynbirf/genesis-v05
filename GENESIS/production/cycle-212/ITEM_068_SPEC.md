# GEN-PROD-068 — Формирование Concept Package

Источник: пункт 68 SOURCE_ITEMS_001_1585.md.

Пакет фиксирует утверждённую концепцию в едином версионируемом документном контракте для передачи в дальнейшее производство.

## Обязательные разделы
logline; synopsis; theme_and_message; world_and_setting; main_characters; story_structure; visual_direction; audience_and_format; production_approach; risks_and_open_questions. Каждый раздел содержит content, evidence_refs и owner_id из team_member_ids.

## Метаданные и выпуск
Обязательны project_id, work_title, concept_id, version, package_owner_id, prepared_on, team_member_ids, source_refs, approvals, required_approval_roles, checks. Каждая роль из required_approval_roles должна иметь запись approved с reviewer_id из команды и decision_ref. Пять проверок должны быть pass. Только тогда статус READY_FOR_RELEASE.

## Ограничения
Модуль валидирует полноту, владельцев, ссылки и approvals; он не пишет творческий контент, не проверяет достоверность источников и не заменяет юридическое или редакторское согласование.
