# GENESIS × AAPS
# MASTER PLAN — ТЗ и Приоритетная Дорожная карта v1.0

**Дата:** 2026-12-18  
**Текущая готовность системы:** 38 %  
**Цель документа:** единый приоритизированный план превращения описательной архитектуры в исполняемую производственную систему.  
**Основание:** состояние репозитория, принятые архитектурные решения, мировые практики 2025–2026 (GitHub Rulesets, GitHub App identity, fail-closed QC, machine-readable contracts, OpenUSD/OTIO-ready handoffs).

---

## 0. Стратегический принцип

> Сначала закрываем то, что **блокирует правду и безопасность**,  
> потом то, что **делает систему исполняемой**,  
> потом то, что **масштабирует производство**.

Порядок приоритетов:

| Приоритет | Смысл |
|-----------|--------|
| **P0** | Без этого система врёт или опасна |
| **P1** | Без этого нет воспроизводимого конвейера |
| **P2** | Полный производственный цикл |
| **P3** | Масштабирование и оптимизация |

---

## 1. Текущее состояние (срез 2026-12-18)

| Область | % | Ключевой факт |
|---------|---|---------------|
| Visual Contour Specs (C12–C17, I74, I75, F28) | 90 | Спеки v1.0 залиты |
| Общая архитектура AAPS | 72 | MCR реконструирован, не канонический |
| EP001 производство | 42 | G4/G5 ложный PASS, G6 заблокирован |
| Governance enforcement | 25 | Ruleset не включён, agent identity нет |
| Runtime / исполнение | 15 | Адаптеры есть, конвейера нет |
| **Итого** | **38** | |

---

## 2. Техническое задание по приоритетам

### P0 — Безопасность правды и репозитория (Must)

| ID | Требование | Критерий приёмки | Ответственный |
|----|------------|------------------|---------------|
| P0-01 | Включить Repository Ruleset на `main` | Direct push невозможен, force-push заблокирован | Admin (человек) |
| P0-02 | Сделать `agent-pr-gate` **required** status check | PR без зелёного gate не мержится | Admin |
| P0-03 | G4 и G5 перевести в `review_required` | Отсутствие sign-off = non-PASS | Agent + Human |
| P0-04 | Обновить `validate_pipeline.py` и daily audit | Missing sign-off явно блокирует | Agent |
| P0-05 | Запретить greenwashing статусов | Документы и JSON совпадают с реальностью | Agent |

**Срок P0:** 1–3 дня  
**Зависимость:** права admin на репозиторий для P0-01/02.

---

### P1 — Исполняемый Visual Contour (Should → Must)

| ID | Требование | Критерий приёмки |
|----|------------|------------------|
| P1-01 | JSON Schema для каждого из 8 циклов Visual Contour | Схемы валидируют пакеты |
| P1-02 | Machine Contract + валидаторы (I74, I75, C12, C13, C14, C16, C17, F28) | Unit + integration tests зелёные |
| P1-03 | Identity Score и Style Score как независимые гейты | Критический дефект блокирует даже при высоком среднем |
| P1-04 | Generation Record (seed/model/version или `UNAVAILABLE`) | Никогда не выдумывается |
| P1-05 | Impact-Based Recalculation skeleton | Изменение I74/I75/C12 помечает downstream dirty |
| P1-06 | Handoff Package стандарт | Каждый цикл отдаёт versioned package + QC report + dependency snapshot |

**Срок P1:** 5–10 дней  
**Основание:** уже существующий `AAPS/specs/VISUAL_CONTOUR_CYCLES_v1.0.md`.

---

### P2 — Полный производственный контур EP001 + Runtime

| ID | Требование | Критерий приёмки |
|----|------------|------------------|
| P2-01 | Канонические спеки F29–F32 (Body, Facial, Lip-Sync, Secondary) | 16-section + machine contract |
| P2-02 | Канонические спеки F36–F38 (Lighting, Render, Comp) | То же |
| P2-03 | Честное закрытие G4 → G5 → G6 EP001 | Sign-off + отсутствие противоречий |
| P2-04 | Минимальный Coordinator (CAI-00 light) | Оркестрация Visual Contour + Layout |
| P2-05 | End-to-end dry-run EP001 через AAPS cycles | Артефакты + отчёты + трассируемость |
| P2-06 | GitHub App для agent identity | Commits/PR от `*[bot]`, short-lived tokens |

