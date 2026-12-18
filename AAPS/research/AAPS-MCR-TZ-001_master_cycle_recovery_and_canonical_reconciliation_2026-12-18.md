# AAPS-MCR-TZ-001 — Техническое задание на восстановление Master Cycle Registry и каноническую сверку

**Дата:** 2026-12-18  
**Версия:** 1.0  
**Статус:** EXECUTION BASELINE / RESEARCH SPECIFICATION; не является утверждением MCR или циклов  
**Рабочая область:** rtynbirf/genesis-v05/AAPS/  
**Ветка документа:** aaps/source-search-reconciled-current-main-2026-12-17  
**Объект:** исходный Master Cycle Registry (MCR) и спецификации C12, C13, C14, C16, C17, I74, I75, F28.

## 1. Решение и цель

Выполнить доказательное восстановление архитектуры AAPS из распределённых первичных источников, а не создавать очередную реконструкцию по сходству названий или по памяти.

Искомый результат — одно из двух доказуемых состояний:

1. **ORIGINAL RECOVERED:** найден исходный MCR и/или авторитетные спецификации циклов; их происхождение, версии, содержимое и связи подтверждены.
2. **NOT LOCATED WITHIN DECLARED SCOPE:** полный доступный контур поиска исчерпан, первоисточники не найдены; неизвестные поля остаются UNKNOWN, реконструкция остаётся non-canonical, production-граф не активируется.

Отсутствие единого файла MCR не доказывает отсутствия архитектуры: проверяется гипотеза распределённого реестра — набор отдельных спецификаций, решений, схем, артефактов и связей. Эта гипотеза не принимается за факт до проверки.

## 2. Нормативные решения

1. **Источник выше реконструкции.** Название файла, README, поздняя сводка или похожий механизм сами по себе не подтверждают каноничность.
2. **Неизвестное не заполняется конвенцией.** Отсутствующие поля остаются UNKNOWN; противоречия — CONFLICT/BLOCKED до разрешения.
3. **Происхождение и статус — разные измерения.** ACCEPTED в истории переписки не доказывает существование полного исходного контракта или его текущую регистрацию.
4. **CHAT-RECOVERED — происхождение, а не пятый класс доказательств.** В рамках REC-003 такая запись относится к RECONSTRUCTED и должна иметь точный указатель на разговор/фрагмент.
5. **Git blob OID не равен SHA-256 файла.** Хранить отдельно commit SHA, blob OID и SHA-256 точных байтов файла.
6. **Никакого автоматического повышения статуса.** Валидатор может проверить структуру и целостность записи, но не может доказать авторитетность источника.
7. **Reuse-first.** Сначала установить владельцев уже существующих механизмов; не создавать второй композиционный движок, графовый планировщик, QA-движок, communicator или систему sign-off.
8. **Разделение полномочий.** AAPS описывает межсистемные контракты; COMMONS владеет общими графовыми вычислениями; GENESIS — своими производственными воротами и sign-off; SINGULYAR — своими транспортом и согласием человека.
9. **Без production-побочных эффектов.** Исследование не запускает dispatch, rendering, asset mutation, run-history writes, sign-off, release или публикацию.
10. **История неизменяема.** Исходные файлы и предыдущие решения не переписываются; новые выводы добавляются отдельными записями с происхождением.

## 3. Объём

### 3.1 Обязательные объекты восстановления

| ID | Объект | Уже поддерживается имеющимися свидетельствами | Критические пробелы |
|---|---|---|---|
| C12 | Composition Design | Название Composition Blueprint; CHAT-RECOVERED ACCEPTED/LOCKED; Crystal в SINGULYAR — только HISTORICAL reuse candidate | Исходный контракт, поля Blueprint, операции, владелец, критерии, точные связи |
| C13 | Camera / Cinematography | Название Camera Package; CHAT-RECOVERED ACCEPTED/LOCKED | Схема камеры, shot/lens/framing semantics, операции, версии, приёмка |
| C14 | Storyboard & Animatic | CHAT-RECOVERED ACCEPTED; сообщались 16 разделов, 12 операций и 13 выходов | Полный текст, перечень операций и выходов, timebase/FPS, revision и handoff contracts |
| C16 | Visual Generation & Reve | Approved Visual Asset и Generation Record названы в реконструкции; CHAT-RECOVERED ACCEPTED/LOCKED | Схемы, операции, модель доказательств, версии, точные проверки I74/I75 и локальных правок |
| C17 | Visual Bible | Человеко-читаемый и машинный слой; сообщались lifecycle labels Reference/Candidate/Approved/Deprecated/Rejected | Полный машинный контракт, точные enum, правила версий и authority |
| I74 | Character Identity | Immutable Character ID/Features, criticality, context-specific Allowed Variations; CHAT-RECOVERED ACCEPTED/LOCKED | Исходная спецификация, схема, пороги, операции и точный протокол изменения |
| I75 | Style Identity | Отдельный Style Identity Package, versioning, critical axes и explicit recalibration; CHAT-RECOVERED ACCEPTED/LOCKED | Дословные шесть законов, схема, пороги, допустимые/запрещённые отклонения |
| F28 | Layout & Scene Blocking | REGISTERED (reported); названы Layout Scene Package, layout/blocking и validation reports | Каноническая регистрация, точные операции, input optionality, схемы и acceptance criteria |

