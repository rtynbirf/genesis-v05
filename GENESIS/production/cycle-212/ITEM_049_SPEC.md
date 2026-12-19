# GEN-PROD-049 — Подготовка Research Package

## Назначение
Собрать результаты исследования в версионируемый пакет передачи творческой разработке и последующим производственным участникам.

## Контракт
Обязательны project_id, package_title, version, prepared_on, prepared_by, team_member_ids, research_question, scope, limitations, sections.
Sections должны включать: research_question, audience_context, findings, reference_library, fact_register, rights_and_licenses, open_questions, recommendations, handoff_notes.
Отдельные source_reference_ids, fact_claim_ids и rights_record_ids связывают пакет с GEN-PROD-047/048 и проверками GEN-PROD-045/046.
Signoff: requested либо approved + approved_by + decision_ref.

## Правила
- Проверка наличия и формата всех девяти разделов пакета.
- Идентификатор составителя должен входить в team_member_ids.
- Идентификаторы связанных источников, утверждений и правовых записей уникальны.
- Пустые связи допустимы, но формируют предупреждения: отсутствие ссылок не маскируется под проведённое исследование.
- DRAFT → READY_FOR_APPROVAL → LOCKED; LOCKED требует отдельного человеческого signoff.
- Вычисляется детерминированный SHA-256 по сериализованному пакету.

## Ограничения
Компилятор обеспечивает структуру и трассируемость передачи, но не оценивает качество исследования, истинность фактов, применимость лицензий или достаточность юридических документов. Содержательные разделы должны быть заполнены ответственными специалистами.
