# GEN-PROD-036 — Анализ конкурирующих и успешных проектов

**Исходный пункт 36:** «Анализ конкурирующих и успешных проектов».

## Назначение
Сформировать Competitive Project Intelligence Dossier для сравнения проектов как продуктов и производственных систем. Не смешивать прямых конкурентов, косвенные альтернативы и референсные проекты.

## Вход
- project_id, review_completed, team_member_ids;
- target_profile: product_scope, target_segments, geography, time_window, strategic_questions;
- projects: project_id, name, relationship (direct_competitor/indirect_alternative/reference_project), market, positioning, offerings, audience, distribution_channels, business_model, team_model, production_model, technology_stack, partnerships, lifecycle, source_ids, inclusion_rationale;
- dimensions: dimension_id, label, evaluation_question, weight;
- observations: observation_id, project_id, dimension_id, statement, kind (fact/claim/interpretation/hypothesis/unknown), metric_name, metric_value, metric_unit, period, evidence_ids, limitations;
- sources: source_id, title, source_type, reference, access_status, method, scope, limitations;
- findings: finding_id, statement, project_ids, dimension_ids, evidence_ids, strategic_relevance, applicability, validation_method, status;
- open_questions, synthesis, optional human decision.

## Правила
1. Идентификаторы уникальны; все ссылки на проекты, dimensions и sources валидны.
2. Категории direct competitor, indirect alternative, reference project не взаимозаменяемы.
3. Рыночные и количественные показатели требуют источника, единицы измерения и периода. Несопоставимые периоды/географии/методики явно ограничиваются.
4. Разделять независимые факты, заявления самих проектов, интерпретации, гипотезы и неизвестное.
5. Нельзя выводить причинность из корреляции или объявлять успех доказанным без заданного критерия и источника.
6. Не вычислять выдуманные market share, revenue, growth, ROI или рейтинг конкурентоспособности. Веса критериев не создают автоматический победный балл.
7. Каждая стратегическая находка связывается с конкретными проектами, измерениями и evidence; содержит применимость и метод проверки.
8. Недостаток входов — NEEDS_INPUT; непроверенные вопросы/гипотезы — OPEN_ANALYSIS; завершённый reviewed dossier — READY_FOR_APPROVAL; LOCKED — только после явного решения человека.
9. SHA-256 подтверждает целостность досье, но не достоверность источников.

## Выход
Competitive Project Intelligence Dossier: project landscape, dimensions, observations, sources, findings, synthesis, warnings, status, dossier_sha256.

## Ограничения
Компилятор не собирает веб-данные автоматически, не подтверждает финансовую отчётность, рыночные доли, авторство или достоверность заявлений. Он структурирует предоставленные сведения и их ограничения.