F29 и последующие циклы не включаются в восемь объектов восстановления. Их предложения и рабочие спецификации сохраняются отдельно и не получают подтверждение MCR через это ТЗ.

### 3.2 Обязательные источниковые поверхности

- Все доступные репозитории аккаунта, включая уже инвентаризированные 91 репозиторий.
- Полные деревья файлов, а не только корневые README и результаты индексированного code search.
- Все доступные branches, tags, releases и refs.
- История commits, включая добавления, удаления, rename/copy и merge lineage.
- Все PR: открытые, закрытые, merged, draft; их patches, reviews, comments и связанные commits.
- Fork/network-контекст, если он доступен через GitHub.
- Git object database после полного зеркального получения доступных refs; Git LFS pointers и доступные LFS objects.
- Issues, release assets, workflow artifacts и документы, которые могли хранить спецификации.
- Сохранённые conversation transcripts и working packs — только с явной меткой CHAT-RECOVERED или HISTORICAL, не как автоматическая замена исходника.
- Внешние/локальные хранилища — только если они доступны в подключённых источниках; недоступность фиксируется как ограничение, а не как отрицательное доказательство.

## 4. Классы доказательств и критерий каноничности

| Класс | Значение | Минимум для присвоения |
|---|---|---|
| ORIGINAL | Исходная авторитетная спецификация или реестр | Точный repo/path/ref/commit/blob, точные байты, доказательство полномочия источника и канонического назначения |
| HISTORICAL | Историческая версия или реализация без доказанной текущей authority | Точный repo/path/ref/commit/blob и фактически прочитанное содержимое |
| RECONSTRUCTED | Производное содержание из нескольких идентифицированных источников | Source-by-source traceability, разбор конфликтов, явная non-canonical маркировка |
| UNKNOWN | Источник недоступен, неоднозначен или доказательств недостаточно | Указаны проверенная поверхность, запросы и причина неопределённости |

Каноничность не выводится из имени, даты, числа тестов, успешного CI, статуса ACCEPTED в чате или наличия похожего кода. Канонический статус требует подтверждённой authority и явной фиксации источника/версии.

### 4.1 Обязательные поля записи об источнике

Каждый кандидат получает стабильный source_id и запись со следующими полями:

- artifact_id / cycle_id;
- repository owner/name;
- path;
- ref type и ref name;
- commit SHA;
- Git blob OID;
- SHA-256 точных байтов;
- размер в байтах и encoding/media type;
- дата обнаружения UTC;
- источник обнаружения: query, API surface, PR, conversation archive и т.п.;
- evidence class;
- authority basis;
- source version и supersession relation, если доказаны;
- claims, которые источник подтверждает;
- claims, которые источник НЕ подтверждает;
- parent/derived-from links;
- unresolved conflicts и ограничения доступа.

Оригинальные байты сохраняются без нормализации. Переформатирование, OCR, декодирование и извлечение текста создают производную запись, связанную с исходным объектом; производная не заменяет оригинал.

## 5. Контрактная матрица для каждого цикла

До продвижения любого цикла в canonical registry необходимо определить или явно оставить UNKNOWN:

1. Canonical ID, title, category, version, status и source authority.
2. Owner и accountable approver.
3. Purpose и границы ответственности.
4. Входы: artifact ID, producer, schema/version, required/optional/conditional, условия и freshness.
5. Выходы: artifact ID, schema/version, producer operation, immutable locator и lifecycle.
6. Operations: точные имена, порядок, preconditions, postconditions и failure paths.
7. Validation: validator/version, проверяемые инварианты, negative cases и thresholds.
8. Acceptance: автоматические проверки отдельно от human approval/sign-off.
9. Dependencies: source-labelled edges с типом связи — prerequisite, constraint, informational или authorization.
10. Revision/supersession: влияние изменения входа на производные артефакты и повторную проверку.
11. Permissions: кто может создавать, менять, утверждать, отклонять и отзывать артефакт.
12. Provenance/retention: источник, версия, хеш, история и политика хранения.

Артефактное имя не является контрактом. Упоминание входа не доказывает required semantics. Упоминание потребителя не доказывает разрешение на изменение upstream-данных.

## 6. Источниковая стратегия и запросы

