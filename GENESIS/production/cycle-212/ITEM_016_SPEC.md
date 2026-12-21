# GEN-PROD-016 — Определение визуального и повествовательного масштаба

**Source item:** 16  
**Stage:** 1 — Формирование проекта и производственной стратегии  
**Work package:** WP01  
**Disposition:** IMPLEMENTED (human decision remains a mandatory gate)  
**Module:** `item_016_scale_profile.py`  
**Tests:** `test_item_016.py`  
**Example:** `examples/item_016_scale_brief.json`

## Purpose

Сформировать типизированный Scale Brief, который отдельно фиксирует визуальный охват постановки и масштаб повествования. Компилятор проверяет полноту и согласованность явного решения, но не выбирает художественный масштаб вместо режиссёра/продюсера и не выводит его из жанра, бюджета, продолжительности, технических характеристик или производственного метода.

## Input contract

Project Brief JSON:

- `project_id`: стабильный непустой идентификатор.
- `scale.visual`: `intimate | local | regional | global | cosmic`.
- `scale.narrative`: `moment | short_form | feature | episodic | multi_season | franchise`.
- `scale.visual_scope`: конкретное описание пространства, ключевых сред и визуального охвата.
- `scale.narrative_scope`: описание временного, событийного и персонажного охвата.
- `scale.rationale`: обоснование выбранного масштаба.
- `scale.constraints`: необязательный список явно известных ограничений.
- `decision`: необязательная человеческая аттестация `APPROVED`, `PENDING` или `REJECTED`; APPROVED требует непустые `approved_by` и timezone-aware ISO-8601 `approved_at`.

Enum — рабочая классификация GENESIS, а не утверждение о внешнем индустриальном стандарте. Текстовые scope-поля сохраняют конкретику, которую невозможно выразить одним enum.

## Decision rules

1. Визуальный и повествовательный масштабы — независимые измерения; алгоритм не требует искусственной корреляции между ними.
2. Отсутствие обязательного поля даёт `NEEDS_INPUT` и перечисляет точные пути.
3. Неизвестные поля и enum отклоняются с `ValueError` (fail closed).
4. Ограничения сохраняются только из явно переданного списка; неизвестные ограничения не изобретаются.
5. Полный профиль без утверждения получает `READY_FOR_APPROVAL`.
6. `LOCKED` возможен только при полном профиле и явной аттестации APPROVED с непустым `approved_by` и timezone-aware ISO-8601 `approved_at`.
7. `identity_verified` всегда false: наличие имени подписанта не доказывает личность.
8. Компилятор не вычисляет соответствие масштаба бюджету, срокам или численности команды — это отдельные производственные решения.
9. Изменение LOCKED-профиля требует отдельного Change Request и повторного утверждения.

## Output contract

Scale Brief содержит `item_id`, `algorithm_version`, `project_id`, `visual_scale`, `narrative_scale`, `visual_scope`, `narrative_scope`, `rationale`, `constraints`, `status`, `missing_fields`, `warnings`, `requires_human_approval`, необязательную `approval` и `profile_sha256`.

Хеш SHA-256 рассчитывается по каноническому JSON профиля до добавления поля `profile_sha256`.

## Failure and retry

- Неполные поля: дополнить Project Brief и повторить компиляцию; не трактовать NEEDS_INPUT как принятое решение.
- Неверный enum/тип/структура: fail closed; исправить вход и повторить.
- Некорректная аттестация: исправить реквизиты; профиль не переводится в LOCKED.
- PENDING/REJECTED: оставить READY_FOR_APPROVAL и записать предупреждение.
- Изменение после LOCKED: новый Change Request, новая версия brief и повторное утверждение.

## Acceptance

- Все допустимые enum принимаются; неизвестные enum отклоняются.
- Неполные описания блокируют READY_FOR_APPROVAL.
- Визуальный и повествовательный масштабы хранятся отдельно.
- Без человеческого утверждения профиль не LOCKED.
- Некорректная дата утверждения отклоняется.
- Одинаковый вход даёт одинаковый SHA-256.
- Алгоритм не подменяет масштаб выводами из бюджета, жанра или иных полей.
- CLI возвращает код 2 для ошибочного JSON/контракта и JSON-профиль для корректного входа.

## Dependencies

Consumes Project Brief and contextual outputs from GEN-PROD-001–015. Those outputs may inform a human decision but must not silently fill scale fields. Produces a Scale Brief for concept, story, visual development, breakdown, budgeting and production planning.
