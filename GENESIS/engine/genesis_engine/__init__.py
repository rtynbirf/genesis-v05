# -*- coding: utf-8 -*-
"""GENESIS ENGINE — работающий автомат производственного цикла.

Семь компонентов цикла (INTENT → DECOMPOSITION → ORCHESTRATION → VERIFICATION
→ ADAPTATION → ACCEPTED RESULT → LEARNING LOOP) исполняются кодом, не текстом:
  core.py          — онтология 1585 операций, машина состояний, зависимости
  planner.py       — планировщик: профили, очередь к исполнению, маршрутизация WP
  gates.py         — движок ворот: PASS только по доказательствам; восстановление
  orchestrator.py  — тик цикла: брифы, артефакты, знания, фиксация состояния
  cli.py           — команды: plan / brief / tick / status / gate / product / recover / verify
  intents.py       — v3: контракт замысла §4.1 (валидация, отказ, уточнения)
  artifacts.py     — v3: реестр артефактов §4.7 (версии, хэши, reuse)
  planning.py      — v3: минимально-достаточный план по замыслу §4.4
  scheduler.py     — v3: волны, бюджеты, лизы, ретраи, resume §4.5
  learning.py      — v3: предложения с регрессионным доказательством M7
  gateops.py       — v3: связка ворот изделий G0–G7 ↔ операции (INT #178)
  dod.py           — v3: harness 10 пунктов Definition of Done §7
"""
from .core import (Registry, DependencyEngine, StateMachine, Operation,
                   STATES, TRANSITIONS, IllegalTransition, REPO_ROOT, ENGINE_ROOT)
from .planner import Planner, PROFILES, FAMILY_TO_WP, WP_ISSUES
from .gates import GateEngine
from .orchestrator import Orchestrator
from .events import Ledger, EVENT_TYPES
from .metrics import FlowMetrics
from .andon import AndonBoard
from .pokayoke import PokaYoke, Lineage, artifact_fingerprint
from .kaizen import Kaizen
from .intents import Intent, intent_from_dict, validate, IntentValidationError
from .artifacts import ArtifactRegistry, Artifact, inputs_signature
from .planning import IntentPlanner, Plan, PlanNode
from .scheduler import Scheduler, LocalExecutor, SchedulerBudget, SchedulerInterrupted
from .learning import LearningLoop, ProcessProposal
from .gateops import gate_binding, product_gate_alignment, GATE_FEEDING_FAMILIES
from .dod import run_dod

__version__ = "3.0.0"
__all__ = [
    "Registry", "DependencyEngine", "StateMachine", "Operation",
    "Planner", "PROFILES", "GateEngine", "Orchestrator",
    "Ledger", "EVENT_TYPES", "FlowMetrics", "AndonBoard",
    "PokaYoke", "Lineage", "Kaizen", "artifact_fingerprint",
    "STATES", "TRANSITIONS", "IllegalTransition",
    "FAMILY_TO_WP", "WP_ISSUES", "REPO_ROOT", "ENGINE_ROOT", "__version__",
    # v3
    "Intent", "intent_from_dict", "validate", "IntentValidationError",
    "ArtifactRegistry", "Artifact", "inputs_signature",
    "IntentPlanner", "Plan", "PlanNode",
    "Scheduler", "LocalExecutor", "SchedulerBudget", "SchedulerInterrupted",
    "LearningLoop", "ProcessProposal",
    "gate_binding", "product_gate_alignment", "GATE_FEEDING_FAMILIES",
    "run_dod",
]
