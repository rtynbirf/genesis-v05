# GEN-PROD-050 — Передача проверенных материалов в творческую разработку

## Назначение
Формализовать передачу Research Package от исследовательской функции к творческому руководителю и команде разработки. Пакет сохраняет контекст, выводы, возможности, ограничения и нерешённые вопросы.

## Входной контракт
Обязательны project_id, handoff_id, version, prepared_on, prepared_by, team_member_ids, recipients, research_package_id, creative_brief, key_findings, creative_opportunities, constraints, open_questions, deliverables, handoff_checklist.
Recipient: role + member_id (участник team_member_ids).
Checklist item: текст или объект {id, description, completed}.
Approvals: creative_lead_approved, research_lead_approved, decision_ref.

## Правила
- Проверяются обязательные поля, получатели, структура брифа, списки выводов и ограничений.
- Возможности, deliverables и checklist не могут быть пустыми.
- Незавершённые пункты checklist дают предупреждение и блокируют статус READY_FOR_HANDOFF.
- Статус HANDED_OFF устанавливается только при завершённом checklist и явном одобрении исследовательского и творческого руководителей с decision_ref.
- Вычисляется детерминированный SHA-256 содержимого передачи.
- Нерешённые вопросы передаются явно, а не теряются при переходе между функциями.

## Ограничения
Компилятор не читает автоматически GEN-PROD-049 и не проверяет достоверность приложенных выводов или лицензий. research_package_id и ссылки на артефакты должны быть предоставлены интегратором; фактическая передача файлов и уведомление исполнителей выполняются внешним workflow.
