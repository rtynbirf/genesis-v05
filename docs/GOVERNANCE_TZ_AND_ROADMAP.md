# GENESIS / AAPS — ТЗ и Дорожная карта Governance

**Версия:** 1.0  
**Дата:** 2026-12-18  
**Статус:** Архитектурное решение + готовое ТЗ  
**Основание:** анализ мировых практик GitHub Rulesets / Branch Protection / Agent Identity (2025–2026)

---

## 1. Цель

Превратить governance GENESIS из «договорённостей по веткам и trailer» в **технически enforced** систему, где:

- `main` защищён;
- `agent-pr-gate` является **required** check;
- агенты имеют отдельную аутентифицируемую идентичность;
- G4 и G5 требуют независимого review/sign-off;
- ложный PASS невозможен.

---

## 2. Ключевые решения (приняты)

### 2.1 Branch Protection → Rulesets (предпочтительно)

**Решение:** использовать **Repository Rulesets**, а не только classic Branch Protection.

**Почему (мировые практики 2025–2026):**
- Несколько ruleset могут применяться одновременно, побеждает самый строгий.
- Можно включать/выключать (Active / Disabled / Evaluate) без удаления.
- Bypass-список гранулярный (по роли, team, App).
- Видимость правил для всех с read-доступом.
- Лучше масштабируется при росте числа репозиториев.

**Минимальный обязательный набор правил для `main`:**
1. Restrict deletions — ON
2. Block force pushes — ON
3. Require a pull request before merging — ON
4. Required approvals ≥ 1
5. Dismiss stale pull request approvals when new commits are pushed — ON
6. Require conversation resolution before merging — ON
7. Require status checks to pass — ON
   - Required check: `agent-pr-gate` (точное имя job)
   - Require branches to be up to date — рекомендуется ON
8. Bypass list — минимальный (только владелец / designated admin)

**Важно:** check можно сделать required только после того, как он хотя бы один раз успешно отработал в репозитории за последние 7 дней.

### 2.2 Идентичность агентов → GitHub App (предпочтительно)

**Решение:** не полагаться на один аккаунт + trailer.  
Целевая модель — **GitHub App per agent role** (или один multi-purpose App с разными installation tokens).

**Почему (лучшие практики):**
- GitHub App не потребляет seat.
- Короткие installation tokens (≈1 час).
- Действия атрибутируются как `name[bot]`.
- Fine-grained permissions + выбор репозиториев при установке.
- Не зависит от ухода человека-владельца machine-user.
- Machine user допустим только как временный fallback (1 бесплатный на человека по ToS).

**Порядок внедрения:**
1. Создать GitHub App(s).
2. Установить на genesis-v05 (и singulyar при необходимости).
3. Хранить private key в vault.
4. Агенты получают только installation token на сессию.
5. Ruleset bypass / required reviews учитывать App identity.

### 2.3 G4 и G5 → review_required

**Решение:** `apo-chemu-001:G4` и `apo-chemu-001:G5` **включаются в review_required**.

**Почему:**
- Текущий PASS без sign-off создаёт ложную уверенность.
- G6 не должен компенсировать отсутствие независимого вердикта на предыдущих гейтах.
- Соответствует принципу fail-closed: отсутствие доказательства = не PASS.

**Требуемое доказательство:**
- G4: sign-off звукового владельца + запись кто/когда.
- G5: либо взрослый видим в аниматике по критериям, либо формальное версионированное исключение + независимый review.

---

## 3. Техническое задание (ТЗ)

### 3.1 Branch Protection / Ruleset

| ID | Требование | Приоритет |
|----|------------|-----------|
| BP-01 | Создать Ruleset `main-protection` (Active) | P0 |
| BP-02 | Target: branch `main` | P0 |
| BP-03 | Require PR + ≥1 approval + dismiss stale | P0 |
| BP-04 | Require status check `agent-pr-gate` | P0 |
| BP-05 | Block force push + deletions | P0 |
| BP-06 | Require conversation resolution | P1 |
| BP-07 | Минимальный bypass list | P0 |
| BP-08 | Документировать точные имена required checks | P0 |

