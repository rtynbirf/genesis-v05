# AAPS-MI-020 — Семантическая оценка сквозных производственных процессов (SRC-POS-1561..1585)

**Дата:** 2026-12-18  
**Статус:** FIRST-PASS ASSESSMENT / PROPOSAL ONLY / NOT IMPLEMENTED  
**Проверенная ветка на момент партии:** cd5c7f4a969f35b02942aeb41fe2d1ddd90617ea  
**Исходные позиции:** 25 cross-cutting processes, строки 1833–1857  
**Общий результат source-position assessment ledger:** 55/1,585 assessed; 1,530 remain unassessed.

## 1. Результат партии

Оценены все 25 сквозных процессов SRC-POS-1561..SRC-POS-1585. Они не являются дополнительными последовательными стадиями: это функции, которые пересекают несколько производственных доменов.

Вместе с первой партией Stage 1 ledger содержит 55 уникальных source-position assessments:
- Stage 1: SRC-POS-0001..0030 — 30 записей;
- cross-cutting: SRC-POS-1561..1585 — 25 записей;
- остальные 1,530 позиций остаются без semantic assessment.

Все 55 записей остаются NOT_IMPLEMENTED_BY_THIS_ASSESSMENT / ASSESSMENT_PROPOSAL_ONLY. Исходный source registry не изменён и продолжает маркировать все 1,585 позиций как UNASSESSED/UNASSIGNED.

## 2. Сводка cross-cutting batch

| Disposition | Count |
|---|---:|
| retain | 13 |
| transform | 10 |
| test | 2 |

| Applicability | Count |
|---|---:|
| CORE | 19 |
| CONDITIONAL | 6 |

| Ownership/reuse state | Count |
|---|---:|
| EXISTING_OWNER | 12 |
| PARTIAL | 11 |
| GAP_UNVERIFIED | 2 |

## 3. Найденные владельцы и границы повторного использования

### Уже существующие механизмы — не дублировать

- **Story continuity / character identity / style / visual bible:** GENESIS владеет screenplay, episode records, CHARACTER_BIBLE, VISUAL_BIBLE, production decisions и конкретным project canon. AAPS связывает эти артефакты и изменения, но не создаёт вторую character bible.
- **Asset and version management:** GENESIS имеет IMAGE_INVENTORY, production asset tree, release manifests и SHA-256 checksums; Git сохраняет историю. AAPS может добавить cross-project lineage, но не generic asset manager или version-control engine.
- **QA and technical validation:** GENESIS G0–G7 и production validation workflow являются project-level владельцами; AAPS quality coverage и evidence verifier обеспечивают межсистемную видимость. Второй QA engine не нужен.
- **Change and documentation management:** GENESIS DECISIONS_LOG / ISSUES_LOG, AAPS ADRs/research и Git history уже сохраняют изменения и решения.
- **Dependency management:** COMMONS TaskGraph остаётся владельцем generic graph mathematics; AAPS dependency graph и adapter — read-only/provenance layer. Это не разрешение на выполнение и не основание строить второй DAG solver.
- **Approval and human signoff:** GENESIS G0–G7 различает технический PASS и человеческую приёмку; AAPS может маршрутизировать полномочия, но не заменять владельца решения.
- **Regression and reporting:** существующие GENESIS/AAPS CI, validators, QC reports, release manifests и read-only snapshots покрывают значительную часть этих функций.

### Частично покрытые области

- Story continuity и production tracking существуют в проектных документах и manifests, но полноценная событийная модель между несколькими владельцами не подтверждена.
- Asset management работает внутри проекта; cross-project asset catalog, lifecycle, retention и external storage contracts не доказаны.
- Risk management представлен failure modes, retry classes, safety cards и issue logs, но единого живого risk register между владельцами нет.
- Feedback есть в review reports, G6 acceptance и issue tracking; универсальный feedback intake/triage не подтверждён.
- Production knowledge существует в research, ADRs и проектных документах; сквозной retrieval/learning loop ещё не доказан.
- Cost, schedule и rights представлены частично в целевых контрактах и gate inputs, но нет проверенного общего cost ledger, live capacity scheduler или полного rights-clearance ledger.

### Неподтверждённые механизмы

**Backup/recovery.** В просмотренном дереве не обнаружена доказанная система резервного копирования и восстановления всех production assets. Git, checksums и manifests сами по себе не доказывают restore capability. Нужен реальный тест восстановления.

**Runtime performance monitoring.** Исследование производительности rigging не является telemetry render queue, GPU, compute services или job retries. Для пилота нужно собирать job duration, queue wait, resource use и retry count.

Эти области получили GAP_UNVERIFIED и disposition test. Это означает «нужна проверка», а не утверждение, что механизм нигде не существует.

## 4. Архитектурные выводы

1. Сквозные процессы — это capability/contracts и источники событий, а не 25 дополнительных обязательных этапов.
2. Один и тот же термин «управление» не означает один универсальный subsystem. Владелец и доказательство зависят от типа артефакта.
3. TaskGraph, production state, artifact provenance, approval records и reporting projections — разные типы данных. Не сводить их в один граф без типизированных отношений.
4. Backup, recovery, cost, schedule и performance должны быть подтверждены измерениями пилота, а не объявлены реализованными на основании документации.
5. Существующие две визуальные линии GENESIS сохраняются как параллельные источники канона до явного решения владельца; AAPS не сливает их автоматически.

## 5. Следующая работа

Следующий приоритетный набор для реального animation pilot — позиции о персонажах и acting/interaction: Stage 8 (SRC-POS-0171..0212) и Stage 28–32 (SRC-POS-0629..0744). Эти позиции важны для доказательства движения, поведения, контакта и непрерывности персонажей. Stage 2 research (SRC-POS-0031..0050) остаётся отдельной необходимой веткой исследования и может оцениваться параллельно.

Это приоритет исследовательского аудита, не хронологическая схема производства. Все маршруты и альтернативы остаются открытыми.

---
**Authority boundary:** this batch records first-pass assessments only. It does not create mandatory cross-cutting phases, modify the source registry, approve production policies, authorize execution or transfer GENESIS ownership.


## Progress addendum (2026-12-18)

Stage 2 research positions SRC-POS-0031..0050 have now also been assessed (20 records). The cumulative source-position ledger is 75/1,585, with 1,510 remaining. The next pilot-relevant clusters are Stage 8 character definition and Stages 28–32 (intention, key poses, in-betweens, audio analysis and relative character positioning); see [AAPS-MI-021](AAPS-MI-021_stage_2_research_semantic_assessment_batch_001.md).
