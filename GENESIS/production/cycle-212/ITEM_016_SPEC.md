# GEN-PROD-016 — Определение визуального и повествовательного масштаба

**Исходный пункт 16:** «Определение визуального и повествовательного масштаба».

## Назначение
Сформировать согласованный Scale Brief, который отдельно фиксирует визуальный охват постановки и масштаб повествования. Алгоритм не выбирает художественный масштаб вместо режиссёра/продюсера и не выводит его из бюджета или жанра.

## Модель данных
В Project Brief передаются:
- `project_id`;
- `scale.visual`: `intimate`, `local`, `regional`, `global`, `cosmic`;
- `scale.narrative`: `moment`, `short_form`, `feature`, `episodic`, `multi_season`, `franchise`;
- `scale.visual_scope`: конкретное описание пространства/количества ключевых сред и объектов;
- `scale.narrative_scope`: описание временного, событийного и персонажного охвата;
- `scale.rationale`: обоснование;
- `scale.constraints`: ограничения;
- `decision`: человеческая аттестация.

Указанные enum — рабочая классификация GENESIS, а не утверждение о внешнем индустриальном стандарте.

## Алгоритм
1. Проверить project_id и структуру scale.
2. Проверить значения visual и narrative по enum.
3. Проверить непустые описания visual_scope, narrative_scope и rationale.
4. Сохранить constraints без добавления неподтверждённых ограничений.
5. Если обязательные поля отсутствуют — NEEDS_INPUT.
6. Полный профиль без утверждения — READY_FOR_APPROVAL.
7. LOCKED допускается только при APPROVED, непустом approved_by и timezone-aware ISO-8601 approved_at.
8. Не вычислять автоматически соответствие масштаба бюджету, срокам или численности команды: это отдельные производственные пункты.

## Выход
Scale Brief: item_id, algorithm_version, project_id, visual_scale, narrative_scale, visual_scope, narrative_scope, rationale, constraints, status, missing_fields, warnings, approval, profile_sha256.

## Приёмка
- Неизвестные enum отклоняются.
- Неполные описания блокируют READY_FOR_APPROVAL.
- Разные измерения визуального и повествовательного масштаба сохраняются отдельно.
- Без человеческого утверждения профиль не LOCKED.
- Некорректная дата утверждения отклоняется.
- SHA-256 воспроизводим для одинакового входа.
