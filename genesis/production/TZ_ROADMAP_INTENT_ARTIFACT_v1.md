# ТЗ и дорожная карта GENESIS — Intent → Artifact (CORE spine)

**Версия:** 1.0  
**Дата:** 2026-12-21  
**Ветка:** `feat/intent-to-artifact-runtime`  
**Принцип:** качество над количеством. 1585 позиций каталога — карта покрытия, не чек-лист исполнения.

---

## 1. Цель

Построить **доказуемый** контур:

```text
НАМЕРЕНИЕ (Intent) → ПЛАН (CORE processes + gates)
  → ИСПОЛНЕНИЕ (capability-bound DAG)
  → АРТЕФАКТЫ (content-addressed, resume-safe)
  → ПРИЁМКА (evidence + PASS/PARTIAL/FAIL)
```

Конечный продуктовый горизонт: человек задаёт намерение — система производит **проверенный** результат (в т.ч. мультфильм).  
Ближайший инженерный горизонт: **работающий runtime + CORE-реестр + ворота**, без параллельных движков и без обхода PAUSE производства «А ПОЧЕМУ?».

---

## 2. Нецели (явный отказ)

| Не делать | Почему |
|-----------|--------|
| Второй DAG / второй runtime рядом с Intent Runtime | Конкурирующие spine ломают приёмку |
| Исполнять все 1585 пунктов по порядку | Плоский список не операционализируем |
| Обход PRODUCTION PAUSE «А ПОЧЕМУ?» | Решение РШ-027; экспериментальный runtime не трогает production materials |
| Самовольное изменение INT-owned оркестратора / Pentad | Разделение владения |
| Объявлять PASS без evidence и тестов | Нарушение Quality-over-Quantity |

---

## 3. Что уже реализовано (факт на ветке)

| Компонент | Путь | Статус |
|-----------|------|--------|
| Intent → Artifact runtime | `intent_runtime.py` | Работает |
| Тесты runtime | `test_intent_runtime.py` | 21 OK |
| Journal + fsync | append-only JSONL | Работает |
| Resume + anti-tamper | artifact store + hash | Работает |
| Parallel frontiers + ThreadPool | in-wave concurrent | Работает |
| Schema gate `genesis.intent.v1` | fail-closed | Работает |
| Per-task timeout + `duration_ms` | fail-closed | Работает |
| Binary blobs (media foundation) | `blobs/aa/hash` | Работает |
| CORE process registry | `genesis/production/process_registry_core.json` | Работает |
| Plan validation + intent skeleton | `process_registry.py` | Работает |
| Тесты registry | `test_process_registry.py` | 16 OK |
| Gate decision records (B1–B3) | `gate_capability.py` + `process_registry.py` | Работает, fail-closed |
| CORE capabilities (C1–C3) | `core.charter` / `core.story` / `core.storyboard` / `core.animatic` | Работают |
| Previs QC + runtime e2e | `previs_qc.py`, `test_previs_qc.py`, `test_previs_runtime.py` | 12+3 OK |
| QC с числами (D1, D3) | `qc_capability.py`, `genesis/production/qc_registry_core.json` | Работает |
| **Media probes (D2)** | `media_probe.py` — stdlib signatures + WAVE + optional ffprobe | Работает |
| **Fixture producer (E-lite)** | `media_synth_capability.py` (`core.synth_wav`) | Работает, fixture-only |
| **Independent media QC (E-lite)** | `media_qc_capability.py` (`core.media_qc`): hash/сигнатура/claims-vs-probe | Работает, fail-closed |
| **QC-VERF/QC-INTG/QC-MEDIA пороги** | `qc_registry_core.json` + `when`/SKIP | Работает |
| **Вертикальный срез с воротами (E3-lite)** | `examples/intent_media_vertical.json` → G13/G14 PASS | Работает e2e |
| **Тесты среза** | `test_media_vertical.py` | 15 OK |
| **Итого тестов** | 7 модулей | **101 OK** |

