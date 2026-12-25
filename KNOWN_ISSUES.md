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
   Текущие незакрытые границы: networked multi-host coordination, external provider
   availability, независимая эстетическая/редакторская QA и release adapters.
   Worker version остаётся частью execution fingerprint.

Проверка живости: CI `genesis-v05-watch` — [Actions](https://github.com/rtynbirf/genesis-v05/actions).
Успех означает, что тесты v0.5/v0.6, DAG-планировщик, runtime, свидетель и проверка
точки сошлись на конкретном SHA; это не подтверждает выпуск мультфильма.


8. **R0 exact derivation revision integrity — CI verified, review pending**: PR #289 at `abd400143d9496b667b77efbb2a9802b608bb12f` separates content identity from derivation identity, pins exact input revision pairs, fences claims by generation, invalidates affected descendants, and verifies invalidated-ancestor context even during scoped integrity checks. Full `genesis-v05-watch` run `51736089093` and PR gate `51736099737` both passed on that exact HEAD; distributed runtime suite is 23/23. No independent review is recorded; therefore the issue remains open and is not ACCEPTED.
