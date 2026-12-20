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
```
Демо по модулям: `python3 meta_operator.py`, `python3 witness_v05.py`, `python3 reconcile.py`.

## Адаптивное пространство операций v0.6

`operator_space_v06.py` — первый исполняемый слой пересборки правил под актуальную цель:

- цель хранится версиями и может быть заменена с указанием причины;
- кандидатные наборы правил реально исполняются на контрольных состояниях;
- оценка учитывает достигнутые выходы, нежелательные выходы и стоимость операций;
- `replan()` выбирает лучший исполняемый вариант; текущий набор заменяется только при измеримом улучшении;
- версии целей, наборов правил и принятые/отклонённые решения остаются в снимке состояния.

Это базовый механизм самоизменения, а не заявление о готовом универсальном планировщике: интеграция с процессной онтологией, DAG, ресурсным планированием и реальным мультимедийным выпуском остаётся следующей работой.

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
