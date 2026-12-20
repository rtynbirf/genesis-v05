# GENESIS ENGINE v2.1.0 — работающий автомат производственного цикла

Не документация, а исполнимая система: семь компонентов цикла
(INTENT → DECOMPOSITION → ORCHESTRATION → VERIFICATION → ADAPTATION →
ACCEPTED RESULT → LEARNING LOOP) и одиннадцать механизмов выполняются кодом.

v2.1.0 синтезирует лучшие мировые практики — так, как ни одна из систем-источников
в отдельности не делает (производственный цикл с человеческими воротами):

| Мировая практика (источник) | В GENESIS | Где код |
|---|---|---|
| Durable execution, deterministic replay (Temporal.io) | append-only журнал событий `out/ledger.jsonl`; состояние = свёртка журнала; `replay` восстанавливает статусы | `events.py` |
| Asset-centric orchestration (Dagster) | артефакты как первоклассные сущности: выходы операций, факты материализации, fingerprints | `pokayoke.py`, `orchestrator.py` |
| Lineage metadata standard (OpenLineage) | граф «операция = job»: входы, потребители, радиус поражения при отказе | `pokayoke.Lineage` |
| DORA metrics (lead time, change failure rate, MTTR) | flow-метрики на логических часах журнала: lead time, rework rate, MTTR, плотность приёмок | `metrics.py` |
| Andon / jidoka / heijunka / WIP-лимиты (TPS Toyota) | андо-доска цветов линии, детект узкого места (ToC), WIP-лимиты, выравнивающие пуллы | `andon.py` |
| Poka-yoke — защита от ошибок (TPS) | контентная проверка артефактов ДО ворот (маркеры дома); дефект ловится у источника | `pokayoke.PokaYoke` |
| Kaizen — непрерывное улучшение (TPS) | предложения по фактам журнала: ретейк-хиты, узкие места, контракты без отката | `kaizen.py` |
| Shot/Task tracking (ShotGrid/Flow) | модели брифов: владелец-WP, изделие, план-таблицы, версии доказательств | `planner.py` |

## Быстрый старт (из этого каталога)

