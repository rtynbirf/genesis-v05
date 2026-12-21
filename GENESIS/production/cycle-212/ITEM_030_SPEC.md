# GEN-PROD-030 — Формирование критериев завершения проекта и приёмки результата

**Исходный пункт 30:** «Формирование критериев завершения проекта и приёмки результата».

## Назначение
Определить проверяемые критерии завершения для каждого deliverable и отдельную процедуру финальной приёмки. Статус READY_FOR_ACCEPTANCE означает, что все обязательные критерии подтверждены; это ещё не означает, что уполномоченный человек принял результат.

## Вход
- project_id, acceptance_reviewed, team_member_ids;
- deliverables: deliverable_id, name, required, owner_id, evidence;
- criteria: criterion_id, deliverable_id, statement, verification_method, mandatory, evidence_required, evidence;
- evaluations: evaluation_id, criterion_id, result, reviewer_id, assessed_at, evidence, notes; для WAIVED — waived_by, waived_at, waiver_reason;
- final_acceptance: необязательный объект со status (ACCEPTED/REJECTED), accepted_by, accepted_at, evidence, notes;
- decision: аттестация самого acceptance framework.

## Правила
1. IDs уникальны; владельцы/reviewers должны присутствовать в team roster; criteria ссылаются на существующий deliverable.
2. У каждого deliverable минимум один criterion; required deliverables требуют evidence.
3. PASS при evidence_required=true требует evidence; BLOCKED требует notes.
4. WAIVED требует waived_by, timezone-aware waived_at, waiver_reason и evidence.
5. READY_FOR_ACCEPTANCE возможен только когда все mandatory criteria имеют PASS или корректно аттестованный WAIVED.
6. FAIL/BLOCKED/NOT_ASSESSED или отсутствие оценки обязательного критерия не дают READY_FOR_ACCEPTANCE.
7. Final ACCEPTED требует READY_FOR_ACCEPTANCE, accepted_by, accepted_at и evidence.
8. Пустой/нерассмотренный framework остаётся NEEDS_INPUT; LOCKED требует отдельного APPROVED framework.

## Выход
Completion & Acceptance Manifest: deliverables, criteria, evaluations, completion_state, acceptance_status, counts, status, missing_fields, warnings, approval и `acceptance_manifest_sha256`.

## Ограничения
Модуль не подтверждает полномочия подписанта и не проверяет содержимое evidence. Framework approval, quality gate PASS и финальная приёмка — три разных состояния.
