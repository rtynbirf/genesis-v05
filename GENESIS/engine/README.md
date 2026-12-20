# GENESIS ENGINE v3.0.0 — работающий автомат производственного цикла

Не документация, а исполнимая система: семь компонентов цикла
(INTENT → DECOMPOSITION → ORCHESTRATION → VERIFICATION → ADAPTATION →
ACCEPTED RESULT → LEARNING LOOP) и десять механизмов выполняются кодом.

v3.0.0 реализует ТЗ [GENESIS_ENGINE_ARCHITECTURE_TARGET_v1.md](../../GENESIS_ENGINE_ARCHITECTURE_TARGET_v1.md)
по его дорожной карте §6 (M0–M8) до Definition of Done §7 — **10/10 пунктов
исполняются harness'ом** (`python3 -m genesis_engine.cli dod`), каждый —
на живом реестре 1585 операций, с доказательствами.

v2.0.0 синтезировал лучшие мировые практики — так, как ни одна из
систем-источников в отдельности не делает (производственный цикл с
человеческими воротами):

| Мировая практика (источник) | В GENESIS | Где код |
|---|---|---|
| Durable execution, deterministic replay (Temporal.io) | append-only журнал событий `out/ledger.jsonl`; состояние = свёртка журнала; `replay` восстанавливает статусы | `events.py` |
| Asset-centric orchestration (Dagster) | артефакты как первоклассные сущности: выходы операций, факты материализации, fingerprints | `pokayoke.py`, `artifacts.py` |
| Lineage metadata standard (OpenLineage) | граф «операция = job»: входы, потребители, радиус поражения при отказе | `pokayoke.Lineage`, `artifacts.lineage_of` |
| DORA metrics (lead time, change failure rate, MTTR) | flow-метрики на логических часах журнала | `metrics.py` |
| Andon / jidoka / heijunka / WIP-лимиты (TPS Toyota) | андо-доска цветов линии, узкое место (ToC), WIP-лимиты, выравнивающие пуллы | `andon.py`, `scheduler._lanes` |
| Poka-yoke — защита от ошибок (TPS) | контентная проверка артефактов ДО ворот; дефект ловится у источника | `pokayoke.PokaYoke` |
| Kaizen — непрерывное улучшение (TPS) | предложения по фактам журнала, адресно с владельцами | `kaizen.py` |
| Shot/Task tracking (ShotGrid/Flow) | модели брифов: владелец-WP, изделие, план-таблицы, версии доказательств | `planner.py` |
| Спецификация замысла → верифицируемый результат | Intent-контракт: REJECTED по точным причинам, неоднозначность → ворота уточнения | `intents.py` (v3) |
| Планирование под результат, а не «весь каталог» | минимально-достаточный план с объяснением каждого решения | `planning.py` (v3) |
| Бюджеты/ретраи/лизинг/резюм (Temporal, Airflow) | волны × лайны, бюджеты, ретраи, отмена, resume без дубликатов | `scheduler.py` (v3) |
| Content-addressable reuse (build-системы) | переиспользование принятых артефактов по сигнатуре входов | `artifacts.py` (v3) |
| Доказательное принятие изменений (A/B + regression) | предложение процесса принимается ТОЛЬКО после регрессионных случаев | `learning.py` (v3) |

## Быстрый старт (из этого каталога)

