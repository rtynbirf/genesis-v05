# GEN-PROD-068 — Формирование Concept Package.

## Назначение
Собрать каноническую машиночитаемую правду выбранной концепции: выбранный вариант целиком, полную SHA-256 линейку до синопсиса и Acceptance Contract, замороженный ДО начала производства (frozen_before_production=true).

## Вход
Concept Selection Record GEN-PROD-067 с SHA-256; все пять Gate Records GEN-PROD-062..066; packaged_by; packaged_on (реальная дата ISO); acceptance_contract {duration_range_seconds [60,120], resolution 3840x2160, rights_clean true, max_retry_budget_per_shot 1..3}.

## Выход
Concept Package: concept_id (детерминированно {project_id}-CONCEPT-{variant_id}), выбранный вариант, lineage (059→060→061→врата→067), frozen_acceptance_contract c жёсткими ограничениями среза V1, структурой врат L0-L3 и судейской коллегией (min_distinct_model_families=3, self_preference_bias_elimination=true); package_status=ASSEMBLED_PENDING_APPROVAL; approval_status=NOT_APPROVED; собственный concept_package_sha256.

## Инварианты
- Контракт приёмки замораживается здесь и не может быть ослаблен после старта производства.
- WAIVED-врата записываются с причиной и полномочным лицом, никогда не молча.
- Concept Package не является утверждением: утверждение — отдельный человеческий врата GEN-PROD-069.
- После утверждения хеш пакета становится concept_package_ref для GEN-PROD-070.

## Ограничения
Жёсткие значения среза V1 фиксированы: 60-120 с, 3840x2160, права чисты, бюджет ретраев шота <= 3. Сборка пакета не создаёт новых творческих фактов и не меняет доказательства.
