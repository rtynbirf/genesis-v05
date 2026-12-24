# KNOWN ISSUES · genesis-v05 (честные границы, не баги без последствий)

1. **q̂ — оценка на выборке, не теорема**: путь Банаха оценён по парам типов
   (constant → q̂=0; expansive → q̂=1.0), а не по всем парам состояний. Гарантий
   сжатия нет — и это зафиксировано в REPORT §3, а не спрятано.
2. **Bridges вне panorama**: категория мостового правила (12 mixed / 1 content-copy)
   не влезла в Budget(24) целиком и отброшена ЦЕЛИКОМ (без молчаливой потери).
   Кандидат: отдельный композит bridges+dedup ИЛИ пересмотр Budget после измерения
   полезности и стоимости.
3. **Самоизменение пространства операций реализовано частично**: v0.6 умеет
   версионировать и заменять наборы правил и каталог процессов, исполнять кандидатов
   на контрольных состояниях и перестраивать DAG. Автоматическое изобретение новых
   типов исполняемых операций и их безопасная компиляция ещё не реализованы.
4. **Свидетель исполняет ту же семантику правил, что генератор**: W независим от
   УТВЕРЖДЕНИЙ генератора (ловит REFUTED/INVALID на негативных контролях), но
   независимая реализация семантики — задача не закрыта.
5. **Репо живёт без revomat-автомата дома**: файлы дома (revomat.py, noo-kernel.js,
   hologram.json) не копировались слепо — автоматизация подключается после проверки
   фактической необходимости для текущей цели.
6. **DAG v0.6 — эвристический планировщик**: выбор процессов детерминированный,
   жадный по стоимости и риску; глобальный оптимум не доказывается. Неисполняемые
   capabilities и циклы возвращаются как явные блокеры.
7. **Runtime v0.6 — in-memory прототип исполнения**: есть параллельный запуск
   независимых задач, повторы, отмена, проверка имен выходов, SHA-256 provenance,
   idempotency cache и recovery-replan. Реестр артефактов и task cache живут только
   в памяти; нет durable queues, leases, восстановления после рестарта, бинарного
   хранилища медиа и подключённых TTS/T2I/видеорендереров. Worker version необходимо
   увеличивать при смене реализации, чтобы инвалидировать кэш.

Проверка живости: CI `genesis-v05-watch` — [Actions](https://github.com/rtynbirf/genesis-v05/actions).
Успех означает, что тесты v0.5/v0.6, DAG-планировщик, runtime, свидетель и проверка
точки сошлись на конкретном SHA; это не подтверждает выпуск мультфильма.


8. **R0 exact derivation revision integrity — implementation pending acceptance**: current branch candidate `agent/int-r0-derivation-revision-v1` separates content identity from derivation identity, pins exact input revision pairs, fences claims by generation, and invalidates affected descendants. Exact-HEAD CI and independent review are not yet observed; until then the issue remains open and no ACCEPTED claim is made.
