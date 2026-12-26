"""Executable checks for the Law of Integrity.

This module deliberately checks only criteria supplied by the caller.
It does not infer a system boundary, identity criterion, or mandatory
relations from observed success.

The implementation follows LAW_OF_INTEGRITY.md:
- integrity, identity, and continuity are separate questions;
- a missing/invalid observation is NOT ESTABLISHED, not PASS;
- nondeterministic transitions are checked universally when robust
  invariance is requested;
- the result is scoped to the supplied states, transitions, and criteria.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Iterable, Mapping, Sequence


class Verdict(str, Enum):
    CONFIRMED_WITHIN_SCOPE = "CONFIRMED_WITHIN_SCOPE"
    VIOLATED = "VIOLATED"
    NOT_ESTABLISHED = "NOT_ESTABLISHED"
    OUTSIDE_MODEL = "OUTSIDE_MODEL"
    IDENTITY_NOT_ESTABLISHED = "IDENTITY_NOT_ESTABLISHED"
    CONTINUITY_NOT_ESTABLISHED = "CONTINUITY_NOT_ESTABLISHED"


@dataclass(frozen=True)
class Condition:
    """A predeclared mandatory condition over one state."""
    name: str
    predicate: Callable[[Mapping[str, Any]], bool]


@dataclass(frozen=True)
class Transition:
    """One observed transition; source/target are caller-defined states."""
    source: Mapping[str, Any]
    target: Mapping[str, Any]
    label: str = ""


@dataclass(frozen=True)
class IntegritySpec:
    """Fixed scope and criteria for one integrity assessment."""
    system_name: str
    boundary: str
    mandatory: tuple[Condition, ...]
    identity: Callable[[Sequence[Mapping[str, Any]]], bool] | None = None
    scope_note: str = ""


@dataclass
class CheckResult:
    integrity: Verdict
    identity: Verdict
    checked_states: int
    checked_transitions: int
    violations: list[str] = field(default_factory=list)
    unknowns: list[str] = field(default_factory=list)
    scope: str = ""


def _evaluate_state(
    state: Mapping[str, Any], conditions: Iterable[Condition], index: int
) -> tuple[list[str], list[str]]:
    violations: list[str] = []
    unknowns: list[str] = []
    for condition in conditions:
        try:
            result = condition.predicate(state)
        except (KeyError, TypeError, ValueError, ArithmeticError) as exc:
            unknowns.append(f"state[{index}].{condition.name}: {type(exc).__name__}")
            continue
        if result is True:
            continue
        if result is False:
            violations.append(f"state[{index}].{condition.name}")
        else:
            unknowns.append(f"state[{index}].{condition.name}: non-boolean result")
    return violations, unknowns


def assess_trace(spec: IntegritySpec, states: Sequence[Mapping[str, Any]]) -> CheckResult:
    """Check every observed state and each adjacent transition's endpoints.

    This is an evidence-bounded trace check, not a proof over unobserved
    states or all possible environmental disturbances.
    """
    if not states:
        return CheckResult(
            Verdict.NOT_ESTABLISHED, Verdict.IDENTITY_NOT_ESTABLISHED,
            0, 0, unknowns=["no states supplied"],
            scope=f"{spec.system_name}; boundary={spec.boundary}; {spec.scope_note}",
        )

    violations: list[str] = []
    unknowns: list[str] = []
    for i, state in enumerate(states):
        bad, missing = _evaluate_state(state, spec.mandatory, i)
        violations.extend(bad)
        unknowns.extend(missing)

    if violations:
        integrity = Verdict.VIOLATED
    elif unknowns or not spec.mandatory:
        integrity = Verdict.NOT_ESTABLISHED
        if not spec.mandatory:
            unknowns.append("no mandatory conditions were declared")
    else:
        integrity = Verdict.CONFIRMED_WITHIN_SCOPE

    if spec.identity is None:
        identity = Verdict.IDENTITY_NOT_ESTABLISHED
    else:
        try:
            identity = (
                Verdict.CONFIRMED_WITHIN_SCOPE
                if spec.identity(states)
                else Verdict.VIOLATED
            )
        except (KeyError, TypeError, ValueError, ArithmeticError):
            identity = Verdict.IDENTITY_NOT_ESTABLISHED

    return CheckResult(
        integrity=integrity,
        identity=identity,
        checked_states=len(states),
        checked_transitions=max(0, len(states) - 1),
        violations=violations,
        unknowns=unknowns,
        scope=f"{spec.system_name}; boundary={spec.boundary}; {spec.scope_note}",
    )


def robust_successor_check(
    spec: IntegritySpec,
    admissible_states: Iterable[Mapping[str, Any]],
    successors: Callable[[Mapping[str, Any]], Iterable[Mapping[str, Any]]],
) -> CheckResult:
    """Check all successors returned for each supplied state.

    The caller must ensure that the successor function enumerates the full
    transition set and that the supplied states cover the claimed domain.
    This function cannot establish those premises on its own.
    """
    states = list(admissible_states)
    if not states:
        return CheckResult(
            Verdict.NOT_ESTABLISHED, Verdict.IDENTITY_NOT_ESTABLISHED,
            0, 0, unknowns=["empty admissible-state domain"],
            scope=f"{spec.system_name}; boundary={spec.boundary}; {spec.scope_note}",
        )

    violations: list[str] = []
    unknowns: list[str] = []
    checked = 0

    for i, state in enumerate(states):
        try:
            next_states = list(successors(state))
        except Exception as exc:  # an unavailable transition relation is unknown
            unknowns.append(f"successors[{i}]: {type(exc).__name__}")
            continue
        if not next_states:
            unknowns.append(f"successors[{i}]: no successor evidence")
        for j, target in enumerate(next_states):
            checked += 1
            bad, missing = _evaluate_state(target, spec.mandatory, i * 100000 + j)
            violations.extend(bad)
            unknowns.extend(missing)

    if violations:
        verdict = Verdict.VIOLATED
    elif unknowns or not spec.mandatory:
        verdict = Verdict.NOT_ESTABLISHED
    else:
        verdict = Verdict.CONFIRMED_WITHIN_SCOPE

    return CheckResult(
        integrity=verdict,
        identity=Verdict.IDENTITY_NOT_ESTABLISHED,
        checked_states=len(states),
        checked_transitions=checked,
        violations=violations,
        unknowns=unknowns,
        scope=(
            f"{spec.system_name}; boundary={spec.boundary}; "
            f"robust successor enumeration assumed complete; {spec.scope_note}"
        ),
    )