```bash
python3 -m genesis_engine.cli plan          # план цикла по профилю (71 этап)
python3 -m genesis_engine.cli tick          # ТИК: поверка ворот → очередь → брифы → состояние
python3 -m genesis_engine.cli dod           # Definition of Done §7: 10/10 PASS с доказательствами
python3 -m genesis_engine.cli intent intent.json      # валидация замысла (ТЗ §4.1)
python3 -m genesis_engine.cli plan-intent intent.json # минимальный план по замыслу + объяснение
python3 -m genesis_engine.cli andon         # андо-доска TPS: цвета этапов, узкое место
python3 -m genesis_engine.cli metrics       # DORA/flow-метрики по журналу
python3 -m genesis_engine.cli replay        # восстановление статусов из журнала (durable execution)
python3 -m genesis_engine.cli lineage 126   # происхождение операции: входы, радиус поражения
python3 -m genesis_engine.cli kaizen        # предложения непрерывного улучшения
python3 -m genesis_engine.cli pokayoke apo-chemu-004  # контентная проверка артефактов
python3 -m genesis_engine.cli brief 27      # исполнительный бриф операции №27
python3 -m genesis_engine.cli gate G01      # статус каталожного ворот
python3 -m genesis_engine.cli product apo-chemu-004   # честная поверка изделия
python3 -m genesis_engine.cli recover OPS-0001        # план восстановления при отказе
python3 -m genesis_engine.cli verify        # самопроверка: топопорядок + идемпотентность
python3 -m pytest tests/ -q                 # приёмка QA (102 теста: 29 v1 + 29 v2 + 44 v3)
```

## Данные (только из репозитория — self-contained для QA на чистом клоне)

- `data/algorithms_1585.json` — база алгоритмов: 1585 операций × 20 полей
  (шаги, инструменты, критерий выхода, доказательства, откат, зависимости,
  воротная привязка) + 16 каталожных ворот G01–G16 + правила цикла.
- `../production/full-cycle-1585/full_cycle_registry_1585.json` — дорожная
  карта: 1585 пунктов, 71 этап, рабочие пакеты WP01–WP17.
- `../production/apo-chemu/PRODUCTION_PIPELINE.json` — живой конвейер
  «А ПОЧЕМУ?» (ворота G0–G7 по изделиям с доказательствами).
- `out/ledger.jsonl` — производственный журнал событий (append-only,
  источник истины об изменениях; в тестах и демо изолируется через `ledger_path`).
- `out/dod_report.json`, `out/dod/check-01..10/` — доказательства прогона DoD.

## Механизмы → модули

