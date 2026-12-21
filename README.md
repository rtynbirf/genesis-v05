<!--ФОРЖ:МУЗА:НАЧАЛО-->
<div align="center">
  <img src="https://cdn.jsdelivr.net/gh/rtynbirf/genesis-v05@main/repo-muse.svg" width="100%" alt="Муза genesis-v05: мастерская КУЗНЯ · FORGE, кузня ПОЛИМАТ, раунд 12 · REVE=РЕВО" />
  <br/>
  <img src="https://cdn.jsdelivr.net/gh/rtynbirf/genesis-v05@main/forge-divider.svg" width="62%" alt="делитель мастерской КУЗНЯ · FORGE" />
</div>
<!--ФОРЖ:МУЗА:КОНЕЦ-->

<!--ФОРЖ:ПАСПОРТ:НАЧАЛО-->
<div align="center">
  <img src="revo-page.svg" width="100%" alt="РЕВО-паспорт страницы genesis-v05 в каноне ORNAMENTAL MYTHO-REALISM: орнаментальная решётка, медальон-миф, строение файлов, лексикон — по фактическому контенту" />
</div>

| ФАЙЛОВ | ПАПОК | КОММИТОВ | ОБНОВЛЕНО | РЕЛИЗОВ |
|---:|---:|---:|---|---:|
| 343 | 29 | 188 | 2026-12-16 | 1 |
<!--ФОРЖ:ПАСПОРТ:КОНЕЦ-->

# GENESIS v0.5 — Operator Genesis + неподвижная точка

<p align="center"><img src="https://cdn.jsdelivr.net/gh/rtynbirf/genesis-v05@main/.github/social-preview.png" alt="genesis-v05" width="100%"></p>

Продолжение линии GENESIS: поверх engine v0.2 (Budget, spawn, load_state) и находок
v0.4 (genesis-v04.json по 85 репо флота) реализованы пункты плана Operator Genesis
и математический конспект «Вывод x* = T(x*)» сделан исполняемым.

| # | Что | Где |
|---|-----|-----|
| 1 | решётка роста, монотонность, отсутствие x* в полном X, итерация с d(xₙ₊₁,xₙ) | `lattice.py` |
| 2 | оценка q̂ путём Банаха на двух пробных операторах (constant / expansive) | `lattice.py` (banach_estimate) |
| 3 | Кнастер–Тарский: наименьшая неподвижная точка роста достигается итерацией от ⊥ | `lattice.py` (growth_lattice_lfp) |
| 4 | метаоператор M: (O,C,H,e)→ΔO, композит + panorama-отбор целых категорий под Budget | `meta_operator.py` (MetaOperator) |
| 5 | типизированные способности: Capability = имя + тип + SHA-256 контракта + версия рождения | `meta_operator.py` (Capability) |
| 6 | Ψ: эмерджентность ИЗМЕРЯЕТСЯ — ребёнок и родители реально исполняются на контрольных состояниях | `meta_operator.py` (detect_emergent) |
| 7 | Reconcile(B_i,B_j)=B_i∪B_j∪R_ij: префикс носителя, журнал аккаунта в провенансе, конфликты не разрешаются молча | `reconcile.py` |
| 8 | свидетель W: 6 вердиктов, независимый пересчёт журнала, новизны, траектории, слияния | `witness_v05.py` |
| 9 | прогоны: математика + реальные находки флота | `lattice.py`, `run_operator_genesis.py` |

## Запуск
```
python3 lattice.py fixed_point_run.json
python3 run_operator_genesis.py operator_genesis_run.json
python3 test_v05.py            # 31 тест
python3 test_v06.py            # тесты адаптивного пространства операций
python3 test_planner_v06.py    # тесты процессной онтологии и DAG
python3 test_runtime_v06.py    # тесты runtime-исполнителя, артефактов и recovery
python3 -m unittest -v test_media_adapters_v07 test_media_runtime_bridge_v07
```
Демо по модулям: `python3 meta_operator.py`, `python3 witness_v05.py`, `python3 reconcile.py`.

## Адаптивное пространство операций v0.6

`operator_space_v06.py` — первый исполняемый слой пересборки правил под актуальную цель:

- цель хранится версиями и может быть заменена с указанием причины;
- кандидатные наборы правил реально исполняются на контрольных состояниях;
- оценка учитывает достигнутые выходы, нежелательные выходы и стоимость операций;
- `replan()` выбирает лучший исполняемый вариант; текущий набор заменяется только при измеримом улучшении;
- версии целей, наборов правил и принятые/отклонённые решения остаются в снимке состояния.

Это базовый механизм самоизменения, а не заявление о готовом универсальном планировщике.

`planner_v06.py` добавляет версионируемый каталог процессов и сборку исполняемого DAG:

- зависимости по требуемым и производимым артефактам разрешаются рекурсивно;
- процессы без доступной capability и циклические зависимости возвращаются как явные блокеры;
- независимые задачи группируются в параллельные пакеты с учётом эксклюзивных ресурсов;
- `replan()` перестраивает граф после исключения отказавшей реализации;
- каталог процессов допускает замену и удаление с историей версий.

`runtime_v06.py` исполняет DAG через зарегистрированные workers:

- независимые задачи одного фронтира запускаются параллельно;
- входы/выходы связываются через реестр неизменяемых артефактов с SHA-256 и provenance;
- контракты выходов проверяются до принятия задачи;
- поддерживаются повторы, отмена задач, кэширование по fingerprint и recovery-перепланирование после отказа;
- версия worker входит в fingerprint — при смене реализации её версию нужно увеличить.