Канонический spine: **PR Intent→Artifact Runtime** на ветке `feat/intent-to-artifact-runtime`.  
Параллельные прототипы runtime (другие PR) — SUPERSEDED относительно этого spine, если не слиты и не перенесены сюда.

---

## 4. Архитектурные правила (обязательные)

1. **Один spine исполнения** — `IntentRuntime` + зарегистрированные capabilities.
2. **Иерархические ID процессов** — `DEV.charter`, `PRE.animatic`, … Не использовать 1…1585 как primary key.
3. **Профиль CORE** — минимальный исполняемый контур; STANDARD/FULL — расширение реестра, не замена runtime.
4. **Ворота = контракт** — entry evidence, decision (`APPROVED` / `REJECTED` / `NEEDS_REVISION`), owner (роль/агент), rework path.
5. **Процесс выполнен** только при: артефакт + hash + acceptance + (для gate) decision record.
6. **Producer ≠ Verifier** — проверяющий не тот же capability/роль, что производитель (по мере появления QA-capabilities).
7. **Pause production** — любые handlers, пишущие в production tree «А ПОЧЕМУ?», запрещены до снятия блокировки.

---

## 5. CORE-контур (текущий реестр)

```text
DEV.charter  → G01 Project Approval
DEV.story    → G02 Story Approval
PRE.storyboard ┐
PRE.animatic   ┴→ G05 Storyboard & Animatic Approval
POST.master  → G13 Final Master Approval
QC.report    → G14 QC Approval
```

Машиночитаемый источник: `genesis/production/process_registry_core.json`  
Валидация плана: `ProcessRegistry.validate_plan([...])`  
Скелет intent: `ProcessRegistry.intent_skeleton([...])`

---

## 6. Дорожная карта (приоритет)

### Фаза A — Закрепить spine (сейчас → +1 инкремент)

| ID | Задача | Критерий приёмки |
|----|--------|------------------|
| A1 | Держать 24+ тестов зелёными на exact HEAD | CI / локальный `unittest` PASS |
| A2 | Не плодить альтернативные `*runtime*.py` | Один модуль исполнения |
| A3 | Документ TZ/roadmap в репо (этот файл) | Закоммичен на spine-ветке |

### Фаза B — Gate decision records

| ID | Задача | Критерий приёмки |
|----|--------|------------------|
| B1 | Capability / тип артефакта `gate.decision` | JSON: gate_id, decision, evidence_hashes, at |
| B2 | Нельзя объявить process ACCEPTED без required gate evidence (опция профиля) | Тест fail-closed |
| B3 | Rework path: `NEEDS_REVISION` → dependent tasks BLOCKED until re-run | Тест |

### Фаза C — Реальные CORE capabilities (не placeholder)

| ID | Задача | Критерий приёмки |
|----|--------|------------------|
| C1 | `prod.charter.emit` — структурированный charter из intent inputs | acceptance keys |
| C2 | `prod.story.emit` — outline + screenplay stub (текст/JSON) | acceptance keys |
| C3 | `prod.storyboard.emit` / `prod.animatic.emit` — метаданные пакета + optional blob | hash + meta |
| C4 | Убрать зависимость skeleton от голого `core.emit` для CORE plan | registry → named capabilities |

*Не подключать генерацию «А ПОЧЕМУ?» production assets до снятия PAUSE.*

### Фаза D — QC с числами

| ID | Задача | Критерий приёмки |
|----|--------|------------------|
| D1 | QC registry (ID проверки → метрика → порог → действие) | JSON + loader |
| D2 | Автопроверки медиа через stdlib/ffprobe *когда* есть blob | PASS/FAIL с reason |
| D3 | `QC.report` собирает список checks + overall verdict | артефакт qc_report |

Примеры порогов (зафиксировать в QC registry, не в прозе):
- video: width/height/fps из probe
- audio: наличие дорожки; позже LUFS target по профилю доставки
- integrity: missing frames, zero-byte files

