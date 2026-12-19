# GEN-PROD-038 — Анализ современных технологий производства

**Исходный пункт 38:** «Анализ современных технологий производства».

## Назначение
Сформировать Technology Assessment Dossier: сопоставить технологические решения с производственным контекстом проекта, оценить зрелость, возможности, требования, стоимость, влияние на качество/производительность, интеграционные усилия и риски.

## Вход
project_id, review_completed, team_member_ids; production_context (format, target_resolution, frame_rate, delivery_platforms, pipeline_constraints, budget_band, schedule_constraints); sources (source_id, title, source_type, reference, published_at, access_status, limitations, reviewed_by); technologies (technology_id, name, category, maturity, use_case, capabilities, requirements, integration_effort, cost_band, performance_impact, quality_impact, risks, limitations, evidence_ids, owner_id, recommendation); optional human decision.

Категории: capture, animation, rendering, compositing, sound, virtual_production, pipeline, ai_assisted, other. Зрелость: proven, production_ready, emerging, experimental, unknown.

## Правила
1. Все ID уникальны; владелец и рецензент входят в состав команды.
2. Метаданные источника и ограничения обязательны; доказательства ссылаются только на доступные источники.
3. Для production_ready нужен минимум один доступный источник; для proven — минимум два доступных источника. Эти пороги не заменяют пилот в целевом производственном контексте.
4. Возможности, требования, риски и ограничения технологии фиксируются явно; пустые списки рисков/ограничений не принимаются; неизвестные оценки не маскируются.
5. Emerging/experimental/unknown или неизвестные оценки переводят досье в OPEN_ANALYSIS; неполный контекст/источники — NEEDS_INPUT.
6. LOCKED устанавливается только после явного человеческого утверждения участником команды.
7. SHA-256 — контроль целостности, а не гарантия достоверности или независимости источника.

## Выход
Досье с производственным контекстом, каталогом технологий, зрелостью, доказательствами, требованиями, затратами, рисками, пробелами, рекомендациями и статусом.

## Ограничения
Компилятор не проводит бенчмарки, не проверяет лицензии и не подтверждает заявления поставщиков. Для решения необходим пилот на репрезентативном материале, проверка полного цикла и оценка юридических/информационных рисков.
