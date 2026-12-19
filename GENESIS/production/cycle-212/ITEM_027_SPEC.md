# GEN-PROD-027 — Создание правил утверждения материалов

**Исходный пункт 27:** «Создание правил утверждения материалов».

## Назначение
Зафиксировать проверяемые правила review/approval материалов: применимость, reviewers, approvers, кворум, обязательные evidence/checks и разделение обязанностей. Реестр задаёт политику, но не выполняет фактическое утверждение материалов.

## Вход
- project_id, approval_rules_reviewed, team_member_ids;
- policies: policy_id, applies_to, owner_id, reviewer_ids, approver_ids, min_approvals, separation_of_duties, required_evidence, required_checks, rejection_requires_reason, evidence;
- decision: человеческая аттестация набора правил.

Категории: source, working, approved, delivery, archive.

## Правила
1. Policy ID и область применимости уникальны; все участники должны существовать в team roster.
2. У каждой политики минимум один reviewer и один approver; кворум от 1 до числа назначенных approvers.
3. При separation_of_duties=true reviewer и approver не могут быть одним лицом.
4. Обязательные evidence/checks, owner и evidence самой политики обязательны.
5. Пустой/нерассмотренный набор правил остаётся NEEDS_INPUT.
6. LOCKED допускается только при APPROVED с approved_by и timezone-aware approved_at.

## Ограничения
Компилятор не запускает review, не подтверждает личность reviewer/approver и не меняет статус материалов.

## Acceptance
Неизвестные/повторные ID, категории и участники; нулевой reviewer/approver; некорректный кворум; нарушение separation of duties; отсутствие evidence/checks/owner — отклоняются или блокируют готовность. Hash не зависит от порядка входных политик.