**Срок P2:** 2–4 недели

---

### P3 — Масштабирование и зрелость

| ID | Требование |
|----|------------|
| P3-01 | Полный Master Cycle Registry (канонический, не реконструкция) |
| P3-02 | 12 Domain Intelligence Systems (CAI-01…CAI-12) |
| P3-03 | Org-level Rulesets (при росте репозиториев) |
| P3-04 | OpenUSD / OpenTimelineIO native handoffs |
| P3-05 | Автоматический Scientific QC Gate для детского контента |
| P3-06 | Self-optimization / Experience accumulation loop |

**Срок P3:** 1–3 месяца

---

## 3. Дорожная карта (Timeline)

```
Неделя 1 (P0)
├── Day 1–2  Ruleset + required agent-pr-gate
├── Day 2–3  G4/G5 → review_required + validator fix
└── Day 3    Negative tests (PR без gate не мержится)

Неделя 2–3 (P1)
├── JSON Schema × 8 циклов
├── Валидаторы + unit tests
├── Impact skeleton
└── Handoff contract standard

Неделя 4–6 (P2)
├── F29–F32 + F36–F38 спеки
├── GitHub App identity
├── Coordinator light
├── EP001 честный прогон G4→G6
└── E2E dry-run

Месяц 2–3 (P3)
├── Канонический MCR
├── CAI full set
├── USD/OTIO
└── Scientific QC + self-optimization
```

---

## 4. Правила исполнения (мировые практики)

1. **Fail-closed** — отсутствие доказательства = FAIL, не PASS.
2. **Rulesets > classic Branch Protection** — layering, Evaluate mode, granular bypass.
3. **GitHub App > machine user** — short-lived tokens, no seat, true bot identity.
4. **Required check name must match exactly** — job name, not workflow name.
5. **Identity before generation** — I74/I75 lock before C16.
6. **Composition before pixels** — C12 before C16.
7. **Two-layer Visual Bible** — human + machine, divergence blocks publish.
8. **No silent mutation of LOCKED** — новая версия + approval.
9. **Provenance everywhere** — кто, когда, почему, из какой версии.
10. **Human Approval only on true critical points** — не размазывать.

---

## 5. Критерии выхода из текущего состояния (Definition of Done для 60 %+)

- [ ] `main` защищён Ruleset
- [ ] `agent-pr-gate` required
- [ ] G4 и G5 не могут быть PASS без sign-off
- [ ] 8 циклов Visual Contour имеют JSON Schema + тесты
- [ ] EP001 G6 может быть закрыт честно
- [ ] Хотя бы один end-to-end dry-run Visual Contour → Layout проходит

До достижения этих пунктов система остаётся в зоне **описательной зрелости**.

---

## 6. Риски и митигация

| Риск | Митигация |
|------|-----------|
| Admin не включает Ruleset | Документы готовы, эскалация владельцу |
| Check name drift | Фиксация имён + quarterly audit |
| Ложный PASS возвращается | Валидаторы + daily audit как required |
| Scope creep в P2/P3 | Строгое следование приоритетам P0→P1 |
| Agent identity без App | Временный trailer + branch naming, но не считать аутентификацией |

---

## 7. Связанные документы

- `docs/BRANCH_PROTECTION_SETUP.md`
- `docs/G4_G5_REVIEW_POLICY.md`
- `docs/GOVERNANCE_TZ_AND_ROADMAP.md`
- `AAPS/specs/VISUAL_CONTOUR_CYCLES_v1.0.md`
- `AAPS/registry/master_cycle_registry.reconstructed.v0.1.0.json`

---

**Владелец плана:** Полимат + Мультиагент  
**Владелец admin-исполнения P0-01/02:** человек с правами admin  
**Следующий конкретный шаг:** включение Ruleset + required `agent-pr-gate`.

---

*Документ является каноническим планом развития до достижения исполняемого состояния AAPS.*
