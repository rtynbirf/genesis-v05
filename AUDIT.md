# GENESIS — единый консолидированный аудит

**Срез:** 2026-12-24 · **ветка проверки:** `main` · **проверенный HEAD:** `77be1edbe22c7dde11aeb48176f628ed7e87ca83`  
**Назначение:** единственная актуальная точка состояния проекта для владельца, разработчиков и следующих сессий. Обновлять этот файл, не плодить параллельные отчёты.

> **Вердикт:** ядро GENESIS существенно развито и CI на проверенном HEAD зелёный. Проект в целом **НЕ ГОТОВ к объявлению завершённым**: backlog закрыт на 10/17 (59%), production pipeline явно BLOCKED/SUSPENDED, а GitHub governance и документация имеют конкретные пробелы. Зелёный CI подтверждает только прошедшие проверки на указанном SHA.

## 1. Сводка и проценты

| Область | Статус | Как рассчитано |
|---|---:|---|
| Явный backlog TODO | **59%** | 10 закрытых / 17 отмеченных задач; 7 остаются открытыми |
| GitHub baseline hygiene | **73%** | 8 из 11 проверяемых элементов присутствуют; это наличие артефактов, не оценка их качества |
| CI на проверенном HEAD | **100% наблюдаемых запусков** | 2 последних push-workflow завершились SUCCESS на одном SHA; не равно полной функциональной готовности |
| Производственная линия | **BLOCKED** | 4 записи продуктов в pipeline; у всех production_status=BLOCKED и release_authorization=SUSPENDED |
| Общая готовность продукта | **НЕ СВОДИТЬ В ОДИН ПРОЦЕНТ** | Разные знаменатели: код, тесты, выпуск, человеческие sign-off и governance нельзя честно усреднить |

**Смысл 59%:** это только закрытие чекбоксов TODO.md, а не «GENESIS готов на 59%».  
**Смысл 73%:** README, LICENSE, CITATION, SECURITY, CODEOWNERS, CI, Dependabot и активные Rulesets существуют; отсутствуют CONTRIBUTING, CODE_OF_CONDUCT и шаблоны issue/PR.

## 2. Проверенный снимок репозитория

Источник: GitHub Git Trees API, recursive tree на `main`, HEAD из шапки.