Планировщик выбирает варианты жадно по стоимости и риску; глобальная оптимальность не заявляется. Runtime хранит JSON-артефакты и журнал исполнения на диске, проверяет целостность/провенанс при восстановлении и повторно использует подтверждённые результаты после перезапуска. Распределённые очереди и межхостовые leases пока не реализованы.

## Бинарные медиа и провайдеры v0.7

`media_adapters_v07.py` отделяет бинарные файлы от JSON-реестра runtime:

- `BinaryArtifactStore` публикует неизменяемые файлы по SHA-256 и проверяет дескриптор перед чтением.
- `CommandMediaWorker` вызывает явно сконфигурированные команды без shell; входные дескрипторы разрешаются в проверенные локальные файлы через `{input}` и `{input_<name>}`.
- T2I использует существующий `z-ai image` CLI; TTS и video подключаются только при явной конфигурации команды.
- `media.qa.structural` — отдельная capability, использующая ffprobe для проверки потоков, длительности и размеров кадра. Это структурный QC, не эстетическая или редакторская приёмка.

Проверенный CI fixture-граф: image → video → ffprobe QA. Он доказывает интеграцию контрактов и runtime, но не наличие production credentials/CLI или готовность реального выпуска. Адаптер существующего `real_video_engine.py`, distributed queues/leases, независимый visual QA и release automation остаются следующими инженерными задачами.

## Основа
- `engine_v0_2.py` — скопирован без изменений из пакета genesis_limits v0.4
  (operator/genesis_transform_operator_v0_2.py); все изменения — в надстройке.
- `data/genesis-v04.json` — реальные находки флота rtynbirf: 85 репо, 13960 коммитов,
  неглубоких клонов 0, ядро 48, мостов 16, дедуп-пар 12, свидетель 31 PASS / 0 FAIL.
- Числа REPORT.md — только из `fixed_point_run.json` и `operator_genesis_run.json`.

## Границы (честно)
- q̂ — оценка на паре/траектории, а не теорема о всех состояниях.
- Свидетель исполняет правила собственной статической машиной, совпадающей по
  семантике с engine_v0_2; независимость — от УТВЕРЖДЕНИЙ генератора, не от семантики движка.
- Реестр способностей Ψ ведётся на уровне метаоператора (run JSON); capabilities
  компилятора меняются только правилами, как и раньше.

## Производственный контур «А ПОЧЕМУ?»

Серия живёт в `GENESIS/production/apo-chemu/` и не смешивает свою готовность с готовностью ядра:

- **ТЗ и ворота:** [GENESIS/production/apo-chemu/PRODUCTION_TZ_ADDENDUM_v1_1.md](GENESIS/production/apo-chemu/PRODUCTION_TZ_ADDENDUM_v1_1.md) — производственное ТЗ v1.2: обязательные требования, человеческие sign-off, provenance и ворота G0–G7.
- **Дорожная карта серии:** [GENESIS/production/apo-chemu/ROADMAP_v1.1.md](GENESIS/production/apo-chemu/ROADMAP_v1.1.md) — дорожная карта v1.4: фактические статусы ворот и машинно-проверяемая метрика 15/24.
- **Реестр решений:** [GENESIS/production/apo-chemu/REGISTRY.md](GENESIS/production/apo-chemu/REGISTRY.md) — ничего не исправляется молча.
- **Валидатор:** `python3 GENESIS/production/apo-chemu/PRODUCTION_VALIDATOR.py` — наличие артефактов, научные карточки, честность приёмок, гардероб, математика карты.
- **Визуальный канон (утверждён):** [GENESIS/production/apo-chemu/VISUAL_CANON_v1.md](GENESIS/production/apo-chemu/VISUAL_CANON_v1.md) — стиль, палитра HEX, пропорции; модельные листы и lineup — в `characters/`.
- **Голос и музыка (скретч-фонограммы):** `voice/VOICE_CARDS_v1.md` + `music/MUSIC_PASSPORT_v1.md` — паспорта утверждены, 7 синтез-референсов и 3 демо лежат файлами; финал — живая запись.
- **Nauka_Prompts_Pack v1.0:** `nauka_prompts_pack/` — «100 учёных + 100 теорем»: каталоги, 200 промпт-карточек A/A2/B, 5 стартовых экранов, MANIFEST.sha256 (218 файлов); пересчитывается по файлам, а не по заявлениям.

<!--ФОРЖ:ПОДВАЛ-->


## Runtime bridge v0.8 — existing production engine

`real_video_engine_runtime_v08.py` registers the existing
`GENESIS/production/apo-chemu/scripts/real_video_engine.py` as explicit runtime
workers. It does not replace the production engine or bypass its visual, audio,
editorial, or release rules.

- Capabilities are stage/mode-specific: `production.real_video_engine.{art|mix|assemble|package|verify}.{master|animatic}`
  (package is master-only).
- Episode configuration is passed as structured runtime input; temporary config
  files are removed even when the subprocess fails.
- The adapter invokes the engine without a shell, applies a timeout, requires
  non-empty stage outputs, and publishes them through the SHA-256 binary store.
- VERIFY is fail-closed for checks explicitly marked `ok: false`; its report is
  retained as a content-addressed artifact. Structural/visual checks remain the
  responsibility of the existing engine and its evidence.
- Registration is opt-in. Provider commands, credentials, production releases,
  and human approvals are not fabricated or enabled by this bridge.

Run bridge tests:
```sh
python3 -m unittest -v test_real_video_engine_runtime_v08
```
