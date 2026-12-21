# GEN-PROD-021 — Определение ответственных за творческие и технические решения

**Исходный пункт 21:** «Определение ответственных за творческие и технические решения».

## Назначение
Создать проверяемый реестр полномочий по ключевым решениям проекта. Для каждого решения явно назначаются один accountable (A), минимум один responsible (R), а также при необходимости consulted (C) и informed (I). Участники должны ссылаться на состав команды GEN-PROD-020.

## Вход
- `project_id`;
- `team_member_ids` — ID участников из утверждаемого/актуального Team Roster;
- `decisions_reviewed` — подтверждение, что области решений рассмотрены;
- `decisions` — объекты с уникальным `decision_id`, `domain` (creative, technical, production, budget, schedule, legal, delivery, other), `description`, `accountable` (один member_id), `responsible` (список member_id), необязательными `consulted` и `informed`, `evidence`;
- `decision` — человеческая аттестация реестра.

## Правила
1. Каждый назначенный ID должен присутствовать в team_member_ids; неизвестные участники отклоняются.
2. У каждого решения ровно один accountable и минимум один responsible.
3. Один участник не может одновременно занимать две разные роли RACI в одной записи.
4. decision_id уникальны; enum домена проверяется.
5. Пустой список допустим только как NEEDS_INPUT — отсутствие записей не доказывает, что полномочия определены.
6. Evidence обязательно; алгоритм не выводит полномочия из должности или названия роли.
7. READY_FOR_APPROVAL требует decisions_reviewed=true и минимум одной полной записи.
8. LOCKED допускается только при APPROVED с approved_by и timezone-aware approved_at.

## Выход
Decision Ownership Register: item_id, algorithm_version, project_id, decisions, decision_count, accountable_assignment_count, responsible_assignment_count, status, missing_fields, warnings, approval, ownership_sha256.

## Приёмка
- Неизвестные участники, повторные ID и неверные домены отклоняются.
- Ноль или более одного A, ноль R, повтор роли в RACI запрещены.
- Непросмотренный/пустой реестр не становится готовым.
- Неполная аттестация не создаёт LOCKED.
- Хеш воспроизводим.
