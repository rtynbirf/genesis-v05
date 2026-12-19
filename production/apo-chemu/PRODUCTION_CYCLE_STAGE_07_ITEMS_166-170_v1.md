# Production Cycle — Stage 07, items 166–170
## «А ПОЧЕМУ?» — Style Frames, Moodboard, Look Development и утверждение визуального направления
**Версия:** 1.0  
**Статус:** предложено к ревью (не утверждено)  
**Исходные пункты:** 166–170 файла «ПРОИЗВОДСТВО.txt»  
**Вход:** Director's Vision, Visual Language Guides и Curated Reference Boards (items 150–165)  
**Выход:** утверждённый Visual Direction Bible и режиссёрско-художественный baseline для последующих этапов

> Пакет переводит словесные принципы в конкретные визуальные доказательства. Style Frames проверяют ключевые кадры; Moodboard исследует диапазон и настроение; Look Development Guide задаёт воспроизводимые правила изображения; Visual Direction Bible собирает единую версию истины. Утверждение фиксирует конкретные версии, а не просто одобрение презентации.

---

## 0. Принципы визуальных артефактов

1. **Representative, not cherry-picked:** примеры должны покрывать типичные и сложные сцены, а не только самый эффектный кадр.
2. **Frame is evidence, not the whole style:** стиль определяется системой правил и диапазоном примеров.
3. **Moodboard is exploratory:** Moodboard не является production specification и не даёт прав на использование изображений.
4. **Lookdev is reproducible:** параметры и зависимости должны позволять повторить результат в pipeline.
5. **One approved visual source:** Visual Direction Bible связывает иерархию правил и версии связанных identity/style packages, не создавая конкурирующие определения.
6. **Rights and provenance:** все внешние референсы имеют источник и разрешённый scope.
7. **Production validation:** стиль проверяется на реальных шотах, движении, разных локациях, персонажах и сложных эффектах.
8. **Accessibility/readability:** ключевые формы и смысл сохраняются при уменьшении кадра, ограниченном цветовосприятии и типичных условиях просмотра.
9. **Human approval:** генеративные/автоматические инструменты — помощники; итоговое направление утверждает назначенный owner.
10. **Change control:** любое изменение утверждённого направления сопровождается impact analysis.

## 1. Единая карточка визуального артефакта

Artifact ID; type; version; purpose; covered scenes/shots; source guides; reference IDs; rights status; technical settings; author/owner; reviewers; status; acceptance criteria; dependencies; change history.

---

## 166. Создание Style Frames

### Цель
Создать репрезентативные статичные кадры, показывающие, как утверждённые визуальные принципы работают в конкретных сценах.

### Обязательный результат
**Style Frame Set** — набор кадров с пояснением композиции, цвета, света, материалов, масштаба, детализации и визуального фокуса.

### Операции
1. Выбрать representative shots: establishing, character close-up, group interaction, action, environment, scientific visualization, emotional beat и наиболее сложный production case.
2. Для каждого кадра указать Scene ID/Shot ID, драматургическую функцию и visual principle, который проверяется.
3. Подготовить low-cost thumbnails/rough frames до финальной детализации.
4. Создать несколько вариантов только там, где есть реальная неопределённость направления.
5. Проверить силуэт, visual hierarchy, palette, lighting, depth, material response и readability.
6. Проверить совместимость персонажей с Character Identity и стиля с Style Identity.
7. Проверить, что визуальная метафора не искажает научный смысл.
8. Разделить generated concept exploration, hand-authored style frame и production asset; не смешивать статусы.
9. Зафиксировать использованные модели/tools, исходные референсы и права, если это влияет на происхождение результата.
10. Проверить стиль не только на одном кадре, но и на серии соседних кадров/шотов.

### Приёмка
- Набор покрывает разные типы сцен и ключевые визуальные риски.
- Каждый frame связан с shot и конкретным принципом.
- **Evidence:** Style Frame Set, frame annotations, identity/style review, provenance manifest.

### Failure modes
Набор состоит только из hero shots → добавить нейтральные/сложные сцены. Статичный кадр скрывает проблемы движения → провести motion/animatic test. Кадр создан на чужом неочищенном референсе → заменить или оформить разрешение.

---

## 167. Создание Moodboard

### Цель
Собрать визуальное поле исследования, показывающее эмоциональный тон, формы, материалы, цветовые направления и возможные художественные сочетания.

### Обязательный результат
**Curated Moodboard Collection** с категориями, аннотациями и provenance.

