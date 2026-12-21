#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.6 — goal-directed, revisable operation space.

A goal is versioned, not frozen. Candidate rule sets are executed on control
states and compared against the currently active goal. Only measured improvement
changes the active operation set; every accepted/rejected decision is retained.
stdlib only.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Iterable

from engine_v0_2 import Rule, canonical, digest
from meta_operator import try_reach_static


@dataclass(frozen=True)
class GoalSpec:
    goal_id: str
    required_outputs: tuple[str, ...]
    weights: dict[str, float] | None = None
    forbidden_outputs: tuple[str, ...] = ()
    forbidden_penalty: float = 1.0
    operation_cost: float = 0.0

    def validate(self) -> None:
        if not self.goal_id.strip():
            raise ValueError("goal_id is required")
        if not self.required_outputs or any(not x.strip() for x in self.required_outputs):
            raise ValueError("at least one measurable required output is required")
        if self.forbidden_penalty < 0 or self.operation_cost < 0:
            raise ValueError("penalties must be non-negative")
        if self.weights and any(v < 0 for v in self.weights.values()):
            raise ValueError("output weights must be non-negative")


class AdaptiveOperatorSpace:
    """Revises goals and executable rule sets using evidence from control cases."""

    def __init__(self, goal: GoalSpec, cases: list[dict]):
        goal.validate()
        if not cases:
            raise ValueError("control cases are required")
        self.cases = cases
        self.goal_versions = [goal]
        self.rule_versions: list[dict] = []
        self.decisions: list[dict] = []
        self.active_rules: tuple[Rule, ...] = ()
        self._record_rules(self.active_rules, reason="bootstrap")

    @property
    def goal(self) -> GoalSpec:
        return self.goal_versions[-1]

    def _record_rules(self, rules: tuple[Rule, ...], reason: str) -> None:
        parent = self.rule_versions[-1]["sha256"] if self.rule_versions else None
        body = {
            "version": len(self.rule_versions),
            "parent_sha256": parent,
            "rules": [asdict(r) for r in rules],
            "reason": reason,
        }
        self.rule_versions.append({**body, "sha256": digest(body)})

    def evaluate(self, rules: Iterable[Rule]) -> dict:
        rules = tuple(rules)
        weights = self.goal.weights or {}
        total_weight = sum(weights.get(k, 1.0) for k in self.goal.required_outputs)
        if total_weight <= 0:
            raise ValueError("active goal has zero measurable weight")

        rows = []
        for index, case in enumerate(self.cases):
            outputs = try_reach_static(rules, case)
            if outputs is None:
                rows.append({"case": index, "executable": False, "score": float("-inf")})
                continue
            present = set(outputs)
            achieved = [k for k in self.goal.required_outputs if k in present]
            missing = [k for k in self.goal.required_outputs if k not in present]
            forbidden = [k for k in self.goal.forbidden_outputs if k in present]
            reward = sum(weights.get(k, 1.0) for k in achieved) / total_weight
            penalty = self.goal.forbidden_penalty * len(forbidden)
            cost = self.goal.operation_cost * len(rules)
            rows.append({
                "case": index, "executable": True, "outputs": outputs,
                "achieved": achieved, "missing": missing, "forbidden": forbidden,
                "score": round(reward - penalty - cost, 8),
            })

        executable = all(row["executable"] for row in rows)
        score = (sum(row["score"] for row in rows) / len(rows)) if executable else float("-inf")
        return {
            "goal_id": self.goal.goal_id,
            "goal_version": len(self.goal_versions) - 1,
            "executable": executable,
            "score": score,
            "cases": rows,
            "rules_sha256": digest([asdict(r) for r in rules]),
        }

    def propose_rules(self, candidate: Iterable[Rule], reason: str) -> dict:
        if not reason.strip():
            raise ValueError("a reason is required")
        candidate = tuple(candidate)
        before = self.evaluate(self.active_rules)
        after = self.evaluate(candidate)
        accepted = after["executable"] and after["score"] > before["score"]
        decision = {
            "kind": "RULE_SPACE_REVISION",
            "goal_id": self.goal.goal_id,
            "reason": reason,
            "accepted": accepted,
            "before": before,
            "after": after,
        }
        self.decisions.append(decision)
        if accepted:
            self.active_rules = candidate
            self._record_rules(candidate, reason)
        return decision

    def replan(self, candidates: Iterable[Iterable[Rule]], reason: str) -> dict:
        """Choose the best executable candidate; ties keep the current plan."""
        baseline = self.evaluate(self.active_rules)
        scored = [(self.evaluate(tuple(candidate)), tuple(candidate)) for candidate in candidates]
        scored = [(report, rules) for report, rules in scored if report["executable"]]
        if not scored:
            return self.propose_rules(self.active_rules, reason + " (no executable candidate)")
        best_report, best_rules = max(scored, key=lambda item: item[0]["score"])
        if best_report["score"] <= baseline["score"]:
            decision = {
                "kind": "REPLAN_NO_IMPROVEMENT", "goal_id": self.goal.goal_id,
                "reason": reason, "accepted": False,
                "before": baseline, "best_candidate": best_report,
            }
            self.decisions.append(decision)
            return decision
        return self.propose_rules(best_rules, reason)

    def revise_goal(self, new_goal: GoalSpec, reason: str) -> dict:
        """Change the active objective explicitly; old goal versions remain inspectable."""
        new_goal.validate()
        if not reason.strip():
            raise ValueError("a reason is required")
        old = self.goal
        self.goal_versions.append(new_goal)
        report = self.evaluate(self.active_rules)
        decision = {
            "kind": "GOAL_REVISION", "from_goal": old.goal_id,
            "to_goal": new_goal.goal_id, "reason": reason,
            "accepted": True, "current_plan_after_revision": report,
        }
        self.decisions.append(decision)
        return decision

    def snapshot(self) -> dict:
        return {
            "schema": "GENESIS-ADAPTIVE-SPACE-0.6",
            "active_goal": asdict(self.goal),
            "goal_versions": [asdict(g) for g in self.goal_versions],
            "active_rules": [asdict(r) for r in self.active_rules],
            "rule_versions": self.rule_versions,
            "decisions": self.decisions,
            "current_evaluation": self.evaluate(self.active_rules),
        }