### Фаза E — Медиа-путь (после/вне PAUSE)

| ID | Задача | Критерий приёмки |
|----|--------|------------------|
| E1 | Тонкий adapter к *существующему* `real_video_engine` **без** записи в paused production tree | unit/integration на fixture |
| E2 | Capability выдаёт blob (mp4/wav) в content-addressed store | resume + tamper tests |
| E3 | Vertical slice: synthetic intent → master blob → QC thresholds → G13/G14 | один PASS e2e на fixture |

### Фаза F — Интеграция экосистемы (аддитивно)

| ID | Задача | Правило |
|----|--------|--------|
| F1 | Инвентаризация интерфейсов task-graph / polymath-gen / assembly-protocol | Только контракты + owners, без rewrite |
| F2 | Capability allowlist из registry (machine-readable) | fail-closed unregistered |
| F3 | Сопоставление G0–G7 (если есть в репо) ↔ G01–G16 CORE gates | один JSON mapping |

---

## 7. Definition of Done (пакет / PR)

Пакет считается **ACCEPTED** только если:

1. Изменён исходный код (не только markdown).
2. Тесты добавлены/обновлены и зелёные.
3. Нет записи generated state в чужие worker-ветки.
4. Нет второго runtime.
5. Evidence: commit SHA + список тестов + (для gate) decision record.
6. Не объявлен production release «А ПОЧЕМУ?» без снятия PAUSE.

---

## 8. Роли (минимум для агентов)

| Роль | Ответственность |
|------|-----------------|
| **Director (INT)** | Оркестратор, разблокировки CI/Pentad, acceptance |
| **Worker (WP\*)** | Вертикальный срез по issue, код + тесты |
| **QA (независимый)** | Приёмка evidence, не автор кода пакета |
| **Runtime spine owner** | `intent_runtime.py` + `process_registry*` — единый контур |

---

## 9. Связь с каталогом 1585

| Каталог 1585 | GENESIS runtime |
|--------------|-----------------|
| Полная карта студийных практик | Coverage map |
| Иерархия DEV/PRE/POST/QC + gates | `process_registry_core.json` |
| Спецификация «вход/выход/приёмка» | Intent task + acceptance + artifact hash |
| Параллельность стадий | `parallel_frontiers` + ThreadPool |
| Итерации / rework | Gate `NEEDS_REVISION` + blocked dependents (фаза B) |

Расширение STANDARD/FULL = **новые записи в registry**, не раздувание плоского списка в runtime.

---

## 10. Ближайший конкретный инкремент (после этого документа)

1. ~~B1–B2~~ — выполнено (gate decision records + fail-closed evidence).
2. ~~C1–C2~~ — выполнено (charter/story/storyboard/animatic capabilities).
3. ~~D2 + E-lite~~ — выполнено: `media_probe.py` (probe без доверия к производителю),
   `core.synth_wav` (fixture-only), `core.media_qc` (hash/сигнатура/claims-vs-probe),
   вертикальный срез `examples/intent_media_vertical.json` → G13/G14 PASS e2e.
4. **Далее (приоритет)**: E1 — тонкий read-only adapter к существующему
   `real_video_engine.py` на fixture (без записи в paused production tree);
   F1 — инвентаризация интерфейсов task-graph/polymath-gen; реальная генерация
   медиа — только после снятия PAUSE (РШ-027).
5. Держать CI/локальные тесты зелёными на каждом SHA (сейчас 101 OK).

---

## 11. Ссылки на код

- Runtime: `intent_runtime.py`
- Registry: `process_registry.py`
- CORE data: `genesis/production/process_registry_core.json`
- Tests: `test_intent_runtime.py`, `test_process_registry.py`
- Intent example: `examples/intent_minimal.json`

---

**Итог одной строкой:** не строим завод из 1585 галочек — строим проверяемый Intent→Artifact spine с CORE-планом, воротами и evidence; медиа и сериал «А ПОЧЕМУ?» — только после разблокировки и на том же spine.