### 3.2 Agent Identity

| ID | Требование | Приоритет |
|----|------------|-----------|
| AI-01 | Создать GitHub App для production-агентов | P0 |
| AI-02 | Установить App только на нужные репозитории | P0 |
| AI-03 | Private key → vault, tokens только installation (короткие) | P0 |
| AI-04 | Все agent-PR идут от App identity (`*[bot]`) | P1 |
| AI-05 | Запретить agent-аккаунту self-approve / self-merge | P0 |
| AI-06 | Trailer + branch naming остаются как дополнительная трассировка | P2 |

### 3.3 Production Gates (G4/G5)

| ID | Требование | Приоритет |
|----|------------|-----------|
| PG-01 | G4 и G5 → status `review_required` до sign-off | P0 |
| PG-02 | `validate_pipeline.py` трактует отсутствие sign-off как non-PASS | P0 |
| PG-03 | Daily audit явно показывает missing sign-off как blocker | P0 |
| PG-04 | Формальный exception process (версионированный) | P1 |
| PG-05 | G6 не может закрываться при открытых G4/G5 blockers | P0 |

---

## 4. Дорожная карта

### Фаза 0 — Немедленно (уже частично сделано)
- [x] Документы `BRANCH_PROTECTION_SETUP.md` и `G4_G5_REVIEW_POLICY.md`
- [x] Данный ТЗ + Roadmap
- [ ] Владелец включает Ruleset по инструкции (admin UI)

### Фаза 1 — Enforcement (1–3 дня)
1. Включить Ruleset `main-protection`.
2. Убедиться, что `agent-pr-gate` уже хотя бы раз прошёл успешно → добавить в required.
3. Обновить `PRODUCTION_PIPELINE.json` / валидаторы: G4/G5 требуют evidence.
4. Прогнать negative-test: PR без `agent-pr-gate` не мержится.

### Фаза 2 — Identity (3–7 дней)
1. Создать GitHub App (manifest flow).
2. Установить на genesis-v05.
3. Перевести agent-workflows на installation tokens.
4. Проверить attribution (`name[bot]`) в PR и commits.

### Фаза 3 — Hardening (1–2 недели)
1. CODEOWNERS для критических путей (production, gates, validators).
2. Pin required checks к конкретному App/integration_id где возможно.
3. Quarterly audit required checks + bypass list.
4. Evaluate-mode для новых правил перед Active.

### Фаза 4 — Масштабирование
- Org-level rulesets при появлении нескольких репозиториев.
- Отдельные App per major agent role (Production, QC, Narrative и т.д.) при необходимости.

---

## 5. Критерии приёмки

- [ ] `main` нельзя запушить напрямую.
- [ ] PR без успешного `agent-pr-gate` нельзя смержить.
- [ ] G4/G5 без sign-off не показывают PASS.
- [ ] Agent commits/PR атрибутируются отдельно от human owner.
- [ ] Документация и pipeline status совпадают с реальностью (нет greenwashing).

---

## 6. Риски и митигация

| Риск | Митигация |
|------|-----------|
| Check name mismatch после rename job | Фиксировать имена в docs + quarterly review |
| Bypass list разрастается | Quarterly audit, минимальный список |
| App private key утечка | Vault + short-lived tokens only |
| G4/G5 блокируют прогресс | Formal exception process с версией |
| Ruleset + classic conflict | Предпочитать Rulesets, убирать дубли |

---

## 7. Ссылки на источники практик

- GitHub Docs: Rulesets, Required status checks, Protected branches
- Отраслевые гайды 2025–2026: Rulesets vs classic, Agent identity via GitHub App, fail-closed required checks
- Внутренние документы: `docs/BRANCH_PROTECTION_SETUP.md`, `docs/G4_G5_REVIEW_POLICY.md`

---

**Владелец исполнения admin-настроек:** человек с правами admin на репозиторий.  
**Владелец спецификации и валидаторов:** agent + human review.
