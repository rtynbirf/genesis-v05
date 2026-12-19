# GEN-PROD-048 — Фиксация подтверждённых фактов и спорных предположений

## Назначение
Единый реестр утверждений исследовательской и творческой разработки с явным разделением фактов, предположений, гипотез и спорных тезисов.

## Контракт
Вход: project_id, team_member_ids, evidence, claims, decision.
Evidence: id, source_title, source_url, source_type, accessed_on, recorded_by, excerpt_or_locator, limitations.
Claim: id, statement, kind (fact/assumption/hypothesis/disputed), status, owner_id, rationale, impact, reviewed_on, evidence_ids; для assumption/hypothesis — validation_plan; для disputed — dispute_summary.
Decision: requested либо approved + approved_by + decision_ref.

## Правила
- Факт требует хотя бы одной ссылки на evidence и статуса supported/partially_supported.
- Предположение и гипотеза не переименовываются в факт; обязательны план проверки и владелец.
- Спорное утверждение требует краткого описания разногласия.
- Unverified/contradicted порождают предупреждения; такие записи нельзя подавать как установленные факты.
- Все ссылки на evidence должны существовать; регистратор и владелец — участники команды.
- READY_FOR_APPROVAL требует корректного реестра и запроса; LOCKED — отдельного человеческого решения.
- Канонический SHA-256 обеспечивает воспроизводимый отпечаток реестра.

## Ограничения
Проверяется структура и логическая согласованность переданных метаданных, но не истинность утверждений и не достоверность источников. Решение о статусе supported остаётся ответственностью исследователя/редактора. Система не заменяет фактчекинг.