### Операции
1. Разделить доску по смысловым направлениям: mood/emotion, shape language, color, lighting, materials, environments, motion, composition и visual metaphor.
2. Отмечать, какое свойство берётся из каждого референса; не предлагать копировать чужое произведение целиком.
3. Сохранять автора, source URL, дату доступа, Reference ID, rights/license status и разрешённый scope.
4. Отделить exploratory inspiration от production-cleared references.
5. Показывать разнообразные источники, чтобы не закрепиться на одном чужом визуальном языке.
6. Добавлять собственные thumbnails/abstract studies, чтобы формировать уникальное направление.
7. Удалять изображения, которые красивы, но не связаны с утверждёнными principles.
8. Обеспечить навигацию по темам и возможность сравнить альтернативы.
9. Не трактовать Moodboard как окончательное цветовое/световое ТЗ.

### Приёмка
- Каждая доска имеет ясную тему и цель.
- Референсы аннотированы, источники и права видимы.
- **Evidence:** Moodboard, Reference Manifest, curator notes, rights audit.

### Failure modes
Moodboard превращается в случайный Pinterest dump → курировать и аннотировать. Нет прав/источника → убрать из approved view. Настроение конфликтует с историей → сверить с Director's Vision.

---

## 168. Создание Look Development Guide

### Цель
Определить воспроизводимый техническо-художественный процесс получения утверждённого визуального вида: материалы, свет, цвет, рендер, compositing и проверки.

### Обязательный результат
**Look Development Guide (LDG)** с параметрами, диапазонами, примерами и pipeline dependencies.

### Содержание
- целевые visual qualities и non-negotiable rules;
- material/shader principles и допустимые диапазоны;
- texture/detail density и scale rules;
- lighting setups и exposure/contrast intent;
- color management assumptions и approved transforms после технической проверки;
- render/compositing expectations;
- atmospheric/physical/VFX integration;
- character/environment consistency;
- shot-level validation examples;
- performance budgets и fallback;
- technical versions, dependencies и owners.

### Операции
1. Перевести визуальные принципы в измеримые/повторяемые параметры там, где это возможно.
2. Определить representative test assets и test shots.
3. Проверить разные типы поверхностей, персонажей, окружений и световых условий.
4. Провести lookdev tests на neutral, high-contrast, low-light и visually dense scenes.
5. Зафиксировать color management pipeline и display assumptions; не смешивать view transform с look choice.
6. Проверить производительность и render cost, не ухудшая критические visual qualities.
7. Определить fallback для недоступных/дорогих эффектов.
8. Установить review procedure: compare, annotate, approve, version.
9. Сохранить исходные настройки и воспроизводимую test scene.
10. Указать, какие параметры являются глобальными, а какие локальными исключениями.

### Приёмка
- Результат можно воспроизвести на другой сцене/ассете в рамках заданного pipeline.
- Параметры, версии и исключения документированы.
- **Evidence:** LDG, test scene/project, render comparisons, performance notes, technical review.

### Failure modes
Guide описывает только вкус, а не метод → добавить параметры и test scene. Разные сцены выглядят несогласованно → определить global/local rules. Look зависит от одной рабочей станции/версии → зафиксировать environment и dependencies.

---

## 169. Создание Visual Direction Bible

### Цель
Собрать единый, утверждаемый и версионируемый источник визуальной правды для режиссёра, art department, storyboard, layout, animation, lighting, FX и compositing.

### Обязательный результат
**Visual Direction Bible (VDB)** — human-readable и machine-readable package.

### Структура VDB
1. Manifest: VDB-ID, version, status, owner, hash, linked package versions.
2. Director's Vision и narrative mode.
3. Visual dramaturgy и visual metaphor.
4. Art direction principles и visual grammar.
5. Composition, hierarchy, color, lighting и rhythm.
6. Camera, character motion и spatial staging.
7. Realism/stylization boundaries.
8. Visual expressiveness rules.
9. Approved Style Frames с Shot IDs.
10. Moodboard: exploratory/approved разделы.
11. Look Development Guide и test scene references.
12. Identity/continuity dependencies: Character Identity, Style Identity, Visual Bible — где применимо.
13. Reference manifest и rights status.
14. Technical pipeline dependencies, versions и fallback.
15. Do/Don't examples и documented exceptions.
16. Review/approval records, change history и superseded versions.

### Операции
1. Собрать approved artifacts 150–168, не дублируя их без контроля версий.
2. Установить hierarchy: какие документы являются authoritative для конкретного типа решения.
3. Сверить визуальные правила с production breakdown, shot list и реальными техническими ограничениями.
4. Провести cross-department review на примерах шотов.
5. Проверить, что правила не противоречат друг другу и есть порядок разрешения конфликтов.
6. Зафиксировать mandatory rules, recommended practices и optional exploration отдельно.
7. Подготовить machine-readable manifest с IDs, versions, links и status.
8. Зафиксировать change control: кто может предложить, проверить и утвердить изменение.
9. Создать immutable snapshot для утверждения.

