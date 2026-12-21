# Триаж очереди PR — 2026-12-20

Основание: AS-FL-6 (`AGENT_SYSTEM_TZ_v2.md`). Факты получены из API GitHub на 2026-12-20; **«Предложение» — правило-эвристика по имени ветки, а не решение**: слить, закрыть или объединить может только владелец. Содержимое PR на дублирование с `main` не сверялось.

**Всего открыто: 81** · черновиков: 66

| Класс | Кол-во |
|---|---|
| цепочка production-cycle | 24 |
| прочее | 17 |
| интеграция AAPS/WTIE | 17 |
| исправление | 10 |
| функция/документ | 8 |
| зависимости | 3 |
| agent/* | 2 |

| PR | Класс | Ветка | Черновик | Дней | Файлов | +строк | Состояние слияния | Предложение |
|---|---|---|---|---|---|---|---|---|
| #4 | зависимости | `dependabot/github_actions/actions/checkout-7.0` | нет | 15 | 4 | 12 | unknown | проверить CI и слить (обновление действий; закрепить по SHA) |
| #24 | исправление | `fix/independent-witness-semantics` | да | 3 | 5 | 65 | unknown | проверить на актуальность относительно main, затем ревью |
| #27 | прочее | `genesis/production-conveyor-v1` | нет | 3 | 18 | 1192 | unknown | определить владельца |
| #28 | прочее | `genesis/pilot001-animatic-sprint` | нет | 3 | 3 | 140 | unknown | определить владельца |
| #29 | прочее | `genesis/pilot001-browser-animatic-v0-1` | нет | 3 | 3 | 104 | unknown | определить владельца |
| #30 | прочее | `genesis/ep001-character-action-cut-v1` | нет | 3 | 5 | 167 | unknown | определить владельца |
| #31 | прочее | `genesis/ep001-playable-animatic-v1` | нет | 3 | 3 | 51 | unknown | определить владельца |
| #33 | прочее | `automation/production-task-dispatcher-v1` | да | 2 | 6 | 405 | unknown | определить владельца |
| #34 | прочее | `automation/production-task-issue-sync-v1` | да | 2 | 5 | 224 | clean | определить владельца |
| #38 | прочее | `automation/agent-execution-bridge-v1` | да | 2 | 6 | 349 | clean | определить владельца |
| #39 | прочее | `automation/agent-bridge-hardening-v1` | да | 2 | 4 | 42 | clean | определить владельца |
| #40 | прочее | `automation/agent-bridge-transport-hardening-v1` | да | 2 | 6 | 170 | unstable | определить владельца |
| #45 | интеграция AAPS/WTIE | `aaps/source-search-reconciled-current-main-202` | да | 2 | 75 | 8316 | unknown | отделить от производственных ворот; отдельный владелец и ревью |
| #49 | прочее | `genesis/nauka-euler-interactive-screen` | да | 1 | 8 | 333 | unknown | определить владельца |
| #50 | интеграция AAPS/WTIE | `fix/aaps-manifest-integrity-validation` | да | 1 | 13 | 746 | unknown | отделить от производственных ворот; отдельный владелец и ревью |
| #51 | интеграция AAPS/WTIE | `aaps/f36-lighting-engine-proposal` | да | 1 | 3 | 316 | unknown | отделить от производственных ворот; отдельный владелец и ревью |
| #52 | прочее | `production/ep002-animatic-timing-v1` | да | 1 | 4 | 252 | unknown | определить владельца |
| #53 | прочее | `production/ep002-audio-premix-v1` | да | 1 | 3 | 97 | unknown | определить владельца |
| #54 | прочее | `production/ep002-audio-assembly-v1` | да | 1 | 4 | 226 | unknown | определить владельца |
| #56 | исправление | `fix/euler-explorer-clean-pr55` | да | 1 | 5 | 301 | unknown | проверить на актуальность относительно main, затем ревью |
| #59 | исправление | `fix/ep001-render-determinism-main-20261218` | да | 1 | 5 | 67 | unknown | проверить на актуальность относительно main, затем ревью |
| #64 | исправление | `fix/ep001-post-limiter-loudness-evidence` | нет | 1 | 2 | 34 | unknown | проверить на актуальность относительно main, затем ревью |
| #66 | интеграция AAPS/WTIE | `aaps/f31-recovery-draft-2026-12-18` | да | 1 | 5 | 459 | unknown | отделить от производственных ворот; отдельный владелец и ревью |
| #69 | функция/документ | `governance/mandatory-agent-pr-gate` | нет | 1 | 5 | 149 | unknown | ревью по воротам или приёмка владельцем |
| #71 | интеграция AAPS/WTIE | `aaps/authored-cycle-contracts-v1.0-main-2026-1` | да | 1 | 25 | 2551 | unknown | отделить от производственных ворот; отдельный владелец и ревью |
| #72 | интеграция AAPS/WTIE | `fix/aaps-evidence-manifest-validation` | нет | 1 | 2 | 23 | unknown | отделить от производственных ворот; отдельный владелец и ревью |
| #74 | прочее | `production/ep002-shot-art-briefs-v1` | да | 1 | 3 | 80 | unknown | определить владельца |
| #75 | исправление | `fix/ep002-no-slideshow-agent-rule` | нет | 1 | 4 | 13 | unknown | проверить на актуальность относительно main, затем ревью |
| #78 | прочее | `production/ep002-motion-engine` | да | 1 | 9 | 770 | unknown | определить владельца |
| #79 | прочее | `production/ep002-industry-pipeline-audit` | да | 1 | 3 | 111 | unknown | определить владельца |
| #80 | функция/документ | `feat/studio-grade-animation-engine` | да | 1 | 19 | 1094 | unknown | ревью по воротам или приёмка владельцем |
| #81 | интеграция AAPS/WTIE | `integration/animation-industry-practices-runti` | да | 1 | 23 | 1178 | unknown | отделить от производственных ворот; отдельный владелец и ревью |
| #82 | интеграция AAPS/WTIE | `feat/aaps-production-practice-integration` | нет | 1 | 21 | 1370 | unknown | отделить от производственных ворот; отдельный владелец и ревью |
| #98 | интеграция AAPS/WTIE | `docs/aaps-mi-016-production-critique-20261218` | нет | 1 | 105 | 18506 | unknown | отделить от производственных ворот; отдельный владелец и ревью |
| #99 | интеграция AAPS/WTIE | `feat/aaps-live-scene-runtime-20261218` | да | 1 | 3 | 187 | unknown | отделить от производственных ворот; отдельный владелец и ревью |
| #100 | интеграция AAPS/WTIE | `work/aaps-stage4-assessment-20261218` | да | 1 | 3 | 43 | unknown | отделить от производственных ворот; отдельный владелец и ревью |
| #101 | интеграция AAPS/WTIE | `work/aaps-final-shot-quality-proposal-20261218` | да | 1 | 4 | 198 | unstable | отделить от производственных ворот; отдельный владелец и ревью |
| #103 | интеграция AAPS/WTIE | `work/wtie-runtime-validation-rebased-20261218` | да | 1 | 11 | 1167 | dirty | отделить от производственных ворот; отдельный владелец и ревью |
| #104 | интеграция AAPS/WTIE | `integration/aaps-genesis-wtie-20261218` | да | 1 | 93 | 16880 | dirty | отделить от производственных ворот; отдельный владелец и ревью |
| #105 | интеграция AAPS/WTIE | `work/wtie-pid0-pid1-interop-20261219` | да | 0 | 6 | 466 | clean | отделить от производственных ворот; отдельный владелец и ревью |
| #106 | зависимости | `dependabot/github_actions/actions/upload-artif` | нет | 0 | 3 | 11 | unknown | проверить CI и слить (обновление действий; закрепить по SHA) |
| #107 | зависимости | `dependabot/github_actions/actions/setup-python` | нет | 0 | 7 | 15 | unknown | проверить CI и слить (обновление действий; закрепить по SHA) |
| #108 | функция/документ | `coordinator/enforce-gate-signoff-chain` | да | 0 | 3 | 25 | unknown | ревью по воротам или приёмка владельцем |
| #109 | интеграция AAPS/WTIE | `work/aaps-facial-dialogue-ownership-contract-2` | да | 0 | 3 | 203 | unstable | отделить от производственных ворот; отдельный владелец и ревью |
| #110 | цепочка production-cycle | `production-cycle-stage1-items-11-20` | да | 0 | 3 | 246 | unknown | свести цепочку в один эпик-родитель; до решения не засчитывать как работу |
| #111 | цепочка production-cycle | `production-cycle-stage1-items-21-30` | да | 0 | 3 | 487 | unstable | свести цепочку в один эпик-родитель; до решения не засчитывать как работу |
| #112 | цепочка production-cycle | `production-cycle-stage2-items-31-40` | да | 0 | 3 | 453 | dirty | свести цепочку в один эпик-родитель; до решения не засчитывать как работу |
| #113 | цепочка production-cycle | `production-cycle-stage2-items-41-47` | да | 0 | 3 | 340 | dirty | свести цепочку в один эпик-родитель; до решения не засчитывать как работу |
| #114 | цепочка production-cycle | `production-cycle-stage2-items-48-50` | да | 0 | 3 | 249 | dirty | свести цепочку в один эпик-родитель; до решения не засчитывать как работу |
| #115 | цепочка production-cycle | `production-cycle-stage3-items-51-60` | да | 0 | 3 | 445 | unstable | свести цепочку в один эпик-родитель; до решения не засчитывать как работу |
| #116 | цепочка production-cycle | `production-cycle-stage3-items-61-69` | да | 0 | 3 | 444 | unstable | свести цепочку в один эпик-родитель; до решения не засчитывать как работу |
| #117 | цепочка production-cycle | `production-cycle-stage4-items-70-80` | да | 0 | 3 | 413 | dirty | свести цепочку в один эпик-родитель; до решения не засчитывать как работу |
| #118 | цепочка production-cycle | `production-cycle-stage4-items-81-98` | да | 0 | 3 | 670 | dirty | свести цепочку в один эпик-родитель; до решения не засчитывать как работу |
| #119 | цепочка production-cycle | `production-cycle-stage5-items-99-110` | да | 0 | 3 | 426 | dirty | свести цепочку в один эпик-родитель; до решения не засчитывать как работу |
| #120 | цепочка production-cycle | `production-cycle-stage5-items-111-125` | да | 0 | 3 | 531 | dirty | свести цепочку в один эпик-родитель; до решения не засчитывать как работу |
| #121 | цепочка production-cycle | `production-cycle-stage6-items-126-140` | да | 0 | 3 | 510 | dirty | свести цепочку в один эпик-родитель; до решения не засчитывать как работу |
| #122 | цепочка production-cycle | `production-cycle-stage6-items-141-149` | да | 0 | 3 | 403 | dirty | свести цепочку в один эпик-родитель; до решения не засчитывать как работу |
| #123 | цепочка production-cycle | `production-cycle-stage7-items-150-165` | да | 0 | 3 | 540 | dirty | свести цепочку в один эпик-родитель; до решения не засчитывать как работу |
| #124 | цепочка production-cycle | `production-cycle-stage7-items-166-170` | да | 0 | 3 | 267 | dirty | свести цепочку в один эпик-родитель; до решения не засчитывать как работу |
| #125 | цепочка production-cycle | `production-cycle-stage8-items-171-190` | да | 0 | 3 | 627 | dirty | свести цепочку в один эпик-родитель; до решения не засчитывать как работу |
| #126 | цепочка production-cycle | `production-cycle-stage8-items-191-212` | да | 0 | 3 | 710 | dirty | свести цепочку в один эпик-родитель; до решения не засчитывать как работу |
| #127 | цепочка production-cycle | `production-cycle-stage9-items-213-242` | да | 0 | 3 | 846 | unstable | свести цепочку в один эпик-родитель; до решения не засчитывать как работу |
| #128 | цепочка production-cycle | `production-cycle-stage10-items-243-266` | да | 0 | 3 | 665 | unstable | свести цепочку в один эпик-родитель; до решения не засчитывать как работу |
| #129 | цепочка production-cycle | `production-cycle-stage11-items-267-290` | да | 0 | 3 | 649 | unstable | свести цепочку в один эпик-родитель; до решения не засчитывать как работу |
| #130 | цепочка production-cycle | `production-cycle-stage12-items-291-316` | да | 0 | 3 | 383 | unstable | свести цепочку в один эпик-родитель; до решения не засчитывать как работу |
| #131 | цепочка production-cycle | `production-cycle-stage13-items-317-345` | да | 0 | 3 | 369 | unstable | свести цепочку в один эпик-родитель; до решения не засчитывать как работу |
| #132 | цепочка production-cycle | `production-cycle-stage14-items-346-366` | да | 0 | 3 | 324 | unstable | свести цепочку в один эпик-родитель; до решения не засчитывать как работу |
| #133 | цепочка production-cycle | `production-cycle-stage15-items-367-382` | да | 0 | 3 | 282 | unstable | свести цепочку в один эпик-родитель; до решения не засчитывать как работу |
| #135 | функция/документ | `work/genesis-emergence-ontology-scenarios-regi` | да | 0 | 26 | 1406 | clean | ревью по воротам или приёмка владельцем |
| #137 | функция/документ | `feat/genesis-ghcr-runtime-v1` | да | 0 | 15 | 1131 | clean | ревью по воротам или приёмка владельцем |
| #138 | функция/документ | `coordination/production-state-reconcile-202612` | да | 0 | 4 | 48 | dirty | ревью по воротам или приёмка владельцем |
| #139 | исправление | `fix/ep003-cue-sheet-pipe-parser-current-main` | да | 0 | 3 | 36 | unknown | проверить на актуальность относительно main, затем ревью |
| #142 | исправление | `fix/production-control-plane-tz-20261219` | да | 0 | 6 | 45 | unknown | проверить на актуальность относительно main, затем ревью |
| #143 | исправление | `fix/ep001-post-limiter-loudness-provenance-202` | да | 0 | 4 | 39 | unknown | проверить на актуальность относительно main, затем ревью |
| #145 | интеграция AAPS/WTIE | `feat/aaps-i67-continuity-research-v1` | да | 0 | 2 | 280 | unknown | отделить от производственных ворот; отдельный владелец и ревью |
| #146 | функция/документ | `feat/production-cycle-212-engine` | да | 0 | 57 | 5738 | behind | ревью по воротам или приёмка владельцем |
| #148 | исправление | `fix/visual-canon-fail-closed-up-to-date-202612` | да | 0 | 8 | 193 | behind | проверить на актуальность относительно main, затем ревью |
| #149 | функция/документ | `feat/production-watcher-integrity-current-main` | да | 0 | 3 | 350 | behind | ревью по воротам или приёмка владельцем |
| #150 | исправление | `fix/ep003-sun-safety-consolidated-20261219` | да | 0 | 5 | 9 | behind | проверить на актуальность относительно main, затем ревью |
| #180 | agent/* | `agent/wp01-full-production` | нет | 0 | 80 | 6954 | unstable | под гейтом: проверить `agent-pr-gate`, ждёт независимого ревью |
| #182 | agent/* | `agent/int-production-kernel-v2` | да | 0 | 44 | 3791 | unstable | под гейтом: проверить `agent-pr-gate`, ждёт независимого ревью |

## Следующие шаги
1. Владелец утверждает правило по классу «цепочка production-cycle» (24 PR): объединить в эпик или закрыть как дубли.
2. Классы «зависимости» и «agent/*» обрабатываются автоматически по правилам ТЗ (AS-FL-3, AS-RV-*).
3. Остальные PR получают метку ворот и изделия; PR без ворот не принимается к ревью (AS-FL-5).
