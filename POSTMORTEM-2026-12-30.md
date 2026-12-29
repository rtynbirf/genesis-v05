# ПОСТМОРТЕМ · 2026-12-30 · три инцидента доверия

> Blameless: причины системные, не персональные. Каждый эпизод — с пермалинками.
> Формат: событие → механизм → первопричина → что уже сделано → что осталось.
> Инциденты №1–2 найдены инженерной сессией 2026-12-30; №3 — при подготовке этого
> постмортема. Все три — механики доверия, а не принципы: принципы (двойная запись,
> fail-closed, свидетель) не были нарушены ни разу.

## Инцидент 1 · main латентно сломан ~24 часа (2026-12-28 → 2026-12-30)

**Событие.** [PR #313](https://github.com/rtynbirf/genesis-v05/pull/313) ужесточил approval-границу
рантайма; адаптер SINGULYAR v0.2.0 ([PR #302](https://github.com/rtynbirf/genesis-v05/pull/302))
перестал удовлетворять новому потоку — интеграционный тест
`test_exact_approved_review_requirement_allows_synthetic_worker` падал на чистом main
(воспроизведено локально, `BLOCKED != ACCEPTED`). CI main оставался зелёным.

**Механизм.** Workflow `aaps-singulyar-integration.yml` запускается только по paths-фильтру
(адаптер / его тест / сам workflow). Изменения #313 не попали в фильтр → тест ни разу не
запустился на main после слияния. Обнаружение — случайно: paths фильтра сработал на
merge-коммите синхронизации [PR #299](https://github.com/rtynbirf/genesis-v05/pull/299)
(job [162703031054](https://github.com/rtynbirf/genesis-v05/actions/runs/52351656404/job/162703031054)),
и падение вскрылось.

**Первопричина.** paths-фильтры создают слепые зоны: «CI зелёный» наследует доверие фильтра,
и слабейшее звено (не запущенный тест) определило итог.

**Сделано.** Поломка закрыта [PR #320](https://github.com/rtynbirf/genesis-v05/pull/320)
(адаптер v0.3.0, все проверки SUCCESS, включая AAPS на main:
[run 9159cafe](https://github.com/rtynbirf/genesis-v05/actions/runs?head_sha=9159cafe9edf92ebf181ffdbe55ae5270668a641)).

**Осталось.** Правило этого постмортема: обязательные проверки расширяются до безусловных
сьютов (см. Action Items) — путей к «зелёному main без запуска ключевого теста» больше нет.

## Инцидент 2 · дублирование работы: одна семантика написана трижды за сутки

**Событие.** 2026-12-28: (а) baseline-tree verification реализована независимо в
[PR #310](https://github.com/rtynbirf/genesis-v05/pull/310) и в [#313/#314](https://github.com/rtynbirf/genesis-v05/pull/314);
(б) адаптер v0.3.0 — в [#317](https://github.com/rtynbirf/genesis-v05/pull/317) и внутри
[#306](https://github.com/rtynbirf/genesis-v05/pull/306); (в) media-redaction — в
[#308](https://github.com/rtynbirf/genesis-v05/pull/308) и [#309](https://github.com/rtynbirf/genesis-v05/pull/309).
На 2026-12-30 из 16 открытых PR 12 закрыты как superseded (75%).

**Механизм.** Реестр work packages имеет поле `candidate`, но нет захвата: два агента честно
берут одну задачу, не зная друг о друге.

**Первопричина.** Отсутствие compare-and-swap на работу-пакетах — coordination gap, не
качество агентов.

**Сделано.** [PR #323](https://github.com/rtynbirf/genesis-v05/pull/323): `claim_work_package.py`
(claim/release/validate, lease-TTL, fail-closed гейт на PR, трогающих реестр; атомарность —
сам merge). Независимость верификаторов A/B признана неизмеренной:
[ASSUMPTION_REGISTER A-002](https://github.com/rtynbirf/khozyain/blob/main/docs/ASSUMPTION_REGISTER_V01.md).

**Осталось.** Метрика duplicate rate из событий закрытия (`superseded-by: <PR>`), не из
само-лейблов — иначе Гудхарт.

## Инцидент 3 · канонический журнал pentad заморожен с 2026-12-21

**Событие.** Последняя запись `dm/ledger.jsonl` — n=288, 2026-12-21T15:25:29Z. Все
последующие тики автомата не дошли до main.

**Механизм.** Ruleset `main-protection` (правило: изменения main — только через PR) отклоняет
прямые пуши pentad-бота: `push declined due to repository rule violations` ×3 попытки —
лог [job 162752472011](https://github.com/rtynbirf/genesis-v05/actions/runs/52596889404/job/162752472011).
Workflow при этом зелёный: каждое звено глотает неуспех (`|| echo "наблюдение не состоялось"`,
`|| true`, `|| echo "нечего коммитить"`). Тик в CI дописывал событие локально, пуш
отклонялся, изменения выбрасывались вместе с воркспейсом. 8 дней никто не заметил.

**Первопричина.** Защита ветки и автомат писали в одну и ту же дверь: ruleset ввёл
«только через PR» для всех, включая автомата, которому разрешён прямой пуш замышлялся
(dm/ — «single canonical append-only journal on main» — комментарий в pentad.yml).
Плюс каскад глотающих конструкций, превративший отказ в «успех».

**Сделано (этим PR).** (а) 11 слияний сессии 2026-12-30 через администраторский обход
записаны в цепочку отдельными событиями (n=289–299, `kind: governance.admin_bypass_merge`,
merged_at — момент события, t — момент записи; цепь `ok=true, n=299`); (б) state.json
пересчитан; (в) обход для автомата вводится отдельным изменением ruleset (Integration
`github-actions[bot]`, режим только pull_request-требований) — см. Action Items.

**Осталось.** После разблокировки автомата — первый живой тик должен дописать n=300 и
закоммитить `[pentad] тик...`; если нет — инцидент не закрыт.

## Учёт обходов (инцидент №3, часть 2): слияния сессии 2026-12-30

Все — через `ruleset_bypass:RepositoryRole(admin)`, требование «1 approving review» не
выполнялось ни разу (автор и арбитр — один аккаунт, см.
[A-004](https://github.com/rtynbirf/khozyain/blob/main/docs/ASSUMPTION_REGISTER_V01.md)):

| PR | merge SHA | merged_at |
|---|---|---|
| [#320](https://github.com/rtynbirf/genesis-v05/pull/320) | `9159cafe` | 2026-12-29T18:34:09Z |
| [#319](https://github.com/rtynbirf/genesis-v05/pull/319) | `650301ee` | 2026-12-29T18:35:34Z |
| [#316](https://github.com/rtynbirf/genesis-v05/pull/316) | `84fa1b46` | 2026-12-29T18:37:06Z |
| [#306](https://github.com/rtynbirf/genesis-v05/pull/306) | `f2146d3c` | 2026-12-29T18:39:53Z |
| [#299](https://github.com/rtynbirf/genesis-v05/pull/299) | `e8d0f206` | 2026-12-29T18:40:47Z |
| [#318](https://github.com/rtynbirf/genesis-v05/pull/318) | `52ee8e11` | 2026-12-29T18:54:51Z |
| [#292](https://github.com/rtynbirf/genesis-v05/pull/292) | `5058c64e` | 2026-12-29T18:56:07Z |
| [#321](https://github.com/rtynbirf/genesis-v05/pull/321) | `f9683088` | 2026-12-29T18:57:46Z |
| [#280](https://github.com/rtynbirf/genesis-v05/pull/280) | `d24d00df` | 2026-12-29T18:59:54Z |
| [#322](https://github.com/rtynbirf/genesis-v05/pull/322) | `f7725713` | 2026-12-29T19:02:22Z |
| [#323](https://github.com/rtynbirf/genesis-v05/pull/323) | `438235fa` | 2026-12-29T19:29:55Z |

Каждое событие — в цепочке с пермалинком на PR (поле `src`).

## Токен (вне инцидентов: факт проверки)

Классический PAT с полными скоупами (включая `delete_repo`, `admin:org`) использовался
по явному мандату владельца. Поиск по коду аккаунта 2026-12-30: паттерн токена не найден
ни в одном репозитории (`total_count: 0`). Ротация — единственное действие, не
автоматизируемое токеном же (создание PAT/fine-grained — только UI): см. Action Items.

## Action Items

| # | Действие | Владелец | Статус |
|---|---|---|---|
| 1 | Ruleset: required checks расширены до `agent-pr-gate` + `genesis` + `capability-completion` + `independent-witness` (безусловные сьюты) | инженерная сессия | **выполнено** (2026-12-30, API ruleset) |
| 2 | Ruleset: bypass RepositoryRole переведён в режим только pull_request — force-push и удаления больше не обходятся никем; merge queue — UI-переключатель (REST-API rulesets не принимает `merge_queue`: Validation Failed) | инженерная сессия / **владелец (UI, один клик)** | bypass **выполнено**; merge queue — открыто |
| 3 | Воскрешение тиков pentad: секрет `PENTAD_PAT` (fine-grained PAT, contents:write, только этот репозиторий) — пуш под bypass-режимом владельца; Integration `github-actions[bot]` API отклонил («must be part of the ruleset source or owner organization») | **владелец (вместе с ротацией, п.5)** | открыто |
| 4 | Глотающие конструкции pentad.yml убраны: exit 0/2 — норма, иное — красный шаг; недоставка тика за 3 попытки — красный шаг; путь через PENTAD_PAT | инженерная сессия | **выполнено** (PR этого фикса) |
| 5 | Ротация токена: fine-grained PAT / GitHub App, per-repo scope, TTL ≤ 30 дней; validity checks секретов включить | **владелец (человек, UI)** | открыто |
| 6 | duplicate rate из событий закрытия (`superseded-by`) в pentad-метрики | флот | открыто |
| 7 | Игра «khozyain исчез» (зеркало + процедура переперенаправления) — снятие [A-001](https://github.com/rtynbirf/khozyain/blob/main/docs/ASSUMPTION_REGISTER_V01.md) | флот | открыто |
| 8 | Merge queue: включить в редакторе ruleset `main-protection` (Settings → Rules) | **владелец (UI)** | открыто |

## Эпиграф

Флот с двойной записью, fail-closed и свидетель-принципом не проиграл ни в одном принципе —
он проиграл в трёх механиках, и все три оказались механиками доверия. Теперь они — записи
в журнале с пермалинками.
