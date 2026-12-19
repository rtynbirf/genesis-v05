"""Format Topology Intelligence (FTI) — SRC-POS-0001."""
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Tuple

DIMENSIONS = (
    "purpose_fit", "expressive_capacity", "audience_context_fit",
    "feasibility", "distribution_fit", "accessibility",
    "extensibility", "reversibility",
)

@dataclass(frozen=True)
class Candidate:
    format_id: str
    components: Tuple[str, ...]
    scores: Dict[str, float]
    hard_constraints: Dict[str, bool] = field(default_factory=dict)
    rationale: str = ""
    confidence: str = "UNKNOWN"

    @property
    def feasible(self) -> bool:
        return all(self.hard_constraints.values())

@dataclass
class DecisionPackage:
    candidates: List[Candidate]
    rejected: List[Candidate]
    unknowns: List[str]
    evidence_gaps: List[str]
    decision_status: str = "HUMAN_REVIEW"


def dominates(a: Candidate, b: Candidate) -> bool:
    """Pareto dominance: no worse on every dimension and better on at least one."""
    av = [a.scores.get(k, 0.0) for k in DIMENSIONS]
    bv = [b.scores.get(k, 0.0) for k in DIMENSIONS]
    return all(x >= y for x, y in zip(av, bv)) and any(
        x > y for x, y in zip(av, bv)
    )


def evaluate_formats(candidates: Iterable[Candidate], *,
                     unknowns: Iterable[str] = (),
                     evidence_gaps: Iterable[str] = ()) -> DecisionPackage:
    """Filter hard-constraint failures and preserve all Pareto alternatives."""
    feasible, rejected = [], []
    for c in candidates:
        missing = [k for k in DIMENSIONS if k not in c.scores]
        if missing:
            raise ValueError(f"{c.format_id}: missing score dimensions: {missing}")
        if any(not 0.0 <= float(v) <= 1.0 for v in c.scores.values()):
            raise ValueError(f"{c.format_id}: scores must be within [0, 1]")
        (feasible if c.feasible else rejected).append(c)

    frontier = [
        candidate for candidate in feasible
        if not any(dominates(other, candidate)
                   for other in feasible if other is not candidate)
    ]
    return DecisionPackage(
        candidates=frontier,
        rejected=rejected,
        unknowns=list(unknowns),
        evidence_gaps=list(evidence_gaps),
    )


def approve_format(package: DecisionPackage, format_ids: Iterable[str],
                   *, human_approved: bool = False) -> DecisionPackage:
    """Approval is an explicit human action; no default/implicit approval."""
    requested = set(format_ids)
    available = {c.format_id for c in package.candidates}
    if not requested or not requested.issubset(available):
        raise ValueError("Selected formats must be non-empty members of the Pareto set")
    if not human_approved:
        raise PermissionError("Human approval is required")
    package.decision_status = "APPROVED"
    return package
