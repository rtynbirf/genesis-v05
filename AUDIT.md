# GENESIS — единый консолидированный аудит

> **Единая точка входа для людей и агентов.** Этот файл содержит текущий проверенный срез, реестр замечаний, проценты с точными знаменателями и очередь работ. Не создавайте параллельные отчёты: новые результаты добавляйте сюда с датой, SHA, методом и evidence. Исторические журналы не переписывайте.

- Репозиторий: [rtynbirf/genesis-v05](https://github.com/rtynbirf/genesis-v05)
- Ветка проверки: `main`
- Дата среза: 2026-12-24
- Проверенный источник производственного статуса: `GENESIS/production/apo-chemu/PRODUCTION_PIPELINE.json`, версия 1.9, `updated=2026-12-21`
- Режим этой ревизии: **READ-ONLY аудит**. Общая производственная пауза активна; генерация/перегенерация материалов, сценарная работа, звук, видео, QC как производственная стадия, монтаж и релиз запрещены до выполнения условий возобновления.

## 1. Резюме

GENESIS уже содержит значительный набор инженерных и производственных механизмов, но их наличие не означает, что весь продукт завершён. Текущий главный ограничитель — не недостаток идей или новых модулей, а соблюдение общей паузы, достоверность учёта, целостность ворот и репозиторная управляемость.

**Нельзя возобновлять производство по инициативе агента.** Pipeline v1.9 задаёт условие: для каждого эпизода должен существовать полный сценарий и явная запись его утверждения пользователем с датой и ссылкой на доказательство; затем требуется отдельное решение о снятии общей паузы. Исторические PASS и существующие Releases сохраняются, но не дают разрешения продолжать работу.

## 2. Что подтверждено

### 2.1 Производственный статус — машинный источник истины

Из `PRODUCTION_PIPELINE.json` v1.9:

| Метрика | Значение | Что означает |
|---|---:|---|
| Зарегистрированные ворота | 32 | 4 эпизода × 8 ворот |
| PASS | 20/32 = **62,5%** | Только gate coverage |
| BLOCKED | 0/32 | Ни одни ворота не имеют статуса BLOCKED в счётчике ворот |
| NOT_STARTED | 12/32 | Работа по этим воротам не начиналась |
| Зарегистрированные выпуски | 2 | EP001 и EP002 имеют исторические RELEASED-записи |
| Общий статус проекта | **PAUSED** | Производство и релиз заморожены |
| Freeze | **ACTIVE**, с 2026-12-20 | Действует на все эпизоды и стадии |

**Важно:** 62,5% — не готовность GENESIS как движка, не процент готового видео, не доля готового контента и не готовность к публикации. Это ровно 20 PASS из 32 записей ворот. Состояния эпизодов `production_status=BLOCKED` и `release_authorization=SUSPENDED` — отдельные поля и не противоречат нулю BLOCKED в счётчике самих ворот.

### 2.2 Инженерные механизмы, заявленные в README

README описывает следующие реализованные слои: fixed-point/lattice, метаоператор и Capability, измерение эмерджентности, Reconcile/Witness, planner/runtime, media adapters, Final Artifact Gate, Run Manifest, distributed queue/leases, visual QA и Creative Discovery.

Это **инвентарь заявленных возможностей**, а не независимое подтверждение каждой функции в этой ревизии: полный прогон тестов и повторная проверка каждого контракта в рамках данного среза не выполнялись. Для статуса IMPLEMENTED+VERIFIED требуются конкретный тест, точный SHA и результат запуска.

### 2.3 Ограничения, уже раскрытые в документации

- Структурный ffprobe-QA не равен художественной/редакторской приёмке.
- Визуальный статистический QA не доказывает смысловую корректность, continuity или художественное качество.
- Наличие manifest не доказывает подлинность builder provenance само по себе.
- Распределённый runtime имеет заявленные ограничения общей файловой/SQLite среды; полноценная production-grade multi-host инфраструктура должна оцениваться отдельно.
- Внешние провайдеры, реальные credentials и реальная готовность производственного контура не выводятся из fixture-тестов.

## 3. Что не сделано / не подтверждено

| Область | Статус аудита | Следующее доказательство |
|---|---|---|
| Снятие общей производственной паузы | **BLOCKED BY POLICY** | Полные сценарии + явные пользовательские approvals для каждого эпизода + отдельное решение о resume |
| Полный прогон тестов на текущем main | **NOT RUN IN THIS REVISION** | Команда, exit code, число PASS/FAIL/SKIP, SHA и CI run ID |
| Полный статический аудит Python-кода | **NOT RUN IN THIS REVISION** | AST/import/dependency scan по точному tree SHA |
| Проверка всех workflow и required checks | **UNKNOWN** | Триггеры, path filters, permissions, action SHA, concurrency, timeout, exact-head check-runs и правила main |
| Реальная интеграция media providers | **PARTIAL / NOT REVALIDATED** | Исполнение с реальными адаптерами и безопасно предоставленной конфигурацией |
| Внешнее хранилище бинарных артефактов | **NOT VERIFIED** | Протокол хранения, immutability, retention, recovery, доступ и стоимость |
| Независимая художественная и смысловая приёмка | **NOT VERIFIED** | Отдельный witness, acceptance contract и human sign-off |
| Упаковка/установка проекта как Python-пакета | **NOT VERIFIED** | Решение о целевом способе поставки; затем package metadata, dependency lock и clean-install test |
| Git LFS / политика тяжёлых файлов | **NOT AUDITED** | Инвентаризация размеров, типов, лицензий и истории больших blobs |
| Полная лицензия материалов/голосов/моделей/музыки | **NOT AUDITED** | Rights ledger с источником, разрешённым использованием, сроком и proof |

UNKNOWN и NOT RUN не считать ни PASS, ни FAIL. Не подменять отсутствие проверки процентом.

## 4. Реестр подтверждённых замечаний репозитория

Проверка выполнена через GitHub Contents API на доступных путях. Это не полный обход всех файлов и настроек GitHub.

| ID | Приоритет | Наблюдение | Что сделать |
|---|---|---|---|
| GH-001 | P1 | Существуют одновременно корневой `/CODEOWNERS` и `/.github/CODEOWNERS`. GitHub ищет `.github/CODEOWNERS` раньше корневого файла; корневой файл становится дублирующим и может вводить сопровождающих в заблуждение. | Сравнить правила; оставить один канонический файл, предпочтительно `.github/CODEOWNERS`; удалить дубль отдельным PR. |
| GH-002 | P1 | Не найден корневой `CONTRIBUTING.md`. | Добавить краткий гайд: среда, тесты, стиль коммитов, PR, security, ограничения production pause, правила артефактов. |
| GH-003 | P1 | Не найден `CODE_OF_CONDUCT.md`. | Добавить признанный Code of Conduct и понятный канал эскалации. |
| GH-004 | P2 | Не найден `SUPPORT.md`. | Добавить канал поддержки, границы ожиданий и правила сообщения о проблемах. |
| GH-005 | P1 | Не найден `.github/pull_request_template.md`. | Добавить PR-шаблон с purpose, issue, risk, changed contracts, test commands/results, evidence SHA, rollback и pause-policy checklist. |
| GH-006 | P1 | Не найдены issue templates для bug/feature. | Добавить формы/шаблоны: воспроизведение, ожидаемое/фактическое, окружение, file:line; для feature — проблема, пользовательская ценность, acceptance criteria и риски. |
| GH-007 | P2 | `.gitignore` содержит только `__pycache__/` и `*_run.txt`. | После инвентаризации добавить актуальные исключения для venv, pytest/cache, coverage, build/dist, egg-info и временных файлов; не скрывать нужные evidence и не удалять уже отслеживаемые артефакты автоматически. |
| GH-008 | P2 | Не обнаружены `requirements.txt` и `pyproject.toml`. | Сначала решить, является ли репозиторий устанавливаемым пакетом или набором исполняемых сценариев. Если пакет — ввести декларативные зависимости и lock; если scripts-first — документировать clean setup без фиктивной упаковки. Ядро остаётся stdlib-only по AGENTS.md. |
| GH-009 | P1 | Нет единого файла аудита в целевом репозитории на момент проверки. | Этот `AUDIT.md` становится единственной точкой аудита; README и AGENTS должны ссылаться на него. Не плодить даты/версии отчётов в корне. |
| GH-010 | P2 | README-паспорт показывает 343 файла / 29 папок / 188 коммитов / дату 2026-12-16. Эти числа не перепроверялись на текущем tree в этой ревизии. | Не заменять числа оценками. Добавить воспроизводимый скрипт подсчёта и обновлять паспорт только из фактического git/API с датой и SHA. |
| GH-011 | P1 | SECURITY.md есть, LICENSE есть, README есть; фактическое состояние GitHub security features и правил main не проверено. | Снять живой снимок Dependabot, secret scanning, push protection, CodeQL, private vulnerability reporting, rulesets/protection и required checks. Не писать ENABLED без API evidence. |

**Статус community health:** из 9 проверенных файловых контролов (README, LICENSE, SECURITY, CONTRIBUTING, CODE_OF_CONDUCT, SUPPORT, CODEOWNERS, PR template, issue templates) подтверждены README, LICENSE, SECURITY, CODEOWNERS; отсутствуют CONTRIBUTING, CODE_OF_CONDUCT, SUPPORT, PR template, issue templates. Это **4/9 присутствуют**, но не следует называть это «требованием GitHub»: GitHub рекомендует такие материалы для ясного сотрудничества; обязательность зависит от выбранных функций и политики проекта.

## 5. Как привести репозиторий в порядок — безопасная последовательность

Не перемещать сотни файлов «для красоты». Сначала получить карту зависимостей, затем мигрировать малыми PR.

1. **Governance first:** один CODEOWNERS; CONTRIBUTING; CODE_OF_CONDUCT; SUPPORT; issue templates; PR template.
2. **Executable truth:** единый проверяемый набор команд запуска/тестов; CI должен запускать те же команды, что документация.
3. **Python inventory:** AST imports, dynamic imports, entry points, scripts, tests, subprocess calls, generated files, data files; карта зависимостей перед переносом.
4. **Packaging decision:** определить scripts-first vs installable package. Не создавать пустую упаковку и не добавлять зависимости в ядро.
5. **Storage hygiene:** измерить Git blobs; большие медиа вынести в Release assets или LFS только после проверки ссылок, лицензий, reproducibility и потребителей.
6. **Docs taxonomy:** `README.md` — краткий вход; `docs/architecture/` — действующая архитектура; `docs/decisions/` — ADR/решения; `docs/operations/` — runbooks; `docs/assurance/` — тесты и evidence; `docs/archive/` — только superseded материалы с указателем на актуальную замену.
7. **CI and security:** минимальные permissions, SHA-pinned actions, timeout, concurrency, корректные path filters, required checks на каждый PR, CodeQL/Dependabot/secret scanning; все результаты проверять на точном HEAD.
8. **Release discipline:** immutable artifact digests, changelog, tag/release provenance, rights ledger, independent QC и отдельное human approval.

## 6. Предложения функций — только после соблюдения паузы

Эти предложения относятся к **механизму GENESIS**, не к продолжению производства эпизодов.

- **Pause Enforcement Gate:** единый машинный policy gate блокирует любые production side effects, пока не представлены сценарные approvals и явное resume authorization. Отрицательные тесты обязаны доказывать блокировку генерации, TTS, render, QC-production, release и publish.
- **Evidence Freshness:** любое изменение входа, worker, версии инструмента, acceptance criteria или среды инвалидирует только зависимые evidence по dependency closure.
- **Process Passport:** версия процесса, intent, preconditions, capabilities, worker identity, inputs/outputs hashes, retries/idempotency, evidence, QC, recovery/compensation.
- **Artifact Attestation:** связывать конечный файл с source SHA, builder identity, invocation, зависимостями, параметрами и digest; SLSA уровень не заявлять без выполнения его требований.
- **Independent Witness:** производитель не может быть единственным свидетелем своего артефакта; для критичных проверок нужны независимые реализации/оракулы и mutation tests.
- **Rights Ledger:** лицензии и разрешения на визуалы, голоса, музыку, шрифты, модели, датасеты и производные; неизвестное право = запрет релиза.
- **Reproducible Recovery Drills:** kill/restart, duplicate dispatch, expired lease, partial artifact, corrupted store, fencing and replay; результаты сохранять как evidence.

## 7. План ближайших работ

| Приоритет | Действие | Критерий закрытия |
|---|---|---|
| P0 | Сохранить и протестировать production pause | Все запрещённые side effects заблокированы; разрешён только read-only audit и разрешённые учётные исправления |
| P1 | Завершить governance files | Все GH-001…006 закрыты отдельными малыми PR |
| P1 | Получить точный GitHub settings/Actions snapshot | Ruleset, required contexts, security features и exact-head checks подтверждены API |
| P1 | Полный source/test/workflow census | Инвентарь с tree SHA, file counts по типам, imports, tests, workflows и dependency graph |
| P2 | Решить packaging model | ADR + clean-install/entrypoint smoke tests |
| P2 | Инвентаризировать blobs и rights | Большие файлы, LFS, лицензии и внешние источники учтены |
| P3 | Интегрировать предложенные механизмы | Отдельные тестируемые PR; production pause не снимается автоматически |

## 8. Методика процентов

- **Gate coverage:** 20/32 = 62,5% на pipeline v1.9 от 2026-12-21.
- **Community files:** 4/9 присутствуют по проверенному списку файлов.
- **Готовность движка:** **не измерена в этой ревизии** — нет актуального полного набора capability acceptance tests.
- **Готовность продукта/видео:** **не измерена единым процентом**; проект PAUSED, два эпизода имеют исторические RELEASED записи, но сценарные approvals требуют отдельного доказательства.
- **Общее «GENESIS готов на X%»: НЕ ПУБЛИКОВАТЬ.** Разные знаменатели не усредняются.

Каждый будущий процент обязан содержать: scope, numerator, denominator, method, tree/commit SHA, timestamp, exclusions и evidence. UNKNOWN не переводится в PASS.

## 9. Источники и ориентиры

Локальные источники:
- `AGENTS.md` — ограничения ядра, append-only, Budget(24), обязательный закон завершённого результата.
- `GENESIS/production/apo-chemu/PRODUCTION_PIPELINE.json` — машинный статус ворот и паузы.
- `README.md` — карта заявленных механизмов.
- `TODO.md`, `KNOWN_ISSUES.md`, `DECISIONS_LOG.md`, `ISSUES_LOG.md` — локальные backlog и решения.

Внешние практики GitHub:
- Repository best practices: https://docs.github.com/en/repositories/creating-and-managing-repositories/best-practices-for-repositories
- PR templates, CODEOWNERS, protected branches, rulesets: https://docs.github.com/en/pull-requests/reference/managing-and-standardizing-pull-requests
- CODEOWNERS precedence and behavior: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners
- CONTRIBUTING guidelines: https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/setting-guidelines-for-repository-contributors
- GitHub security features: https://docs.github.com/en/code-security/getting-started/github-security-features

GitHub describes these as best practices and platform capabilities; do not mislabel every recommended file as a mandatory GitHub requirement.

## 10. Журнал изменений аудита (append-only)

### 2026-12-24 — v0.1
- Создан единый `AUDIT.md` для `rtynbirf/genesis-v05`.
- Зафиксирован pipeline v1.9: 20/32 gate PASS = 62,5%; project PAUSED; freeze ACTIVE с 2026-12-20.
- Проверены наличие/отсутствие 13 файлов governance/package по GitHub Contents API.
- Обнаружены два CODEOWNERS; GitHub использует `.github/CODEOWNERS` раньше корневого.
- Полный tree/code/CI/settings audit не выполнялся; соответствующие статусы оставлены UNKNOWN/NOT RUN.
- Ни один производственный артефакт не создавался и не изменялся; pause не снималась.

---
**Правило следующей сессии:** сначала прочитать `AGENTS.md`, затем этот `AUDIT.md`, затем сверить `INITIATIVES.md` и актуальный pipeline. Продолжать с ближайшего незакрытого P0/P1. Не запускать производство без явного выполнения resume conditions.
