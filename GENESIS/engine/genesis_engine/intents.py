# -*- coding: utf-8 -*-
"""GENESIS ENGINE v3 — контракт замысла (Intent / Result Contract, ТЗ §4.1).

Механизм из ТЗ GENESIS_ENGINE_ARCHITECTURE_TARGET_v1.md:

  An intent is not executable until ambiguity is reduced enough to identify a
  verifiable result. Unknowns become explicit assumptions or clarification
  gates, never silent guesses.

Исполнимо здесь:
  - канонические поля Intent (intent_id, objective, required_outputs,
    acceptance_criteria, constraints, risk_class, required_human_approvals,
    budget, provenance_requirements);
  - валидация: жёсткие ошибки → REJECTED; неоднозначности → CLARIFICATION_REQUIRED
    (явные ворота уточнения, не молчаливые догадки); всё чисто → VALID;
  - замысел не исполняется, пока статус ≠ VALID.

Правила контракта (ТЗ §8):
  - «Не путай размер каталога с размером плана» — intent несёт СВОИ требования,
    план строится под них, а не под все 1585 операций;
  - «Не выдавай способность без исполняемого теста» — критерий приёмки,
    помеченный machine_checkable=True, обязан иметь проверяемое условие.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

RISK_CLASSES = {"LOW", "MEDIUM", "HIGH", "CRITICAL"}
CRITICAL_RISKS = {"HIGH", "CRITICAL"}

INTENT_STATUS = {"VALID", "CLARIFICATION_REQUIRED", "REJECTED", "EXECUTING", "DONE"}

ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{2,63}$")


class IntentValidationError(Exception):
    """Замысел не прошёл контракт — исполнять запрещено."""


@dataclass
class Intent:
    """Канонический контракт замысла (ТЗ §4.1). Только VALID исполняется."""
    intent_id: str
    objective: str
    context: str = ""
    required_outputs: list = field(default_factory=list)      # [{artifact_type, schema, location}]
    acceptance_criteria: list = field(default_factory=list)   # [{id, check, machine_checkable}]
    constraints_hard: list = field(default_factory=list)
    constraints_soft: list = field(default_factory=list)
    risk_class: str = "LOW"
    required_human_approvals: list = field(default_factory=list)
    budget: dict = field(default_factory=lambda: {"max_ops": 64, "max_waves": 32,
                                                  "max_retries": 2, "max_parallel": 4})
    provenance_requirements: list = field(default_factory=list)
    assumptions: list = field(default_factory=list)           # явные допущения, не догадки
    status: str = "DRAFT"

    @property
    def output_types(self) -> list[str]:
        return [o["artifact_type"] for o in self.required_outputs]

    def to_dict(self) -> dict:
        return {
            "intent_id": self.intent_id, "objective": self.objective,
            "context": self.context,
            "required_outputs": self.required_outputs,
            "acceptance_criteria": self.acceptance_criteria,
            "constraints": {"hard": self.constraints_hard, "soft": self.constraints_soft},
            "risk_class": self.risk_class,
            "required_human_approvals": self.required_human_approvals,
            "budget": self.budget,
            "provenance_requirements": self.provenance_requirements,
            "assumptions": self.assumptions,
            "status": self.status,
        }


def intent_from_dict(data: dict) -> Intent:
    """Строгая сборка Intent: неизвестные поля = ошибка контракта (честная схема)."""
    allowed = {
        "intent_id", "objective", "context", "required_outputs", "acceptance_criteria",
        "constraints", "risk_class", "required_human_approvals", "budget",
        "provenance_requirements", "assumptions", "status",
    }
    unknown = sorted(set(data) - allowed)
    if unknown:
        raise IntentValidationError(f"неизвестные поля контракта: {unknown}")
    cons = data.get("constraints", {}) or {}
    return Intent(
        intent_id=data.get("intent_id", ""),
        objective=data.get("objective", ""),
        context=data.get("context", ""),
        required_outputs=list(data.get("required_outputs", [])),
        acceptance_criteria=list(data.get("acceptance_criteria", [])),
        constraints_hard=list(cons.get("hard", [])),
        constraints_soft=list(cons.get("soft", [])),
        risk_class=data.get("risk_class", "LOW"),
        required_human_approvals=list(data.get("required_human_approvals", [])),
        budget=dict(data.get("budget") or {"max_ops": 64, "max_waves": 32,
                                           "max_retries": 2, "max_parallel": 4}),
        provenance_requirements=list(data.get("provenance_requirements", [])),
        assumptions=list(data.get("assumptions", [])),
        status=data.get("status", "DRAFT"),
    )


def validate(intent: Intent) -> dict:
    """Валидация контракта замысла.

    Возвращает {"verdict": VALID|CLARIFICATION_REQUIRED|REJECTED,
                "errors": [...], "clarifications": [...]}.
    Жёсткие ошибки (errors) → REJECTED, исполнять нельзя.
    Неоднозначности (clarifications) → CLARIFICATION_REQUIRED: явные ворота
    уточнения, не молчаливая догадка (ТЗ §4.1).
    """
    errors: list[str] = []
    clar: list[str] = []

    # --- жёсткие ошибки контракта ---
    if not ID_PATTERN.match(intent.intent_id or ""):
        errors.append("intent_id: обязателен идентификатор вида [A-Za-z0-9][A-Za-z0-9_.-]{2,63}")
    if not intent.objective or len(intent.objective.strip()) < 8:
        errors.append("objective: цель замысла обязательна (≥8 символов — верифицируемый результат)")
    if not intent.required_outputs:
        errors.append("required_outputs: замысел без требуемых результатов неверифицируем")
    else:
        for i, o in enumerate(intent.required_outputs):
            if not isinstance(o, dict) or not o.get("artifact_type"):
                errors.append(f"required_outputs[{i}]: без artifact_type")
    if not intent.acceptance_criteria:
        errors.append("acceptance_criteria: без критериев приёмки результат не сверить (ТЗ §4.1)")
    else:
        for c in intent.acceptance_criteria:
            if not isinstance(c, dict) or not c.get("id") or not c.get("check"):
                errors.append("acceptance_criteria: каждый критерий обязан иметь id и check")
    if intent.risk_class not in RISK_CLASSES:
        errors.append(f"risk_class: {intent.risk_class!r} вне {sorted(RISK_CLASSES)}")
    for key, val in intent.budget.items():
        if key not in {"max_ops", "max_waves", "max_retries", "max_parallel"}:
            errors.append(f"budget.{key}: неизвестное поле бюджета")
        elif not isinstance(val, int) or val <= 0:
            errors.append(f"budget.{key}: должен быть целым > 0")
    for o in intent.required_outputs:
        if isinstance(o, dict) and o.get("schema") is not None and not isinstance(o["schema"], (str, dict)):
            errors.append("required_outputs[].schema: строка-контракт или dict-схема")

    # --- неоднозначности → явные ворота уточнения (не догадки) ---
    if not errors:
        for i, o in enumerate(intent.required_outputs):
            if isinstance(o, dict) and not o.get("location"):
                clar.append(f"required_outputs[{i}] '{o.get('artifact_type')}': "
                            "не задано место материализации — где искать результат?")
        for c in intent.acceptance_criteria:
            if isinstance(c, dict) and c.get("machine_checkable") and len(str(c.get("check", ""))) < 12:
                clar.append(f"критерий '{c.get('id')}': заявлен машинно-проверяемым, "
                            "но условие слишком общее — как именно сверять?")
        if intent.risk_class in CRITICAL_RISKS and not intent.required_human_approvals:
            clar.append(f"risk_class={intent.risk_class}: не назван ни один человек-приёмщик "
                        "высокорискового замысла (человеческие ворота обязательны)")
        if not intent.context:
            clar.append("context: контекст не задан — ограничения среды и потребители неявны")

    verdict = "REJECTED" if errors else ("CLARIFICATION_REQUIRED" if clar else "VALID")
    intent.status = verdict
    return {"verdict": verdict, "errors": errors, "clarifications": clar}
