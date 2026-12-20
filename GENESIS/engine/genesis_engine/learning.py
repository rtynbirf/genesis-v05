# -*- coding: utf-8 -*-
"""GENESIS ENGINE v3 — петля обучения с регрессионным доказательством (ТЗ §4.11, M7).

Механизм из ТЗ GENESIS_ENGINE_ARCHITECTURE_TARGET_v1.md §4.11:

  Learn from accepted and rejected runs, but do not mutate canonical process
  definitions directly from unverified output. Candidate improvements require:
  evidence and source run IDs; regression tests / replay against prior cases;
  compatibility and safety review; versioned proposal; approval policy;
  rollback path.

И DoD §7 п.9: «It proposes a process improvement and proves it against
regression cases before adoption».

Практика мира: A/B с регрессионным набором, feature-flag rollout, canary;
канонический процесс меняется ТОЛЬКО версионируемым предложением, доказанным
на случаях, с записанным путём отката.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .events import Ledger

PROPOSAL_STATUSES = {"PROPOSED", "PROVEN", "ADOPTED", "REJECTED"}


@dataclass
class ProcessProposal:
    """Версонируемое предложение изменения процесса (M7)."""
    proposal_id: str
    target: str                      # параметр/правило процесса, которое меняем
    param: str                       # имя параметра для прогонщика случаев
    change_old: str
    change_new: str
    evidence: list = field(default_factory=list)      # run_id/seq/факты журнала
    regression_cases: list = field(default_factory=list)
    # случай = {"case_id": str, "inputs": {...}, "expected": ...}
    rollback: str = ""               # путь отката (обязателен)
    status: str = "PROPOSED"
    proven_on: list = field(default_factory=list)
    verdict: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "proposal_id": self.proposal_id, "target": self.target,
            "param": self.param, "change": {"old": self.change_old,
                                            "new": self.change_new},
            "evidence": self.evidence,
            "regression_cases": len(self.regression_cases),
            "rollback": self.rollback, "status": self.status,
            "proven_on": self.proven_on, "verdict": self.verdict,
        }


class LearningLoop:
    """Доказательное принятие улучшений: регрессия до принятия, откат записан."""

    def __init__(self, ledger: Ledger | None = None):
        self.ledger = ledger
        self.proposals: dict[str, ProcessProposal] = {}

    def propose(self, proposal: ProcessProposal) -> ProcessProposal:
        if not proposal.proposal_id:
            raise ValueError("proposal_id обязателен")
        if not proposal.regression_cases:
            raise ValueError("предложение без регрессионных случаев не принимается "
                             "(ТЗ §4.11: regression tests / replay)")
        if not proposal.rollback:
            raise ValueError("предложение без пути отката не принимается (ТЗ §4.11)")
        self.proposals[proposal.proposal_id] = proposal
        return proposal

    # ------------------------------------------------------------ доказательство
    def prove(self, proposal: ProcessProposal, evaluator) -> dict:
        """Прогоняет старое и новое правило по всем регрессионным случаям.

        evaluator(inputs: dict, param_value: str) → фактический результат.
        Принятие возможно ТОЛЬКО если:
          1) новое правило даёт expected на ВСЕХ случаях;
          2) новое не хуже старого нигде (нет случая «старое верно, новое нет»).
        Иначе — REJECTED (честный отказ, не маскировка).
        """
        old_pass, new_pass = [], []
        for case in proposal.regression_cases:
            exp = case["expected"]
            old_ok = evaluator(case["inputs"], proposal.change_old) == exp
            new_ok = evaluator(case["inputs"], proposal.change_new) == exp
            old_pass.append(old_ok)
            new_pass.append(new_ok)
        all_new = all(new_pass)
        regressions = [c["case_id"] for c, op, np_ in
                       zip(proposal.regression_cases, old_pass, new_pass)
                       if op and not np_]
        verdict = {
            "all_new_pass": all_new,
            "old_pass_count": sum(old_pass),
            "new_pass_count": sum(new_pass),
            "regressions": regressions,
            "adoptable": all_new and not regressions,
        }
        proposal.verdict = verdict
        proposal.proven_on = [c["case_id"] for c in proposal.regression_cases]
        proposal.status = "PROVEN" if verdict["adoptable"] else "REJECTED"
        if self.ledger:
            self.ledger.append("proposal_proven",
                               {"proposal_id": proposal.proposal_id,
                                "adoptable": verdict["adoptable"],
                                "regressions": regressions},
                               actor="learning", reason=proposal.target)
        return verdict

    # ------------------------------------------------------------ принятие
    def adopt(self, proposal: ProcessProposal, approver: str = "process-owner") -> dict:
        if proposal.status != "PROVEN" or not proposal.verdict.get("adoptable"):
            raise ValueError(
                f"{proposal.proposal_id}: принятие без доказательства запрещено "
                "(DoD-9: prove against regression cases before adoption)")
        proposal.status = "ADOPTED"
        rec = {"proposal_id": proposal.proposal_id, "target": proposal.target,
               "param": proposal.param, "new_value": proposal.change_new,
               "rollback": proposal.rollback, "approver": approver}
        if self.ledger:
            self.ledger.append("proposal_adopted", rec, actor="learning",
                               reason="регрессия пройдена, откат записан")
        return rec

    def reject(self, proposal: ProcessProposal, reason: str) -> dict:
        proposal.status = "REJECTED"
        rec = {"proposal_id": proposal.proposal_id, "reason": reason,
               "verdict": proposal.verdict}
        if self.ledger:
            self.ledger.append("proposal_rejected", rec, actor="learning",
                               reason=reason)
        return rec

    # ------------------------------------------------------------ отклик процесса
    def effective_param(self, param: str, default: str) -> str:
        """Действующее значение параметра процесса: только ADOPTED-предложения."""
        adopted = [p for p in self.proposals.values()
                   if p.param == param and p.status == "ADOPTED"]
        return adopted[-1].change_new if adopted else default