### Приёмка
- VDB самодостаточен как навигационный источник визуальных решений.
- Все ключевые правила связаны с evidence/examples и точными версиями.
- Нет неразрешённых конфликтов между VDB и identity packages.
- **Evidence:** VDB, manifest, consistency audit, cross-department review, approved snapshot.

### Failure modes
Bible — набор несвязанных картинок → добавить правила, иерархию и ссылки. Дублирует Character/Style Identity → назначить authoritative source. Не воспроизводится в pipeline → вернуть на lookdev validation.

---

## 170. Утверждение режиссёрско-художественного направления

### Цель
Получить формальное решение о принятии режиссёрского и визуального направления как baseline для последующих производственных этапов.

### Обязательный результат
**Visual Direction Approval Record** и immutable approved Visual Direction Bible snapshot.

### Approval workflow
1. Проверить полноту items 150–169 и закрытие критических defects.
2. Убедиться, что Style Frames покрывают representative shots, Moodboard аннотирован, LDG воспроизводим, VDB согласован.
3. Получить review режиссёра, art director, production, animation/layout, lighting/FX/compositing и technical leads по применимости.
4. Проверить Character Identity/Style Identity/Visual Bible compatibility.
5. Проверить provenance/rights для всех production-approved references.
6. Передать утверждающему точную версию VDB и hashes связанных артефактов.
7. Принять одно решение:
   - `APPROVED_FOR_VISUAL_PRODUCTION`;
   - `APPROVED_WITH_CONDITIONS`;
   - `RETURN_FOR_REVISION`;
   - `REJECTED`.
8. Зафиксировать decision owner, reviewers, timestamp, rationale, версии, исключения и условия.
9. Сохранить approved snapshot и заблокировать его от незаметного изменения.
10. Существенные изменения после утверждения проводить через change request и impact analysis.
11. Перевести в `READY_FOR_STAGE_08` только после закрытия блокирующих условий.

### Приёмка
- Утверждено точное VDB и версии связанных style/identity документов.
- Критические технические и правовые блокеры отсутствуют.
- **Evidence:** Approval Record, VDB snapshot/hash, review sign-offs, condition closure.

### Failure modes
Одобрена только moodboard-презентация, а не VDB → approval не завершён. Style Frames конфликтуют с guide → согласовать и повторить review. Условия не закрыты, но production запущен → блокировать затронутые work packages.

---

## 11. Сквозные gates G166–G170

| Gate | Условие прохождения | Fail-closed действие |
|---|---|---|
| G166 Style Frames | Репрезентативные кадры подтверждают visual principles | Добавить недостающие test cases |
| G167 Moodboard | Доски курированы, аннотированы и имеют provenance/rights | Исключить неочищенные материалы |
| G168 Lookdev | Guide воспроизводим и технически проверен | Не запускать масштабирование look |
| G169 Visual Direction Bible | Единый пакет согласован и versioned | Вернуть на интеграцию |
| G170 Visual Direction Approved | Уполномоченный owner утвердил точную версию | Не переводить в READY_FOR_STAGE_08 |

Каждый gate сохраняет критерии и версию, reviewer, timestamp, evidence, результат, исключения и причину отказа.

## 12. Definition of Done этапа 7 (150–170)

- Режиссёрское видение и visual language приняты как согласованная система.
- Style Frames показывают репрезентативные, включая сложные, сцены.
- Moodboard содержит исследовательские и production-approved области с явными статусами.
- Look Development Guide воспроизводим и прошёл техническую проверку.
- Visual Direction Bible объединяет правила, примеры, зависимости и исключения.
- Права и происхождение production references подтверждены.
- Визуальные решения совместимы с Character/Style Identity и производственным pipeline.
- Уполномоченный owner утвердил точный VDB snapshot.
- Условия approval закрыты или блокируют переход.
- Создан handoff в разработку персонажей (Stage 8).

**Документ задаёт процесс и критерии; он не означает, что конкретные Style Frames, Moodboard или VDB уже созданы/утверждены.**

## 13. Передача в этап 8 — разработка персонажей

Передать:
- approved Visual Direction Bible и hash/version;
- Style Frames и Look Development Guide;
- character visual principles и identity constraints;
- Shot List и character usage matrix;
- approved reference manifest;
- rig/motion/production constraints;
- unresolved questions и approval conditions.

Этап 8 разрабатывает персонажей в пределах утверждённой визуальной системы и с отдельным управлением Character Identity. Новые персонажи не должны вводиться в обход сценарной и производственной потребности.

---
