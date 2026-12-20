# -*- coding: utf-8 -*-
"""GENESIS ENGINE v3 — минимально-достаточный план по замыслу (ТЗ §4.4, M3).

Механизм из ТЗ GENESIS_ENGINE_ARCHITECTURE_TARGET_v1.md §4.4:

  Generate a minimal sufficient plan for the requested result:
  select applicable process definitions; bind inputs and existing artifacts;
  expand dependencies recursively; choose alternatives based on quality, risk,
  cost, and capability; identify parallel frontiers; insert verification and
  approval gates; produce an execution DAG and explain its choices.

  The planner may not invent capabilities. Every selected operation must
  resolve to a registered implementation or be marked as a capability gap.

И DoD §7 п.2 и п.3: валидный DAG без циклов; переиспользование совместимых
принятых артефактов.

Решения плана (каждое — с причиной, объяснение обязательно):
  INCLUDED         — будет исполняться (в замыкании зависимостей выбранного)
  REUSED           — выход уже произведён и принят: переиспользуем (не исполняем)
  SKIPPED_PROFILE  — этап исключён профилем проекта
  BLOCKED_HUMAN    — человеческие ворота: машина не подписывает (HUMAN_GATE_FAMILIES)
  BLOCKED_DEP      — зависимость заблокирована/вне профиля → исполнить нельзя
  ALTERNATIVE      — кандидат-производитель, проигравший выбор (записан, не в плане)
  CAPABILITY_GAP   — требуемый результат, под который нет ни одной операции каталога
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .core import Registry, DependencyEngine, SATISFYING
from .intents import Intent

DECISIONS = ("INCLUDED", "REUSED", "SKIPPED_PROFILE", "BLOCKED_HUMAN",
             "BLOCKED_DEP", "ALTERNATIVE", "CAPABILITY_GAP")

# тип артефакта замысла (подстрока, нижний регистр) → семьи операций-производителей
# версия 1 гипотезы соответствия (РШ-029); правка только новым решением
ARTIFACT_TYPE_FAMILIES: list[tuple[str, tuple[str, ...]]] = [
    ("наук", ("RESEARCH", "DATA")), ("science", ("RESEARCH", "DATA")),
    ("безопас", ("QC", "RESEARCH")), ("safety", ("QC", "RESEARCH")),
    ("сценар", ("STORY",)), ("screenplay", ("STORY",)),
    ("раскадровк", ("ANIM", "ART")), ("storyboard", ("ANIM", "ART")),
    ("гардероб", ("ART",)), ("wardrobe", ("ART",)),
    ("модельн лист", ("ART",)), ("model sheet", ("ART",)),
    ("звук", ("AUDIO",)), ("sound", ("AUDIO",)), ("музык", ("AUDIO",)),
    ("voice", ("AUDIO",)), ("песн", ("AUDIO",)),
    ("аниматик", ("LAYOUT", "ANIM")), ("animatic", ("LAYOUT", "ANIM")),
    ("рендер", ("RENDER",)), ("render", ("RENDER",)),
    ("композ", ("COMP",)), ("composite", ("COMP",)),
    ("монтаж", ("EDIT",)), ("edit", ("EDIT",)),
    ("релиз", ("PUBLISH", "LEGAL")), ("release", ("PUBLISH", "LEGAL")),
    ("субтитр", ("PUBLISH",)), ("subtitle", ("PUBLISH",)),
]


def families_for_artifact(artifact_type: str) -> tuple[str, ...]:
    low = (artifact_type or "").lower()
    for key, fams in ARTIFACT_TYPE_FAMILIES:
        if key in low:
            return fams
    return ()


def _tokens(text: str) -> set[str]:
    return {w for w in "".join(ch if ch.isalnum() else " " for ch in (text or "").lower()).split()
            if len(w) >= 5}


@dataclass
class PlanNode:
    op_id: str
    decision: str
    reason: str
    wave: int | None = None
    lane: int | None = None

    def to_dict(self) -> dict:
        return {"op": self.op_id, "decision": self.decision,
                "reason": self.reason, "wave": self.wave, "lane": self.lane}


@dataclass
class Plan:
    intent: Intent
    profile: str
    nodes: dict[str, PlanNode] = field(default_factory=dict)
    waves: list[list[str]] = field(default_factory=list)      # параллельные фронтиры
    gates_in_plan: list[str] = field(default_factory=list)    # каталожные ворота G01–G16
    unmatched_outputs: list[str] = field(default_factory=list)  # CAPABILITY_GAP
    alternatives: dict[str, list[str]] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)

    # ------------------------------------------------------------ агрегаты
    def by_decision(self, d: str) -> list[str]:
        return sorted(oid for oid, n in self.nodes.items() if n.decision == d)

    @property
    def executable_ops(self) -> list[str]:
        return self.by_decision("INCLUDED")

    def to_dict(self) -> dict:
        return {
            "intent_id": self.intent.intent_id,
            "profile": self.profile,
            "objective": self.intent.objective,
            "nodes": {oid: n.to_dict() for oid, n in sorted(self.nodes.items())},
            "waves": self.waves,
            "gates_in_plan": self.gates_in_plan,
            "unmatched_outputs": self.unmatched_outputs,
            "alternatives": {k: v for k, v in sorted(self.alternatives.items())},
            "notes": self.notes,
            "totals": {d: len(self.by_decision(d)) for d in DECISIONS},
        }

    def explain(self) -> str:
        t = self.to_dict()["totals"]
        lines = [
            f"ПЛАН по замыслу {self.intent.intent_id} (профиль {self.profile})",
            f"Цель: {self.intent.objective}",
            f"Операций: включено {t['INCLUDED']}, переиспользовано {t['REUSED']}, "
            f"вне профиля {t['SKIPPED_PROFILE']}, человек-ворота {t['BLOCKED_HUMAN']}, "
            f"заблокировано зависимостью {t['BLOCKED_DEP']}, "
            f"альтернативы {t['ALTERNATIVE']}, пробел способности {t['CAPABILITY_GAP']}",
            f"Волн (параллельных фронтиров): {len(self.waves)}",
            f"Каталожные ворота в плане: {', '.join(self.gates_in_plan) or '—'}",
        ]
        for out in self.unmatched_outputs:
            lines.append(f"CAPABILITY_GAP: под «{out}» нет операции каталога — "
                         "планировщик не изобретает способностей (ТЗ §4.4)")
        return "\n".join(lines)


class IntentPlanner:
    """Механизм 3 (расширение v3): план под замысел, а не «весь каталог»."""

    def __init__(self, reg: Registry, deps: DependencyEngine, profile: str = "AI-2D-SERIES",
                 excluded_stages: set[int] | None = None):
        self.reg = reg
        self.deps = deps
        self.profile = profile
        self.excluded = set(excluded_stages if excluded_stages is not None else
                            {19, 20, 21, 23, 65, 66})   # AI-2D-SERIES по умолчанию

    # ------------------------------------------------------------ выбор производителей
    def _candidates(self, artifact_type: str, objective: str) -> list[tuple[str, int]]:
        """Кандидаты-производители с оценкой (детерминированной).

        Порядок семей в ARTIFACT_TYPE_FAMILIES — приоритет производителя:
        основная семья (ранг 0) обгоняет вспомогательную при равном счёте.
        """
        fams = families_for_artifact(artifact_type)
        obj_tokens = _tokens(objective) | _tokens(artifact_type)
        scored: list[tuple[str, int, int]] = []
        for op in self.reg.ops.values():
            score, rank = 0, 9
            if fams and op.family in fams:
                rank = fams.index(op.family)
                score += 2
            overlap = len(obj_tokens & _tokens(op.op_text))
            score += overlap
            if score:
                scored.append((op.id, score, rank))
        if not scored and fams:
            fam_ops = sorted((o.id for o in self.reg.ops.values() if o.family == fams[0]),
                             key=lambda x: self.reg.get(x).global_no)
            scored = [(oid, 0, 0) for oid in fam_ops[:1]]  # детерминированный дефолт семьи
        # стабильная сортировка: оценка ↓, ранг семьи ↑, затем global_no ↑
        scored.sort(key=lambda x: (-x[1], x[2], self.reg.get(x[0]).global_no))
        return [(oid, sc) for oid, sc, _rank in scored]

    # ------------------------------------------------------------ построение плана
    def build(self, intent: Intent, reuse_index: dict | None = None) -> Plan:
        """Минимально-достаточный план под замысел.

        reuse_index: {op_id: Artifact} — принятые артефакты, которые можно
        переиспользовать (ТЗ §4.7, DoD-3). Переиспользованная операция не
        исполняется, её зависимости считаются удовлетворёнными.
        """
        reuse_index = reuse_index or {}
        plan = Plan(intent=intent, profile=self.profile)

        # 1. выбрать производителя под каждый требуемый результат
        # кандидаты оцениваются по токенам ТИПА артефакта (и schema-контракту) —
        # общая цель замысла не загрязняет выбор чужими совпадениями
        chosen_seeds: set[str] = set()
        for out in intent.required_outputs:
            atype = out.get("artifact_type", "")
            cands = self._candidates(atype, out.get("schema", "") or atype)
            if not cands:
                plan.unmatched_outputs.append(atype)
                plan.nodes[f"GAP::{atype}"] = PlanNode(
                    f"GAP::{atype}", "CAPABILITY_GAP",
                    f"нет операции каталога под артефакт «{atype}»")
                continue
            best, best_score = cands[0]
            chosen_seeds.add(best)
            losers = [c for c, s in cands[1:] if c not in chosen_seeds]
            plan.alternatives[atype] = [
                f"{c} (score {s})" for c, s in cands[1:len(cands)][:5]]
            plan.nodes[best] = PlanNode(
                best, "INCLUDED",
                f"производитель «{atype}» (score {best_score}; "
                f"альтернатив: {len(losers)})")

        # 2. рекурсивное раскрытие зависимостей выбранных операций
        closure: set[str] = set()
        stack = sorted(chosen_seeds)
        while stack:
            cur = stack.pop()
            if cur in closure:
                continue
            closure.add(cur)
            stack.extend(self.deps.deps_of(cur))

        # 3. классификация замыкания
        for oid in sorted(closure, key=lambda x: self.reg.get(x).global_no):
            op = self.reg.get(oid)
            if oid in chosen_seeds and oid not in plan.nodes:
                plan.nodes[oid] = PlanNode(oid, "INCLUDED",
                                           "производитель и одновременно зависимость")
                continue
            if oid in reuse_index and oid not in chosen_seeds:
                plan.nodes[oid] = PlanNode(
                    oid, "REUSED",
                    f"принятый артефакт {reuse_index[oid].versioned_id} — "
                    "переиспользуем вместо производства (ТЗ §4.7)")
                continue
            if op.is_human_gate:
                plan.nodes[oid] = PlanNode(oid, "BLOCKED_HUMAN",
                                           "человеческие ворота (семейство APPROVE): "
                                           "машина не подписывает")
                continue
            if op.stage is not None and op.stage in self.excluded:
                plan.nodes[oid] = PlanNode(oid, "SKIPPED_PROFILE",
                                           f"этап {op.stage} исключён профилем {self.profile}")
                continue
            if oid in chosen_seeds:
                continue       # уже размечен как производитель
            plan.nodes[oid] = PlanNode(oid, "INCLUDED", "зависимость производителя")

        # 4. блокировки по зависимостям (вне профиля/человек-ворота в замыкании)
        for oid in self.by_decision_safe(plan, "INCLUDED"):
            bad = []
            for d in self.deps.deps_of(oid):
                dn = plan.nodes.get(d)
                if dn and dn.decision in {"SKIPPED_PROFILE", "BLOCKED_HUMAN", "BLOCKED_DEP"}:
                    bad.append(f"{d} ({dn.decision})")
            if bad:
                plan.nodes[oid] = PlanNode(
                    oid, "BLOCKED_DEP", "зависимость вне плана: " + ", ".join(bad[:3]))

        # 5. параллельные фронтиры (волны) по включённым операциям
        plan.waves = self._waves(plan, reuse_index)

        # 6. ворота: каталожные ворота включённых операций вставлены в план
        plan.gates_in_plan = sorted(
            {self.reg.get(oid).gate_ref for oid in plan.executable_ops
             if self.reg.get(oid).gate_ref})

        # 7. бюджет замысла: честный флаг перерасхода
        max_ops = intent.budget.get("max_ops", 64)
        n_exec = len(plan.executable_ops)
        if n_exec > max_ops:
            plan.notes.append(
                f"ПЛАН ШИРЕ БЮДЖЕТА: {n_exec} операций > budget.max_ops={max_ops} "
                "— требуется сужение замысла или явное расширение бюджета")
        return plan

    def by_decision_safe(self, plan: Plan, d: str) -> list[str]:
        return plan.by_decision(d)

    # ------------------------------------------------------------ волны
    def _waves(self, plan: Plan, reuse_index: dict) -> list[list[str]]:
        """Параллельные фронтиры: волна = операции, чьи зависимости уже
        удовлетворены (приняты в реестре, переиспользованы или исполнены
        в предыдущих волнах). Детерминировано (сортировка по global_no)."""
        exec_ops = set(plan.executable_ops)
        satisfied: set[str] = set()
        for oid, node in plan.nodes.items():
            if oid in self.reg.ops and (node.decision == "REUSED"
                                        or self.reg.get(oid).status in SATISFYING):
                satisfied.add(oid)
        waves: list[list[str]] = []
        remaining = sorted(exec_ops, key=lambda x: self.reg.get(x).global_no)
        guard = len(remaining) + 1
        while remaining and guard > 0:
            guard -= 1
            wave: list[str] = []
            for oid in list(remaining):
                deps = self.deps.deps_of(oid)
                if all(d in satisfied for d in deps):
                    wave.append(oid)
            if not wave:
                # зависимость не закрывается ни одной волной → BLOCKED_DEP
                for oid in remaining:
                    open_deps = [d for d in self.deps.deps_of(oid) if d not in satisfied]
                    if open_deps:
                        plan.nodes[oid] = PlanNode(
                            oid, "BLOCKED_DEP",
                            "зависимость не достигается волнами: " +
                            ", ".join(sorted(open_deps)[:3]))
                break
            waves.append(wave)
            satisfied.update(wave)
            remaining = [oid for oid in remaining if oid not in wave]
        for wno, w in enumerate(waves):
            for oid in w:
                plan.nodes[oid].wave = wno
        return waves
