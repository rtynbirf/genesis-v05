# -*- coding: utf-8 -*-
"""GENESIS ENGINE — работающий автомат производственного цикла.

Семь компонентов цикла (INTENT → DECOMPOSITION → ORCHESTRATION → VERIFICATION
→ ADAPTATION → ACCEPTED RESULT → LEARNING LOOP) исполняются кодом, не текстом:
  core.py          — онтология 1585 операций, машина состояний, зависимости
  planner.py       — планировщик: профили, очередь к исполнению, маршрутизация WP
  gates.py         — движок ворот: PASS только по доказательствам; восстановление
  orchestrator.py  — тик цикла: брифы, артефакты, знания, фиксация состояния
  cli.py           — команды: plan / brief / tick / status / gate / product / recover / verify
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
from .product_gate_bridge import ProductGateBridge

__version__ = "2.1.0"
__all__ = [
    "Registry", "DependencyEngine", "StateMachine", "Operation",
    "Planner", "PROFILES", "GateEngine", "Orchestrator",
    "Ledger", "EVENT_TYPES", "FlowMetrics", "AndonBoard",
    "PokaYoke", "Lineage", "Kaizen", "ProductGateBridge", "artifact_fingerprint",
    "STATES", "TRANSITIONS", "IllegalTransition",
    "FAMILY_TO_WP", "WP_ISSUES", "REPO_ROOT", "ENGINE_ROOT", "__version__",
]
