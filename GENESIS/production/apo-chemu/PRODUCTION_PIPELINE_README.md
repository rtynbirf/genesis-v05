# Производственный конвейер «А ПОЧЕМУ?» — как им пользоваться

Версия: v1.2 · Дата: 2026-12-17
Главный принцип: **ТЗ управляет реальной работой, дорожная карта показывает проверяемое движение к готовому продукту.**

## Пять правил конвейера
1. Никаких островов документов — научная база, СПМ, персонажи, музыка, режиссура и выпуск — узлы одного конвейера.
2. Ничего не исправляется молча — только через DECISIONS_LOG.md и ISSUES_LOG.md.
3. Не засчитывается то, чего нет — незаписанные файлы и несуществующие ролики не выполненная работа.
4. PASS только по доказательствам — ни один этап не получает PASS потому, что предыдущий агент сообщил о завершении.
5. Контуры раздельно — готовность ядра GENESIS не смешивается с готовностью мультсериала.

## Что нового в v1.2 (ревизия РШ-016…012, 2026-12-17)
- Полный комплект обязательных артефактов: 25/25 (архив v1.1 содержал 15 — недостающие реконструированы с пометкой «реконструкция», РШ-017).
- EP002 закрыт по G0/G1: научная карточка с проверенными источниками, карточка безопасности, JSON-паспорт (ЗАМ-006 ЗАКРЫТО).
- EP001 закрыт по G4: голосовые паспорта, 27 TTS-дублей, джингл, SFX, подложка, демо-сведение, cue sheet (РШ-016).
- Модельные листы 5 героев сгенерированы и поданы PROPOSED на утверждение хозяина (РШ-018); G3 всех эпизодов — BLOCKED на этом утверждении.
- Новые ассеты: `assets/model-sheets/` (5 PNG 1344×768) и `assets/audio/` (голоса EP001, музыка/SFX, референс EP003).

## Карта файлов
| Файл | Роль |
|---|---|
| PRODUCTION_TZ_ADDENDUM_v1_1.md | Дополнение к производственному ТЗ (требования + ворота) |
| ROADMAP_v1.1.md | Дорожная карта v1.1 (журнал движения доведён до ревизии v1.2) |
| PRODUCTION_GATES_G0_G7.md | Чек-листы ворот G0–G7 |
| PRODUCTION_PIPELINE.json | Машинный статус ворот каждого эпизода + доказательства |
| validate_pipeline.py | Валидатор конвейера |
| DECISIONS_LOG.md · ISSUES_LOG.md | Реестры решений и замечаний (ничего не исправляется молча) |
| CHARACTER_BIBLE.md · CHARACTER_MODEL_SHEETS_SPEC.md · CHARACTER_WARDROBE_SYSTEM.md | Канон персонажей, спека листов, система гардероба |
| MUSIC_SONG_SOUND_SYSTEM.md | Музыкально-звуковой стандарт (оригинальная фонограмма) |
| WARDROBE_MATRIX_v1_1.md | Матрица гардероба пяти героев |
| EPISODE_001_* · PILOT_001_* | Пакет EP001 «Куда пропали углы?» (наука v2, безопасность, сценарии v1/v2, раскадровка, шотлист, тайминг, голоса, партитура) |
| EPISODE_002_* · PILOT_002_* · pilot-02-*.md | Пакет EP002 «Почему мыльный пузырь переливается цветами?» (ядро, наука, безопасность, сценарий, раскадровка, партитура-план) |
| EPISODE_003_* | Пакет EP003 «Почему небо голубое?» (= СПМ-002 ред. v1.1) |
| episodes/*.json | Машинные паспорта эпизодов (утверждения, safety-флаги) |
| assets/model-sheets/ | Модельные листы v1 (PROPOSED до утверждения) |
| assets/audio/ | Голосовые дубли, музыка, SFX, джингл, референс песни EP003 |

## Как проходит ворота
1. Готовятся артефакты этапа (файлы этой папки).
2. По чек-листу PRODUCTION_GATES_G0_G7.md выполняется самопроверка.
3. В PRODUCTION_PIPELINE.json меняются статус, дата, исполнитель и evidence.
4. Запускается валидатор — он проверит доказательства, цепочку и обязательные разделы.
5. Смена статуса отражается в журнале дорожной карты; спорные решения — в DECISIONS_LOG.md.

## Валидатор
```
python3 validate_pipeline.py
```
Код 0 — все ворота всех изделий PASS (готовность к релизу).
Код 1 — производство идёт: есть непройденные ворота или нарушения (рабочее состояние конвейера).
Код 2 — конфигурация сломана (нет или битый PRODUCTION_PIPELINE.json).

## Двухслойная честность
- **PASS** = артефакты существуют и самопроверка по чек-листу выполнена.
- **signoff** = человеческая приёмка (научный редактор, safety-специалист, режиссёр, звукорежиссёр). PASS не заменяет sign-off; `signoff: null` значит «человек ещё не поставил приёмку».
- **PROPOSED** = арт-референс подан на утверждение, каноном не является (canon rule CHARACTER_BIBLE.md).

## Связь с эпизодными паспортами
episodes/apo-chemu-00x.json остаются машинными паспортами эпизодов (утверждения, deliverables, safety-флаги); pipeline.json — машинный статус ворот всего конвейера. Оба файла проверяются валидатором на согласованность путей и существование.


## GENESIS — emergence-first scenario and production model

The production pipeline now references `GENESIS/architecture/GENESIS_EMERGENCE_ONTOLOGY.v1.0.md` and the machine-readable scenario trace `GENESIS_EMERGENCE_TRACE.v1.0.json`. These describe how each scenario's question, observation, interaction, transformation, test and next question emerge.

The event ledger is an append-only scenario-design record: it does not claim that runtime events occurred or that production gates were approved. The twelve operators are **not** twelve production stages. They may overlap, recur or branch. The existing G0–G7 gates continue to determine evidence-based readiness and human sign-off; this semantic layer does not change gate status or approval authority. Run the separate validator:

```bash
python3 GENESIS/architecture/validate_emergence_trace.py
python3 -m unittest -v GENESIS/architecture/test_emergence_trace.py
```

Event-ledger v1.0 is retained as historical evidence; the registry points to v1.1, which binds the current canonical EP003 screenplay.