```bash
python3 -m genesis_engine.cli plan      # план цикла по профилю (71 этап)
python3 -m genesis_engine.cli tick      # ТИК: поверка ворот → очередь → брифы → состояние
python3 -m genesis_engine.cli andon     # андо-доска TPS: цвета этапов, узкое место
python3 -m genesis_engine.cli metrics   # DORA/flow-метрики по журналу
python3 -m genesis_engine.cli replay    # восстановление статусов из журнала (durable execution)
python3 -m genesis_engine.cli lineage 126   # происхождение операции: входы, радиус поражения
python3 -m genesis_engine.cli kaizen    # предложения непрерывного улучшения
python3 -m genesis_engine.cli pokayoke apo-chemu-004  # контентная проверка артефактов
python3 -m genesis_engine.cli brief 27  # исполнительный бриф операции №27
python3 -m genesis_engine.cli gate G01  # статус каталожного ворот
python3 -m genesis_engine.cli product apo-chemu-004   # честная поверка изделия
python3 -m genesis_engine.cli bridge                 # связка G0-G7 ↔ операции 1585
python3 -m genesis_engine.cli recover OPS-0001        # план восстановления при отказе
python3 -m genesis_engine.cli verify    # самопроверка: топопорядок + идемпотентность
python3 -m pytest tests/ -q             # приёмка QA (72 теста: 29 v1 + 29 v2 + 14 bridge/evidence)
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
  источник истины об изменениях; в тестах изолируется через `ledger_path`).

## Product gate bridge v1.1

CI дополнительно формирует `out/evidence_manifest.json`: SHA-256 исходных контрактов, кода, тестов и данных, плюс хэши runtime outputs, exact HEAD, run ID/attempt, actor, workflow и фактический результат тестового набора. В PR workflow манифест публикуется как артефакт `genesis-engine-evidence-*`.

`product_gate_bridge.py` связывает производственные ворота изделия G0–G7 с точными диапазонами исходного каталога 1,585 операций, поддерживающими сквозными системами и семантически близкими каталожными воротами G01–G16. Это карта области, а не автоматически созданные DAG-зависимости. Механизм сверяет объявленный PASS, наличие evidence, отдельный sign-off, независимое ревью там, где оно обязательно, и фактические статусы связанных операций. Он не меняет статусы операций и никогда не создаёт человеческие approvals. Изменившийся снимок наблюдения фиксируется одним событием `gate_observation` в append-only журнале; повторный идентичный тик не дублирует событие.

## Механизмы → модули

| Механизм | Модуль | Что исполняет |
|---|---|---|
| 1. Process Ontology | `core.Registry` | индекс 1585 операций + 16 ворот + правила |
| 2. Dependency Engine | `core.DependencyEngine` | depends_on → топопорядок (Кахан, детект циклов), готовность, потомки |
| 3. Planner | `planner.Planner` | профили FULL / AI-2D-SERIES / AI-3D-FILM / LITE, очередь к исполнению |
| 4. Orchestrator | `orchestrator.Orchestrator.tick` | тик: поверка → пересчёт → брифы → фиксация состояния |
| 5. Agent Manager | `planner.FAMILY_TO_WP` | маршрутизация брифов: семья → WP01–WP17/INT/QA → issues #161–#179 |
| 6. Artifact Registry | `orchestrator.artifact_manifest` | SHA-256 манифест артефактов тика |
| 7. State Machine | `core.StateMachine` | легальные переходы; человек-ворота не подписываются машиной; переходы = события |
| 8. Gate Engine | `gates.GateEngine` | PASS только по доказательствам; флаг PASS_VIA_SKIPPED_GATE |
| 9. Recovery Engine | `gates.recovery_plan` | откат + каскад NEEDS_RECHECK на потомков |
| 10. Knowledge Engine | `orchestrator.knowledge_summary` + `kaizen.py` | реестр решений (РШ) + кайдзен по фактам журнала |
| 11. Product Gate Bridge | `product_gate_bridge.py` | G0–G7 ↔ source operation ranges, review/sign-off, alignment |

## Инварианты (проверяются 58 тестами)

1. Реестр полон: 1585 операций, 71 этап, 16 ворот, 25 сквозных процессов.
2. У каждой операции есть контракт: шаги, выходы, критерий, откат, роль.
3. Топопорядок покрывает все операции без циклов.
4. Машина состояний отвергает перескоки (NOT_STARTED → APPROVED запрещён).
5. Семейство APPROVE (человеческие ворота) никогда не подписывается машиной.
6. Очередь содержит только операции с удовлетворёнными зависимостями.
7. Тик идемпотентен: те же входы и тот же журнал → тот же хэш состояния.
8. Заявленные PASS конвейера сверяются с файлами-доказательствами и контентом
   (пока-ёкэ); расхождение — нарушение.
9. Журнал — closed set типов событий; replay восстанавливает базлайн точно;
   тесты не пишут в производственный журнал (DI ledger_path).

## Состояние тика

`out/state.json`, `out/next_briefs.md`, `out/manifest.json`, `out/ledger.jsonl`.
Тик детерминирован: сортированные ключи, без стенного времени; хэш состояния
входит в манифест артефактов. Метрики считаются на логических часах журнала.

## Границы версии 2.1.0

- Статусы дорожной карты читаются из реестра + журнал; их продвижение — через
  `StateMachine` при реальном исполнении (не массовое «PASS всем»).
- Связка «ворота изделия G0–G7 ↔ операции 1585» — задача INT (#178) v1.1.
- Метрики честно нулевые на старте журнала: накапливаются с реальными событиями.
- ASR-проверка RU-речи — инструментальная граница (ЗАМ-013), не функции движка.