Поиск ведётся двумя способами: по ID и по семантическим признакам. Запросы — подсказки для обнаружения, не основание для классификации.

| Цикл | ID/названия | Семантические сигнатуры |
|---|---|---|
| C12 | C12, Composition Design | Composition Blueprint, composition plan, framing, visual composition, spatial primitives |
| C13 | C13, Camera | Camera Package, camera plan, shot design, lens, framing, focal length, depth of field |
| C14 | C14, Storyboard & Animatic | Animatic Package, storyboard, shotlist, timing, frame rate, timebase, revision |
| C16 | C16, Visual Generation | Approved Visual Asset, Generation Record, generation brief, image pipeline, asset review |
| C17 | C17, Visual Bible | Visual Bible, style bible, visual rules, machine-readable bible, asset lifecycle |
| I74 | I74, Character Identity | Character Identity Package, immutable features, identity score, allowed variations |
| I75 | I75, Style Identity | Style Identity Package, style compliance, style axes, allowed/forbidden deviations, six laws |
| F28 | F28, Layout & Blocking | Layout Scene Package, scene layout, blocking plan, spatial placement, continuity validation |

Для найденного кандидата обязательно проверять историю файла, а не только актуальный файл. Для переименований — связывать старый и новый path через Git history. Для бинарных и крупных файлов — сохранять pointer, размер, digest и сведения о доступности объекта.

## 7. Методика форензики Git

На полном зеркале каждого доступного репозитория:

1. Получить все объявленные branches/tags и отдельно refs PR, доступные через GitHub.
2. Сохранить исходный список refs и timestamp до анализа.
3. Просмотреть полный commit graph и file history; использовать rename-aware path history.
4. Сопоставить деревья и blob OID между refs.
5. Запустить проверку целостности object database и поиск dangling/unreachable objects для объектов, реально полученных в mirror.
6. Проверить Git LFS pointers и доступность соответствующих LFS objects.
7. Сверить candidate files с PR patches, releases и архивами.

Ограничение: локальный git fsck исследует только объекты, которые реально присутствуют в полученной object database. Он не раскрывает удалённые серверные reflogs, недоступные hidden refs или объекты, уже удалённые GitHub garbage collection. Отрицательный результат fsck не доказывает, что объект никогда не существовал.

## 8. Сверка версий и конфликтов

Для каждой пары версий:

- сравнить точные байты и структурный diff;
- определить first-known introduction и последнюю наблюдаемую версию;
- проверить parent commit и merge ancestry;
- отличать авторскую редакцию от автоматического форматирования/переноса;
- фиксировать конфликтующие поля, не выбирать «более правдоподобное» значение;
- устанавливать superseded только при наличии доказательства;
- не смешивать проектные библии GENESIS/RUMU с AAPS-циклами только по совпадению терминов.

Если найденные исходники противоречат друг другу, результат — CONFLICT/BLOCKED и отдельная запись решения. Автоматический merge содержимого запрещён.

## 9. Cross-system и reuse-first аудит

Для каждого механизма-кандидата записать owner, точный source locator, observed behavior, interface, maturity, tests, permissions, side effects, license, security limits и reuse recommendation.

Предварительные границы, подлежащие сохранению при дальнейшей проверке:

- SINGULYAR Crystal Composition и LADOM — HISTORICAL capability candidates; не доказательство C12.
- GENESIS G0–G7 и его validator/QC — владелец проектных ворот и sign-off; не универсальная AAPS cycle registry.
- COMMONS TaskGraph — владелец generic DAG mathematics; не производственный исполнитель и не authority над AAPS.
- SINGULYAR — владелец собственных human-consent и communication transport contracts.
- AAPS — межпроектная композиция и read-only evidence mapping, пока не утверждены отдельные контракты.

Никакая интеграция не начинается только потому, что найден похожий механизм. Требуются field mapping, owner approval, license/security review, tests и rollback.

## 10. Выходные артефакты

1. Полный inventory доступных repositories/refs и coverage report.
2. Evidence ledger со всеми кандидатами, точными locator/hash и claims.
3. Отдельные dossiers C12, C13, C14, C16, C17, I74, I75 и F28.
4. Version/decision chronology и discrepancy register.
5. Artifact ownership/interface matrix.
6. Dependency map с provenance и типом каждой связи; до контракта — non-executable.
7. Reuse/duplicate register и рекомендация reuse/adapt/reject/unknown.
8. Canonical MCR или, если единого оригинала нет, явно производный registry index со ссылками на подтверждённые оригиналы.
9. Validator + positive/negative tests для machine-readable registry.
10. Final source recovery report с честным охватом и оставшимися UNKNOWN/BLOCKED.

## 11. Критерии приёмки

### Source recovery PASS