| Механизм | Модуль | Что исполняет |
|---|---|---|
| 1. Process Ontology | `core.Registry` | индекс 1585 операций + 16 ворот + правила |
| 2. Dependency Engine | `core.DependencyEngine` | depends_on → топопорядок (Кахан, детект циклов), готовность, потомки |
| 3. Planner (профили) | `planner.Planner` | профили FULL / AI-2D-SERIES / AI-3D-FILM / LITE, очередь к исполнению |
| 3a. Planner (по замыслу) | `planning.IntentPlanner` | минимально-достаточный план под Intent: INCLUDED/REUSED/SKIPPED_PROFILE/BLOCKED_HUMAN/BLOCKED_DEP/ALTERNATIVE/CAPABILITY_GAP + объяснение |
| 4. Orchestrator | `orchestrator.Orchestrator.tick` | тик: поверка → пересчёт → брифы → фиксация состояния |
| 4a. Scheduler | `scheduler.Scheduler` | волны × лайны (эксклюзия инструментов), бюджеты, ретраи, отмена, resume (idempotency keys) |
| 5. Agent Manager | `planner.FAMILY_TO_WP` | маршрутизация брифов: семья → WP01–WP17/INT/QA → issues #161–#179 |
| 6. Artifact Registry | `artifacts.ArtifactRegistry` | неизменяемые версии, SHA-256, провенанс, reuse по совместимости |
| 7. State Machine | `core.StateMachine` | легальные переходы; человек-ворота не подписываются машиной; переходы = события |
| 8. Gate Engine | `gates.GateEngine` | PASS только по доказательствам; флаг PASS_VIA_SKIPPED_GATE |
| 9. Recovery Engine | `gates.recovery_plan` | откат + каскад NEEDS_RECHECK на потомков; отказ предка блокирует потомка на исполнении |
| 10. Knowledge Engine | `orchestrator.knowledge_summary` + `kaizen.py` + `learning.py` | реестр решений (РШ) + кайдзен + доказательное принятие улучшений |
| —. Intent Contract | `intents.py` | валидация замысла §4.1: REJECTED/CLARIFICATION_REQUIRED/VALID |
| —. Gates ↔ Ops (INT #178) | `gateops.py` | связка G0–G7 → семьи операций, честная дельта DOMAIN_ADAPTER_DELTA (РШ-029) |

## Definition of Done §7 — исполняется кодом (`cli dod`)

| # | Пункт ТЗ | Как доказывается |
|---|---|---|
| 1 | валидный замысел принимается, недоопределённый отвергается безопасно | 5 случаев REJECTED/CLARIFICATION_REQUIRED с точными причинами |
| 2 | строит валидный DAG из онтологии | волны покрывают план; каждая зависимость закрыта предыдущей волной/reuse/реестром |
| 3 | переиспользует совместимые принятые артефакты | план сжимается без потери результата; событие artifact_reused |
| 4 | планирует независимые задачи параллельно в бюджетах | лайны фронтира ≥2, ≤ max_parallel; budget_exhausted — честная остановка |
| 5 | записывает каждый переход и провенанс артефактов | transitions в журнале; производитель/родители/SHA-256 в реестре |
| 6 | блокирует приёмку без доказательств | заявление без артефакта → NEEDS_REVISION, APPROVED запрещён |
| 7 | детектирует засеянный отказ и перепланирует только поражённое | отказ предка → потомок BLOCKED; независимая ветка APPROVED; каскад recovery_plan |
| 8 | возобновляется после прерывания без повреждений и дубликатов | SchedulerInterrupted → resume из журнала; ровно 1 ok-событие на операцию |
| 9 | предлагает улучшение и доказывает его на регрессии до принятия | ADOPTED только после всех случаев; худший вариант REJECTED; откат записан |
| 10 | полный прогон воспроизводится из манифеста | план и статусы байт-в-байт из manifest.json + replay журнала |

## Инварианты (проверяются 102 тестами)

1. Реестр полон: 1585 операций, 71 этап, 16 ворот, 25 сквозных процессов.
2. У каждой операции есть контракт: шаги, выходы, критерий, откат, роль.
3. Топопорядок покрывает все операции без циклов.
4. Машина состояний отвергает перескоки (NOT_STARTED → APPROVED запрещён).
5. Семейство APPROVE (человеческие ворота) никогда не подписывается машиной.
6. Очередь содержит только операции с удовлетворёнными зависимостями.
7. Тик идемпотентен: те же входы и тот же журнал → тот же хэш состояния.
8. Заявленные PASS конвейера сверяются с файлами-доказательствами и контентом
   (пока-ёкэ); расхождение — нарушение.
9. Журнал — closed set типов событий (18 типов); replay восстанавливает базлайн
   точно; тесты и демо не пишут в производственный журнал (DI ledger_path).
10. DoD §7: 10/10 пунктов исполняются harness'ом (v3).

## Состояние тика

`out/state.json`, `out/next_briefs.md`, `out/manifest.json`, `out/ledger.jsonl`.
Тик детерминирован: сортированные ключи, без стенного времени; хэш состояния
входит в манифест артефактов; блок v3 несёт связку ворот и итог DoD.
Метрики считаются на логических часах журнала.

## Границы версии 3.0.0

- Статусы дорожной карты читаются из реестра + журнал; их продвижение — через
  `StateMachine` при реальном исполнении (не массовое «PASS всем»).
- Планировщик по замыслу работает на семьях/токенах (РШ-029, версия 1 гипотезы
  соответствия); уточнение соответствия «тип артефакта → операция» — по мере
  накопления фактов журнала.
- LocalExecutor — мок-исполнение для proving workload (M4 ТЗ прямо разрешает
  local/mock tasks); боевые исполнители подключаются адаптерами.
- ASR-проверка RU-речи — инструментальная граница (ЗАМ-013), не функции движка.
- G4 (звук) EP003/EP004 — за человеком-специалистом (РШ-016, ЗАМ-014):
  машина не подписывает человеческие ворота.
