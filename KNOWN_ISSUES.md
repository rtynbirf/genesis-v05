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
7. **Runtime v0.6 — исходный in-memory прототип; граница уже расширена**: базовый
   параллельный исполнитель и recovery-replan остаются историческим основанием.
   Durable local artifact registry/resume и binary media store/provider adapters
   добавлены в v0.6/v0.7; production video adapter и independent pixel-statistical
   visual QA добавлены в v0.8/v0.9; межпроцессные SQLite queues/leases — в v0.9.
   Intent dispatch, adaptive implementation replacement and independent final
   verification are integrated in v0.11. Текущие незакрытые границы: networked
   multi-host coordination, external provider availability, независимая эстетическая/
   редакторская QA и release adapters. Worker version остаётся частью execution fingerprint.

Проверка живости: CI `genesis-v05-watch` — [Actions](https://github.com/rtynbirf/genesis-v05/actions).
Успех означает, что тесты v0.5/v0.6, DAG-планировщик, runtime, свидетель и проверка
точки сошлись на конкретном SHA; это не подтверждает выпуск мультфильма.


8. **R0 exact derivation revision integrity — CI verified, review pending**: integrated in PR #291 at exact code/test HEAD `e45cfd78a11a2716252b94d5b7b96b2ea2593a60`. Content/derivation identity, exact parent snapshots, generation fencing, targeted invalidation and scoped invalidated-ancestor verification are covered. Full `genesis-v05-watch` run `51737226122` and `agent-pr-gate` run `51737232265` passed; distributed suite 28/28 and production video runtime 17/17, including finite/range-checked master measurement evidence. No independent review is recorded; therefore this issue remains open and is not ACCEPTED.

9. **Intent Envelope journal semantic integrity — fixed in PR #291 candidate, review pending**: strict replay previously checked JSON syntax/event names but did not enforce legal event ordering or immutable attempt identity. A forged terminal success could be accepted without a dispatch/start chain. Candidate fix validates event schemas, timestamps, digest shape, identity continuity, transition legality, monotonic retries, and cancellation before recovery or append. Regression suite: 37 tests. Exact code/test HEAD `400d39e9af97912027aa91f48445f3b18613bb90`; full watch run `51748397931` SUCCESS (47 steps), agent PR gate `51748408802` SUCCESS. Remains NOT ACCEPTED until independent review and merge.
