# GEN-PROD-015 — Определение производственного метода: 2D, 3D, stop-motion, hybrid, motion graphics или смешанная технология

**Source item:** 15  
**Stage:** 1 — Формирование проекта и производственной стратегии  
**Work package:** WP01  
**Disposition:** IMPLEMENTED (human decision remains a mandatory gate)  
**Module:** `item_015_production_method.py`  
**Tests:** `test_item_015.py`

## Purpose

Преобразовать явно принятое продюсером/режиссёром решение о производственном методе в типизированный, воспроизводимый Production Method Profile. Компилятор проверяет полноту и внутреннюю согласованность решения, но не выбирает технологию вместо человека и не выводит её из бюджета, жанра или доступных инструментов.

## Trigger and inputs

Вход — Project Brief JSON:

- `project_id`: стабильный непустой идентификатор проекта;
- `production_method.primary`: одно из `2d`, `3d`, `stop_motion`, `hybrid`, `motion_graphics`, `mixed`;
- `production_method.components`: для `hybrid` и `mixed` — не менее двух различных конкретных технологий из `2d`, `3d`, `stop_motion`, `motion_graphics`;
- `production_method.composition_mode`: `integrated` для hybrid или `sequence_based` для mixed;
- `production_method.rationale`: обоснование выбора;
- `production_method.constraints`: необязательный список известных ограничений;
- `decision`: отдельная человеческая аттестация APPROVED с `approved_by` и ISO-8601 `approved_at`.

## Decision rules

1. Не подставлять технологию по умолчанию и не угадывать её по другим полям Project Brief.
2. Отсутствие primary, rationale или обязательных компонентов даёт `NEEDS_INPUT`.
3. Неизвестная технология, повтор компонентов, некорректный состав hybrid/mixed или несовместимый composition_mode отклоняются с ValueError.
4. `hybrid` означает интегрированное сочетание технологий внутри общей сцены/шота/элемента; `mixed` означает распределённое применение технологий по разным последовательностям/частям продукта. Эти режимы не взаимозаменяемы.
5. Полный профиль без решения человека получает `READY_FOR_APPROVAL`.
6. `LOCKED` возможен только при явном APPROVED, непустом approved_by и корректном timezone-aware ISO-8601 approved_at.
7. Машина фиксирует аттестацию, но не подтверждает личность подписанта и не утверждает решение от его имени.

## Outputs

Production Method Profile содержит item_id, algorithm_version, project_id, status, primary, components, composition_mode, rationale, constraints, missing_fields, validation_errors, warnings, approval, profile_sha256.

## Failure and recovery

- Missing input: вернуть NEEDS_INPUT и перечислить точные поля; после дополнения повторить компиляцию.
- Invalid enum/shape/combination: fail closed через ValueError; не создавать частичный утверждённый профиль.
- Missing/invalid approval: оставить READY_FOR_APPROVAL либо отклонить некорректную аттестацию; не повышать статус.
- Changed method after LOCKED: требуется отдельный Change Request и повторное утверждение; этот алгоритм не перезаписывает историю предыдущего решения.

## Acceptance

- Все шесть исходных вариантов распознаются без подмены.
- Hybrid и mixed требуют минимум две различные конкретные технологии и разные режимы композиции.
- Неполные данные не блокируют производство как будто решение принято.
- Машина не выбирает метод самостоятельно.
- Некорректные значения, повтор компонентов и неверная временная зона отклоняются.
- APPROVED без личности или времени не блокирует профиль.
- Повтор одинакового входа даёт одинаковый SHA-256.
- Результат с корректной человеческой аттестацией получает LOCKED.

## Dependencies

Consumes Project Brief and item GEN-PROD-001 (project type), GEN-PROD-002 (purpose), GEN-PROD-003 (audience), GEN-PROD-004 (age group), GEN-PROD-007 (genre) as context only. Those inputs do not authorize the algorithm to infer or choose the production method. Produces a production-method decision artifact for downstream planning, budgeting, staffing, asset and pipeline design.
