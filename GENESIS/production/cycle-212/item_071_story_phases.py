"""GEN-PROD-071: validate the dramatic phases of a story."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any
import json

PHASES = ("beginning", "development", "climax", "ending")
REQUIRED_FIELDS = ("id", "phase", "summary", "purpose", "evidence_refs")
PHASE_ORDER = {name: index for index, name in enumerate(PHASES)}

@dataclass(frozen=True)
class Finding:
    code: str
    path: str
    message: str

@dataclass(frozen=True)
class PhaseReport:
    valid: bool
    phase_order: tuple[str, ...]
    covered_phases: tuple[str, ...]
    findings: tuple[Finding, ...]
    def to_dict(self) -> dict[str, Any]:
        return {"valid": self.valid, "phase_order": list(self.phase_order),
                "covered_phases": list(self.covered_phases),
                "findings": [f.__dict__ for f in self.findings]}

def _nonempty(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())

def validate_story_phases(document: dict[str, Any]) -> PhaseReport:
    """Validate phase coverage/order, beat identity, and evidence referential integrity."""
    findings: list[Finding] = []
    if not isinstance(document, dict):
        return PhaseReport(False, (), (), (Finding("DOC_TYPE", "$", "Document must be an object."),))
    beats = document.get("beats")
    evidence = document.get("evidence", [])
    if not isinstance(beats, list) or not beats:
        findings.append(Finding("BEATS_REQUIRED", "$.beats", "At least one story beat is required."))
        beats = []
    if not isinstance(evidence, list):
        findings.append(Finding("EVIDENCE_TYPE", "$.evidence", "Evidence must be a list."))
        evidence = []
    evidence_ids: set[str] = set()
    for i, item in enumerate(evidence):
        if not isinstance(item, dict) or not _nonempty(item.get("id")):
            findings.append(Finding("EVIDENCE_ID", f"$.evidence[{i}].id", "Evidence item needs a non-empty id."))
        elif item["id"] in evidence_ids:
            findings.append(Finding("EVIDENCE_DUPLICATE", f"$.evidence[{i}].id", "Evidence IDs must be unique."))
        else:
            evidence_ids.add(item["id"])
    seen_ids: set[str] = set()
    seen_phases: list[str] = []
    previous = -1
    for i, beat in enumerate(beats):
        path = f"$.beats[{i}]"
        if not isinstance(beat, dict):
            findings.append(Finding("BEAT_TYPE", path, "Beat must be an object."))
            continue
        for field in REQUIRED_FIELDS:
            if field not in beat:
                findings.append(Finding("FIELD_REQUIRED", f"{path}.{field}", f"Missing required field: {field}."))
        beat_id = beat.get("id")
        if _nonempty(beat_id):
            if beat_id in seen_ids:
                findings.append(Finding("BEAT_ID_DUPLICATE", f"{path}.id", "Beat IDs must be unique."))
            seen_ids.add(beat_id)
        else:
            findings.append(Finding("BEAT_ID", f"{path}.id", "Beat id must be a non-empty string."))
        phase = beat.get("phase")
        if phase not in PHASE_ORDER:
            findings.append(Finding("PHASE_INVALID", f"{path}.phase", f"Phase must be one of {PHASES}."))
            continue
        seen_phases.append(phase)
        rank = PHASE_ORDER[phase]
        if rank < previous:
            findings.append(Finding("PHASE_ORDER", f"{path}.phase", "Story phases must not move backwards."))
        previous = max(previous, rank)
        for field in ("summary", "purpose"):
            if not _nonempty(beat.get(field)):
                findings.append(Finding("TEXT_REQUIRED", f"{path}.{field}", f"{field} must be non-empty."))
        refs = beat.get("evidence_refs")
        if not isinstance(refs, list) or not refs:
            findings.append(Finding("EVIDENCE_REQUIRED", f"{path}.evidence_refs", "Each beat needs at least one evidence reference."))
        else:
            for j, ref in enumerate(refs):
                if not isinstance(ref, str) or ref not in evidence_ids:
                    findings.append(Finding("EVIDENCE_DANGLING", f"{path}.evidence_refs[{j}]", f"Unknown evidence id: {ref!r}."))
    covered = tuple(p for p in PHASES if p in seen_phases)
    for phase in PHASES:
        if phase not in covered:
            findings.append(Finding("PHASE_MISSING", "$.beats", f"Missing required phase: {phase}."))
    if document.get("phase_contract", list(PHASES)) != list(PHASES):
        findings.append(Finding("PHASE_CONTRACT", "$.phase_contract", "phase_contract must declare the canonical four phases in order."))
    return PhaseReport(not findings, tuple(seen_phases), covered, tuple(findings))

def compile_story_phases(document: dict[str, Any]) -> dict[str, Any]:
    """Build deterministic phase index; invalid documents are never compiled."""
    report = validate_story_phases(document)
    if not report.valid:
        raise ValueError(json.dumps(report.to_dict(), ensure_ascii=False, sort_keys=True))
    grouped = {phase: [] for phase in PHASES}
    for beat in document["beats"]:
        grouped[beat["phase"]].append(beat["id"])
    return {"schema_version": "1.0", "story_id": document.get("story_id"),
            "phase_order": list(PHASES), "beats_by_phase": grouped,
            "total_beats": len(document["beats"])}
