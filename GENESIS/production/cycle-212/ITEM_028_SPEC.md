# GEN-PROD-028 — Создание системы контроля качества

**Исходный пункт 28:** «Создание системы контроля качества».

## Назначение
Сформировать проверяемую систему качества: критерии, методы проверки, критичность, владельцев, контрольные gates и результаты оценок с evidence. План качества и фактический PASS — разные состояния; отсутствие проверки никогда не означает успешную проверку.

## Вход
- project_id, quality_system_reviewed, team_member_ids;
- criteria: criterion_id, domain, description, verification_method, acceptance_condition, severity, owner_id, mandatory, evidence_required, evidence;
- gates: gate_id, name, applies_to, criterion_ids, owner_id, min_passed, failure_action, evidence;
- assessments: assessment_id, gate_id, criterion_id, result, reviewer_id, assessed_at, evidence, notes;
- decision: человеческая аттестация плана качества.

Домены: technical, visual, audio, narrative, accessibility, localization, delivery, security, legal, other. Severity: blocker, major, minor, info. Results: PASS, FAIL, BLOCKED, NOT_RUN. Failure action: BLOCK, REWORK, ESCALATE, WAIVER_REQUIRES_APPROVAL.

## Правила
1. IDs уникальны; ссылки на criteria, gates и team members должны разрешаться.
2. Каждый gate ссылается минимум на один criterion; min_passed находится от 1 до количества критериев gate.
3. Assessment reviewer должен быть в team roster; timestamp должен быть timezone-aware.
4. PASS/FAIL при evidence_required=true требует evidence; BLOCKED требует notes.
5. Gate PASS возможен только при PASS всех mandatory criteria и достижении min_passed.
6. Отсутствие assessment даёт NOT_ASSESSED, а не PASS.
7. Нерассмотренный или неполный план остаётся NEEDS_INPUT; LOCKED требует отдельного APPROVED.
8. Компилятор не запускает тесты и не подтверждает истинность приложенных evidence.

## Выход
Quality System Manifest: criteria, gates с вычисленным execution_state, assessments, counts, status, missing_fields, warnings, approval и `quality_system_sha256`.

## Ограничения
План контроля качества может быть READY_FOR_APPROVAL при ещё не выполненных проверках. Этот статус не равен quality gate PASS или выпуску материала.