- 1 081 элемент дерева: 1 013 файлов и 68 каталогов.
- 211 Python-файлов; 102 файла тестов; 431 Markdown-файл.
- 11 GitHub Actions workflows.
- Последний коммит на срезе: `77be1ed` от 2026-12-24 07:49:33 UTC.
- Последние два push-запуска на этом SHA: `genesis-v05-watch` run [51539448948](https://github.com/rtynbirf/genesis-v05/actions/runs/51539448948) и `pentad` run [51539449021](https://github.com/rtynbirf/genesis-v05/actions/runs/51539449021) — оба SUCCESS.
- Выпущенные GitHub Releases: EP001 и EP002; плюс технический тег v0.1.0.

Счётчики относятся только к этому снимку и должны пересчитываться, а не копироваться вручную.

## 3. Что уже сделано

### 3.1 Исполняемое ядро и архитектурные слои

По README.md, TODO.md, исходникам и тестовым модулям реализованы:

- v0.5: lattice/fixed-point эксперименты, Operator Genesis, композиция операторов, типизированные capabilities, reconcile и witness.
- v0.6: версионируемое пространство операций, процессный каталог, DAG-планировщик, параллельные фронтиры, runtime, артефактный registry, provenance и восстановление.
- v0.7–v0.8: бинарное content-addressed хранилище медиа, command adapters, structural QA, Intent → DAG → Runtime, адаптер реального video engine.
- v0.9: SQLite/WAL distributed execution layer, leases, worker CLI, fail-closed release manifest и pixel-level visual QA.
- v0.10: Creative Discovery и отбор различающихся гипотез.
- GEN-PROD 061–069: Парето-сравнение концепций, проверочные ворота, заморозка Acceptance Contract и HUMAN_GATE.
- NAR-022: Narrative Event Ledger и проверки причинной/состоянийной непрерывности.

Это не означает, что все внешние провайдеры, multi-host режим, художественный QA или production-публикация подтверждены в реальной среде.

### 3.2 Тестирование и автоматизация

- 102 файла тестов в дереве репозитория.
- 11 workflows; последние два push-run на проверенном HEAD успешны.
- В 10 из 11 workflows ссылки на actions закреплены полными SHA; исключение — `.github/workflows/production-cycle-212.yml`, где используются плавающие теги `actions/checkout@v4` и `actions/setup-python@v5`.
- 9 workflows явно задают `contents: read`; `pentad.yml` имеет `contents: write` (объяснимо задачей записи журнала); `production-cycle-212.yml` не задаёт permissions явно.
- Ни в одном из 11 просмотренных workflows не найден `timeout-minutes`.

## 4. Что не сделано / ограничения

### 4.1 Открытый TODO

7 незакрытых пунктов TODO.md:

1. Доказанное межхостовое распределённое исполнение: реальные multi-host leases/queue/shared-store locking и deployment.
2. Отдельный Bridges-композит либо обоснованное изменение Budget.
3. Доказательство `q̂` как теоремы, а не оценки на выборке.
4. Независимая реализация семантики Witness, не разделяющая код с генератором.
5. Подключение revomat-автомата — только если будет доказана необходимость.
6. Интеграция VBench-1.0/2.0 в объективный video-QA.
7. Разнообразные креативные персоны и альтернативные структурные семейства в GEN-PROD-060.

KNOWN_ISSUES.md дополнительно фиксирует эвристичность DAG-планировщика и границы текущего witness. Перед закрытием пунктов сверять TODO и KNOWN_ISSUES, чтобы не оставлять противоречивые статусы.

### 4.2 Производственная готовность «А ПОЧЕМУ?»

Источник статусов — `GENESIS/production/apo-chemu/PRODUCTION_PIPELINE.json` v1.9 (последнее поле updated: 2026-12-21):

- EP001 и EP002 имеют исторические PASS по G0–G7 и опубликованные GitHub Releases, но у части ворот отсутствуют обязательные внешние sign-off.
- EP003: G0–G3 PASS; G4–G7 NOT_STARTED.
- EP004: G0–G7 NOT_STARTED.
- Все 4 продукта имеют `production_status=BLOCKED` и `release_authorization=SUSPENDED`.
- Pipeline прямо фиксирует PROJECT-WIDE PAUSE: производство и релиз не возобновлять до завершения сценария и его явного утверждения владельцем.

**Следствие:** исторический PASS ворот и существование GitHub Release не отменяют текущий BLOCKED/SUSPENDED. Не запускать производство, не менять статусы и не имитировать человеческие sign-off.

## 5. Найденные дефекты, ошибки и расхождения

| Приоритет | Находка | Доказательство / влияние | Действие |
|---|---|---|---|
| P1 | Паспорт README устарел | Указаны 343 файла / 29 папок / 188 коммитов и дата 2026-12-16; Git tree на HEAD показывает 1 013 файлов / 68 каталогов | Обновлять счётчики только автоматическим скриптом либо убрать ручной паспорт |
| P1 | Плавающие версии GitHub Actions | `production-cycle-212.yml` использует `@v4` и `@v5`, в отличие от остальных workflows | Закрепить полные проверенные SHA |
| P1 | Недостаточно явные workflow permissions | `production-cycle-212.yml` не задаёт permissions; принцип least privilege не выражен в файле | Добавить `permissions: contents: read` |
| P1 | Нет timeout в workflows | В 11 просмотренных workflow нет `timeout-minutes` | Добавить ограниченные таймауты по типу задачи |
| P1 | GitHub governance ослаблен bypass | Ruleset `main-protection` активен, требует 1 approval, dismiss stale reviews и resolution threads; но code-owner review выключен, repo role bypass=always | Сузить bypass, включить CODEOWNERS review и защитить критические файлы |
| P1 | Слишком узкий required-check gate | Ruleset требует только `agent-pr-gate`; другие критические workflow не указаны как обязательные | Сверить реальные check-run names и добавить минимальный обязательный набор |
| P1 | Community health неполон | Нет CONTRIBUTING.md, CODE_OF_CONDUCT.md, issue templates и PR template | Добавить стандартные правила вклада и шаблоны |
| P1 | Документация не отражает единый актуальный статус | README, REPORT, WORK_REPORT, TODO, KNOWN_ISSUES и pipeline обновлялись в разные даты. KNOWN_ISSUES №7 описывает только in-memory runtime v0.6, хотя TODO/README уже фиксируют durable registry, binary media storage и distributed v0.9; это прямое устаревание документа | AUDIT.md становится SSOT; KNOWN_ISSUES превращается в redirect; технические детали обновлять только после проверки кода |
| P2 | Нет Python packaging baseline | Нет pyproject.toml, src-layout и отдельного tests/; 102 тестовых файла распределены по дереву | Ввести packaging постепенно, без массового перемещения и без нарушения stdlib-only ядра |
| P2 | SECURITY posture не полностью проверен | Наличие SECURITY.md подтверждено; состояние secret scanning, code scanning, private vulnerability reporting и Actions policy этим срезом API не подтверждено | Сверить настройки в GitHub Settings/API; неизвестное не считать включённым |
| P2 | Большая доля Markdown | 431 Markdown-файл при 1 013 файлах; без актуального индекса и правил размещения поиск/поддержка усложняются | Ввести каталог документации и правила хранения; не удалять дубли без трассировки ссылок |

**Важно:** в этом срезе не заявляется новый воспроизведённый runtime-баг. Выше перечислены подтверждённые дефекты конфигурации/документации и открытые инженерные ограничения. Кодовые дефекты закрывать только после воспроизведения и регрессионного теста.

## 6. GitHub: что переделать и как

### Уже присутствует

- README, LICENSE, CITATION.cff, SECURITY.md, CODEOWNERS.
- 11 workflows и Dependabot для GitHub Actions.
- Активный ruleset для main и отдельный ruleset для защиты тегов `v*`.
- Main ruleset: запрет удаления и non-fast-forward; PR обязателен; 1 approval; устаревшие approvals сбрасываются; conversation threads должны быть разрешены.

### Обязательные улучшения

1. **CODEOWNERS:** перенести файл в `.github/CODEOWNERS` (GitHub поддерживает и корень, но единое размещение уменьшает неоднозначность); перечислить владельцев критических путей, а не только `* @rtynbirf`.
2. **Ruleset main:** включить require code-owner review; убрать постоянный bypass для широкого repo role; оставить исключения только для аварийного восстановления с журналированием.
3. **Required checks:** требовать уникальные, реально исполняемые PR checks: agent-pr-gate, тесты ядра, integrity contracts и production contract tests для затронутых путей. Не добавлять check, который не эмитится на каждом релевантном PR.
4. **Workflow security:** полные SHA для всех actions; минимальные permissions на уровне workflow/job; timeout-minutes; concurrency для отмены устаревших запусков; не передавать секреты недоверенным PR.
5. **Community standards:** CONTRIBUTING.md, CODE_OF_CONDUCT.md, bug/feature issue forms, pull request template, SUPPORT.md (если появится реальная поддержка).
6. **Security:** проверить и включить Dependabot alerts/security updates, secret scanning + push protection, CodeQL/code scanning, private vulnerability reporting; статус фиксировать только после чтения настроек.
7. **Releases:** выпускать только из проверенного immutable tag; приложить SHA256, SBOM, provenance/attestation, changelog и acceptance evidence.
8. **Repository layout:** сначала добавить pyproject.toml с metadata/dev-tools и тестовую конфигурацию; затем переносить код в пакет и тесты в tests/ малыми PR, сохраняя старые entrypoints на период миграции.

## 7. Новые функции — только закрывающие измеримые пробелы

| Приоритет | Фича | Зачем / критерий приёмки |
|---|---|---|
| P0 | Автоматический repository-audit job | На каждом PR проверяет ссылки, stale counters, workflow SHA/permissions/timeouts, package metadata, duplicate docs; выдаёт машиночитаемый diff |
| P1 | VBench 2.0 adapter | Независимые метрики качества видео; фиксированный набор тестовых клипов и порогов, сравнение до/после |
| P1 | C2PA provenance для media artifacts | Подписываемая история происхождения финального видео/аудио; проверка манифеста независимым verifier |
| P1 | SBOM + SLSA provenance для релизов | Состав зависимостей и происхождение сборки; прикреплять к каждому релизу |
| P1 | Quality dashboard по артефактам | Сводить тесты, визуальный/аудио QA, права, субтитры, accessibility и human sign-off; BLOCKED при недостающем доказательстве |
| P2 | Cost/latency telemetry | Цена, время, retries, cache hit-rate и качество по capability; оптимизировать по измерениям, не по ощущениям |

## 8. План исполнения

- **P0, текущая волна:** этот единый аудит; pin actions + explicit read permissions + timeout в production-cycle workflow; обновить README/AGENTS/REPORT для одной точки входа.
- **P1, следующая волна:** community health files/templates; расширить Ruleset и required checks; автоматический repository audit; устранить расхождения README/TODO/KNOWN_ISSUES/production pipeline.
- **P2:** packaging и постепенная структура src/tests; security scanners; SBOM/SLSA; VBench/C2PA; измерение cost/latency.
- **Не трогать:** `engine_v0_2.py`, witness fail-closed assertions, append-only ledgers, Budget(24), production pipeline во время PROJECT-WIDE PAUSE.

## 9. Методика, источники и ограничения

- Репозиторий и файлы: GitHub Contents API / recursive Git Trees API на HEAD `77be1edbe22c7dde11aeb48176f628ed7e87ca83`.
- CI: GitHub Actions runs `51539448948` и `51539449021`, оба привязаны к указанному SHA.
- Governance: ruleset IDs `29899924`, `29481864`, `29607184`; branch-protection endpoint сообщает disabled, но активные Rulesets подтверждены отдельно — поэтому репозиторий не описывается как полностью незащищённый.
- Production: pipeline JSON v1.9, updated 2026-12-21; состояние следует перепроверить перед любым производственным действием.
- Внешние ориентиры: [GitHub secure use](https://docs.github.com/en/actions/reference/security/secure-use), [CODEOWNERS](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners), [protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches), [rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets), [contribution guidelines](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/setting-guidelines-for-repository-contributors), [pytest good practices](https://docs.pytest.org/en/stable/explanation/goodpractices.html), [Python packaging](https://packaging.python.org/en/latest/tutorials/packaging-projects/).
- Security scanning settings и branch-protection endpoint не считаются подтверждёнными без соответствующего API-права/настройки.
- В этом аудите не запускались локальные тесты; подтверждены только GitHub Actions runs на exact SHA. Все будущие изменения требуют нового CI на новом SHA.

## 10. Журнал обновлений (append-only)

- 2026-12-24: создан единый аудит; зафиксированы снимок main, backlog 10/17, GitHub baseline 8/11, состояние Rulesets, workflow hardening и production BLOCKED/SUSPENDED.

- 2026-12-24: PR [#284](https://github.com/rtynbirf/genesis-v05/pull/284), проверочный HEAD `d47b77c136429141d002e5e718b20eff9b0f5b2a`: `genesis-v05-watch` run `51592303043` SUCCESS; `production-cycle-212` run `51592307478` SUCCESS; agent PR gate run `51592307474` SUCCESS, при этом job `agent-pr-gate` был skipped, а `selftest` SUCCESS. PR не слит: требуется независимое approval по Ruleset.