- Все доступные источниковые поверхности перечислены; покрытие измеримо и ограничения названы.
- Для каждого найденного кандидата сохранены точные locator, commit/blob identity и SHA-256.
- Ни один CHAT-RECOVERED, HISTORICAL или RECONSTRUCTED артефакт не выдан за ORIGINAL.
- Все восемь циклов имеют отдельную контрактную матрицу; неизвестные поля не заполнены догадками.
- Все подтверждённые зависимости имеют источник и семантический тип.
- Конфликты либо разрешены доказательством/решением, либо явно BLOCKED.
- Нет неучтённых автоматических статусов и ложных PASS.

### Canonical registry PASS

Дополнительно к Source recovery PASS:

- authority исходного MCR подтверждена; либо документировано, что единого MCR не существовало/не найдено, и владелец отдельно разрешил создать derived registry index;
- исходники всех включённых записей доступны и закреплены неизменяемыми locator/hash;
- schema и validator покрывают обязательные поля, версии, уникальность ID, edges, lifecycle и provenance;
- negative tests доказывают, что UNKNOWN, RECONSTRUCTED, конфликтующие версии и отсутствующий sign-off не повышаются автоматически;
- независимая проверка и отдельное решение владельца зафиксированы.

**Успешная валидация JSON не доказывает истинность или каноничность реестра.**

### Production readiness

Не входит в приёмку этого ТЗ. Исполняемый DAG, dispatch, production handoff и release остаются BLOCKED до отдельного утверждения полных контрактов и полномочий.

## 12. Запреты и стоп-условия

Немедленно остановить продвижение конкретного источника/поля при:

- отсутствии точного immutable locator;
- несовпадении SHA или повреждении байтов;
- неясной authority или спорном владельце;
- недоступном LFS object/attachment, если он необходим для проверки;
- противоречии между версиями без доказательства supersession;
- попытке вывести обязательность/версию/зависимость только из названия;
- попытке изменить производственные данные или чужой source-of-truth.

Стоп одного источника не останавливает независимые исследовательские потоки; его результат фиксируется как UNKNOWN/BLOCKED.

## 13. Практики и нормативные ориентиры

Это методические ориентиры, не заявление о сертификации AAPS:

- Git fsck — проверка связности и целостности Git objects, включая доступные unreachable objects: https://git-scm.com/docs/git-fsck
- GitHub REST commits/compare — immutable commit inspection и сравнение refs: https://docs.github.com/en/rest/commits/commits
- GitHub REST pull requests — история PR, patches и review-related surfaces: https://docs.github.com/en/rest/pulls/pulls
- W3C PROV-DM — provenance через entities, activities, agents и derivation: https://www.w3.org/TR/prov-dm/
- PREMIS 3.0 — preservation metadata для Objects, Events, Rights и Agents: https://www.loc.gov/standards/premis/v3/
- SLSA Provenance v1.2 — digest-bound provenance для артефактов и процессов их создания: https://slsa.dev/spec/v1.2/provenance

Для AAPS применяется принцип: provenance описывает происхождение и ответственность; digest подтверждает идентичность байтов; ни то ни другое само по себе не доказывает смысловую корректность или approval.

## 14. Текущий baseline и честный статус

На момент подготовки:

- AAPS-MCR-REC-001 — partial reconstruction, blob cf85128b4ea3049fedefe0b4e0a98be0e876cd47; не ORIGINAL.
- AAPS-MCR-REC-002 — chat-recovered ledger, blob fe02c43630f4d1604704b08003b5a35548267a33; не ORIGINAL.
- AAPS-MCR-REC-003 — active recovery plan, blob 97e80786bb5e6ab9896b7a07e338910ed03c70f8.
- AAPS-MI-010 — contract gap analysis, blob 14deb203f91a29a7f4b71ba686798573cc8b6dde.
- AAPS-MI-011 — bounded source-search report, blob ed30e1cdd9d091d31af74a322dd8d22d0cd1c2da.
- В PR #45 находятся восемь отдельных cycle recovery dossiers; PR открыт как Draft и не слит.
- Проверенный PR #45 HEAD на момент baseline: f3a19f6ca9bee886cfe38bdd988ba672990e2aa9. Для этого точного SHA в подключённом GitHub API не возвращены workflow runs или commit statuses; CI PASS не заявляется.
- Предыдущий поиск охватывал 91 root README, индексированный code search и 22 targeted tree inspections. Это не равно полному recursive-tree/history audit всех 91 репозиториев.
- В текущем подключённом интерфейсе нет доказательства доступа к полному удалённому Git object database, hidden refs, серверным reflogs или всем внешним архивам.

**Итог:** оригинальный полный MCR и полные первичные спецификации восьми циклов пока NOT LOCATED IN THE INSPECTED SOURCES. Реконструкция остаётся PARTIAL/non-canonical. Следующий шаг — исполнение ROADMAP-001; никаких canonical promotions и production permissions этим документом не предоставляется.
