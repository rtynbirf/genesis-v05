# GEN-PROD-029 — Создание системы регистрации изменений и производственных решений

**Исходный пункт 29:** «Создание системы регистрации изменений и производственных решений».

## Назначение
Создать append-only журнал изменений и решений с причинными ссылками, последовательностью, доказательствами и детерминированной hash-chain. Журнал фиксирует историю, но не доказывает личность автора и не заменяет цифровую подпись.

## Вход
- project_id, change_log_reviewed, team_member_ids;
- events: event_id, sequence, event_type, subject_type, subject_id, summary, rationale, actor_id, occurred_at, impact_areas (scope/schedule/budget/resources/quality/risk/technical/creative/legal/delivery/security/operations/other), state, causal_parent_ids, supersedes_event_id, evidence; для state=approved — approved_by и approved_at;
- decision: человеческая аттестация журнала.

Event types: change_request, decision, approval, rejection, implementation, review, rollback, exception. States: proposed, approved, rejected, implemented, rolled_back, recorded.

## Правила
1. Event IDs уникальны; sequence — положительные уникальные целые числа, непрерывные от 1.
2. actor_id и все указанные участники должны существовать в team roster.
3. Causal parents и supersedes_event_id должны ссылаться только на более ранние события; неизвестные/будущие ссылки запрещены.
4. occurred_at и approved_at должны быть timezone-aware ISO-8601.
5. Каждое событие требует impact_areas и evidence.
6. state=approved требует approved_by и approved_at.
7. События сортируются по sequence; каждый hash включает предыдущий event hash. Любое изменение события меняет последующие хеши.
8. Пустой/нерассмотренный журнал остаётся NEEDS_INPUT; LOCKED требует отдельного APPROVED журнала.

## Выход
Change Decision Ledger: упорядоченные события с previous_event_hash/event_hash, causal graph, counts, ledger_head_hash, status, missing_fields, warnings, approval и `ledger_sha256`.

## Ограничения
Hash-chain обнаруживает изменение относительно сохранённого доверенного head, но сам по себе не подтверждает происхождение, личность автора или истинность evidence. Модуль не подписывает события и не синхронизирует внешние системы.
