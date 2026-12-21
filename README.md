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
python3 -m unittest -v test_genesis_pipeline_v07      # сквозной Intent → Release
python3 -m unittest -v test_final_artifact_gate_v07   # Final Artifact Gate + Run Manifest
python3 -m unittest -v test_one_run_real_media_v07    # реальный прогон на ffmpeg/ffprobe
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

Проверенный CI-граф image → video → ffprobe QA доказывает контрактную интеграцию, но не наличие production credentials/CLI.

`real_video_runtime_v08.py` подключает существующий `real_video_engine.py` как три Runtime workers: реальный рендер, независимая проверка exact master и упаковка только после QA PASS. Worker запускает ART → ASSEMBLE → VERIFY раздельно; report привязан к master по SHA-256 и размеру. Пакетный CLI также требует sidecar независимой QA и сверяет хеш до/после упаковки.

`genesis_pipeline_v07.py` остаётся единственным владельцем Final Artifact Gate и канонического Run Manifest. `build_real_video_manifest()` строит один DAG из Intent → render → independent QA → package; `run_real_video_production()` исполняет его через тот же runtime и оставляет manifest даже при BLOCKED. Требуются явные evidence `approved_screenplay` и `production_authorization`.

CI включает отдельный тестовый прогон на настоящих ffmpeg/ffprobe. Он создаёт синтетический бинарный клип и не является готовым мультфильмом или производственным запуском «А ПОЧЕМУ?».

## Final Artifact Gate и Run Manifest v0.7.1

`genesis_pipeline_v07.py` закрывает разрыв «QA ≠ ворота выпуска»:

- **QA Verdict Gate** (слит из PR #256): `field_equals` в acceptance-критериях делает вердикт независимой проверки условием принятия задачи в runtime. QA с `FAIL` или `UNKNOWN` не становится принятым артефактом, и релиз физически не может быть собран.
- **Final Artifact Gate:** `release.json` публикуется только если QA-свидетельство привязано к конкретному master-файлу по содержимому (`qa.artifact_id == video.artifact_id`, оба — SHA-256 содержимого). Отчёт, засчитавший другой файл, выпуск не открывает.
- **Reproducible Run Manifest** (`run_manifest.json`, схема `GENESIS-RUN-MANIFEST-1`): каждый терминальный запуск — `RELEASE_CANDIDATE`, `REJECTED`, `FAILED` или `BLOCKED` — оставляет манифест с исходным Intent, снимком процессной онтологии, хешем DAG, версиями всех workers, конфигурацией провайдеров, хешами входных артефактов, статусами и fingerprints задач, графом артефактов, QA-свидетельством и итоговым вердиктом. `manifest_sha256` считается только по детерминированному ядру: повторный запуск с теми же входами даёт тот же digest, а run-scoped provenance (run_id, журнал, время) остаётся различным и объяснимым.
- **GENESIS One Run на реальных медиа:** `test_one_run_real_media_v07.py` исполняет полный путь Intent → DAG → Runtime → ffmpeg-кодек (x264/AAC) → независимый ffprobe QA → Final Artifact. Тест-провайдеров в этом прогоне нет: кодирование и проверка выполняются реальными инструментами. Производственные материалы «А ПОЧЕМУ?» не затрагиваются (действует РШ-027).

Границы остаются честными: независимая QA сейчас подтверждает целостность exact master и структурные свойства через ffprobe; это не независимая эстетическая или смысловая редакторская приёмка. Реальный production run всё ещё требует разрешённого сценария, двух approval-evidence и среды с production CLI/credentials. Distributed queues/leases и отдельный независимый visual/aesthetic QA остаются следующими задачами.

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
