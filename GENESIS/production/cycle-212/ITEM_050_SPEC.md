# GEN-PROD-050 — Передача проверенных материалов в творческую разработку

## Назначение
Преобразовать Research Package GEN-PROD-049 и библиотеку источников GEN-PROD-047 в Creative Development Input, сохранив происхождение сведений и ограничения.

## Вход
Project ID, Research Package, reference library, creative brief, creative objectives, medium, decision owner, creative lead, constraints.

## Выход
Creative Development Input с отдельными разделами verified_facts, hypotheses_and_unknowns, disputed_or_rejected_claims, reference_provenance, rights_and_attribution, transfer_summary, decision rules and SHA-256.

## Гейты
- Только READY_FOR_REVIEW Research Package без gaps и contradictions допускается к передаче.
- Все используемые ссылки должны присутствовать в reference library и иметь source_status=verified.
- FACT сохраняет scope, limitations, supporting and contradicting reference IDs.
- Гипотезы, неизвестное, спорные и отвергнутые утверждения никогда не объединяются с фактами.
- Наличие rights_record_id не означает юридического разрешения; статус остаётся RECORD_LINKED_NOT_CLEARED.
- Creative decisions and final approval remain human responsibilities.

## Ограничения
Компонент не проверяет достоверность источников, права, лицензии и авторство независимо. Он сохраняет upstream evidence and status.
