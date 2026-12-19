# GEN-PROD-037 — Анализ жанровых и визуальных тенденций

**Исходный пункт 37:** «Анализ жанровых и визуальных тенденций».

## Назначение
Сформировать Trend Intelligence Dossier по жанровым и визуальным паттернам в заданных жанре, географии, платформах и периоде. Отделить наблюдения от интерпретаций и гипотез.

## Вход
- project_id, review_completed, team_member_ids;
- scope: genre_focus, geography, platforms, time_window, sampling_method;
- sources: source_id, title, source_type, reference, published_at, access_status, scope_note, limitations, reviewed_by;
- trends: trend_id, category (genre/visual), label, description, evidence_class (observed/inferred/hypothesis), evidence_ids, confidence, prevalence, trajectory, period_comparison, limitations, creative_implication, owner_id;
- synthesis: recurring_genre_patterns, visual_language_patterns, emerging_opportunities, fatigue_or_overuse_risks, creative_recommendations, unanswered_questions;
- optional human decision.

## Правила
1. Все идентификаторы уникальны; источники, владельцы и доказательства валидны.
2. Observed требует доступные источники; high confidence требует минимум двух доступных источников. Widespread требует минимум трёх источников, но не доказывает репрезентативность выборки.
3. Ограничения каждого источника и каждой тенденции обязательны; метаданные публикации и исследовательский охват должны быть заполнены.
4. Rising/stable/declining допустимы только при observed evidence минимум из двух доступных источников с различными периодами публикации и объяснённой сопоставимостью. Иначе trajectory = unclear.
5. Inferred и hypothesis не подтверждают временную динамику и сохраняют статус OPEN_ANALYSIS.
6. Нельзя объявлять рыночную распространённость доказанной на основании нескольких удобных примеров.
7. NEEDS_INPUT — неполные данные; OPEN_ANALYSIS — есть inferred/hypothesis, неясная динамика или открытые вопросы; READY_FOR_APPROVAL — завершённая структура; LOCKED — только после человеческого утверждения.
8. SHA-256 обеспечивает целостность выходного досье, но не подтверждает истинность источников.

## Выход
Trend Intelligence Dossier с жанровыми/визуальными паттернами, источниками, уровнем уверенности, распространённостью, динамикой, творческими следствиями, пробелами и статусом.

## Ограничения
Компилятор не собирает веб-данные и не рассчитывает тренды автоматически. Он не выводит статистическую распространённость или причинность; такие выводы требуют корректного дизайна исследования и достаточной выборки.
