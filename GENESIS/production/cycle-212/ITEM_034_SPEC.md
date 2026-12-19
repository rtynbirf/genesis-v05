# GEN-PROD-034 — Изучение целевой аудитории и её особенностей восприятия

**Исходный пункт 34:** «Изучение целевой аудитории и её особенностей восприятия».

## Назначение
Сформировать доказательно ограниченный Audience Research Dossier: сегменты аудитории, их потребности и контекст просмотра, особенности внимания/понимания/эмоционального отклика/культурного контекста/предварительных знаний/доступности/мотивации/доверия, источники наблюдений, гипотезы и проектные следствия.

## Вход
- project_id, research_brief_reviewed, team_member_ids;
- research_methodology: methods, sample_description, sampling_limitations, collection_period;
- segments: segment_id, label, role (primary/secondary/excluded), description, needs, viewing_context, inclusion_rationale;
- perception_profiles: profile_id, segment_id, dimension, finding, confidence, evidence_ids, implication, limitations;
- evidence: evidence_id, evidence_type, description, source_reference, collected_by, collected_at, segment_ids, limitations;
- hypotheses: hypothesis_id, statement, segment_ids, test_method, success_signal, status, owner_id;
- synthesis: key_insights, design_implications, unanswered_questions, risks;
- optional decision: explicit human approval.

## Правила
1. IDs уникальны; сегменты и все ссылки на них валидны; primary segment обязателен.
2. Коллектор доказательства и владелец гипотезы должны входить в team roster.
3. Perception dimensions ограничены перечислением в модуле; confidence — high/medium/low/unknown.
4. Evidence types различают интервью, опрос, наблюдение, аналитику, литературу, экспертную оценку и гипотезу. Гипотеза не считается эмпирическим подтверждением.
5. Профиль восприятия ссылается на доказательства того же сегмента; для профиля требуется хотя бы одна запись, отличная от hypothesis. Гипотеза не является эмпирическим подтверждением; неизвестные/отсутствующие данные не заполняются догадками.
6. Каждая запись доказательства имеет коллектора из roster, валидную ISO-дату/дату-время, непустые ограничения и ссылку на источник, кроме явно помеченной hypothesis. Выборка, период сбора и ограничения методологии фиксируются явно; ограничения выборки обязательны для полноты.
7. Гипотезы имеют проверяемый метод, сигнал успеха и статус; незавершённые проверки дают OPEN_RESEARCH.
8. NEEDS_INPUT — нет review/обязательных входов; READY_FOR_APPROVAL — структура исследования полна и нет открытых гипотез; LOCKED — только после отдельного решения человека.

## Выход
Audience Research Dossier, сегменты, perception profiles, evidence register, hypotheses, synthesis, missing inputs, warnings, status и audience_research_sha256.

## Ограничения
Компилятор не проводит опросы, интервью, аналитику или внешний поиск; не делает статистических выводов о репрезентативности и не устанавливает психологические характеристики людей. Достоверность интерпретаций и решение об утверждении остаются за исследовательской командой.
