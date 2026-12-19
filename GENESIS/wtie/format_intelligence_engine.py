"""Format Intelligence Engine (FIE), GENESIS SRC-POS-0001.

Builds and evaluates multiple production-form hypotheses without confusing
work form with purpose, audience, platform, distribution, duration, episode
count, technical specification or production method. Standard library only.
"""
from __future__ import annotations

ENGINE_ID = "DEV-FIE-001"
ENGINE_VERSION = "1.0.0"

SOURCE_POSITION = {
    "position_id": "SRC-POS-0001",
    "source_number": 1,
    "source_stage": 1,
    "source_line": 22,
    "original_wording": (
        "Определение типа произведения: полнометражный мультфильм, "
        "короткометражка, сериал, эпизод, образовательное видео, "
        "рекламный ролик или иной формат."
    ),
}

# These are source vocabulary labels, not a closed taxonomy. Some are
# orthogonal: an episode is a unit of a series; educational/promotional are
# content modes and may coexist with a film, short or series.
SOURCE_FORMAT_LABELS = {
    "FEATURE_FILM", "SHORT_FILM", "SERIES", "EPISODE",
    "EDUCATIONAL_VIDEO", "ADVERTISING_VIDEO", "OTHER",
}
WORK_FORMS = {
    "STANDALONE_LONGFORM", "STANDALONE_SHORTFORM", "SERIAL_WORK",
    "EPISODE_UNIT", "VIDEO_ASSET", "CAMPAIGN_ASSET", "OTHER",
}
NARRATIVE_STRUCTURES = {
    "SELF_CONTAINED", "EPISODIC", "SERIALIZED", "MODULAR",
    "NON_NARRATIVE", "UNKNOWN",
}
CONTENT_MODES = {
    "NARRATIVE", "EDUCATIONAL", "INFORMATIONAL", "PROMOTIONAL",
    "EXPERIMENTAL", "MIXED", "UNKNOWN",
}
EVIDENCE_STATES = {"OBSERVED", "SOURCED", "HYPOTHESIS", "UNKNOWN"}
DECISION_STATES = {"EXPLORE", "PROVISIONAL", "APPROVED", "REJECTED", "DEFERRED"}

# Position 1 owns the work-form decision only. These fields are explicitly
# handed to later source positions and must not be silently decided here.
OUT_OF_SCOPE_FIELDS = {
    "primary_purpose": 2,
    "audience": 3,
    "age_group": 4,
    "viewing_platform": 5,
    "distribution_format": 6,
    "genre": 7,
    "subgenre": 8,
    "artistic_concept": 9,
    "emotional_effect": 10,
    "educational_entertainment_information_mix": 11,
    "duration": 12,
    "episode_and_season_count": 13,
    "technical_specification": 14,
    "production_method": 15,
}


def _token(value):
    return str(value or "UNKNOWN").strip().upper().replace("-", "_").replace(" ", "_")


def _list(value, name, errors):
    if not isinstance(value, list):
        errors.append(f"{name} must be a list")
        return []
    if any(not isinstance(item, dict) for item in value):
        errors.append(f"{name} entries must be objects")
        return []
    return value


def validate_format_hypotheses(package: dict) -> dict:
    """Validate a set of competing, evidence-labelled work-form hypotheses.

    No automatic winner is selected. Approval is an explicit human decision.
    The package can retain multiple viable routes or defer the choice.
    """
    if not isinstance(package, dict):
        raise TypeError("package must be a dictionary")

    errors, warnings = [], []
    hypotheses = _list(package.get("hypotheses", []), "hypotheses", errors)
    ids, normalized = set(), []
    approved = []

    for index, item in enumerate(hypotheses):
        hid = str(item.get("hypothesis_id", "")).strip()
        if not hid:
            errors.append(f"hypotheses[{index}] missing hypothesis_id")
        elif hid in ids:
            errors.append(f"duplicate hypothesis_id: {hid}")
        ids.add(hid)

        label = _token(item.get("source_format_label"))
        form = _token(item.get("work_form"))
        narrative = _token(item.get("narrative_structure"))
        modes_raw = item.get("content_modes", [])
        if not isinstance(modes_raw, list):
            errors.append(f"{hid}: content_modes must be a list")
            modes_raw = []
        modes = sorted({_token(x) for x in modes_raw})
        evidence = _token(item.get("evidence_state"))
        state = _token(item.get("decision_state"))

        if label not in SOURCE_FORMAT_LABELS:
            errors.append(f"{hid}: invalid source_format_label {label}")
        if form not in WORK_FORMS:
            errors.append(f"{hid}: invalid work_form {form}")
        if narrative not in NARRATIVE_STRUCTURES:
            errors.append(f"{hid}: invalid narrative_structure {narrative}")
        if not modes or set(modes) - CONTENT_MODES:
            errors.append(f"{hid}: content_modes must contain valid content mode(s)")
        if evidence not in EVIDENCE_STATES:
            errors.append(f"{hid}: invalid evidence_state {evidence}")
        if state not in DECISION_STATES:
            errors.append(f"{hid}: invalid decision_state {state}")

        rationale = str(item.get("rationale", "")).strip()
        if not rationale:
            errors.append(f"{hid}: rationale is required")
        assumptions = item.get("assumptions", [])
        if not isinstance(assumptions, list) or any(
            not isinstance(x, str) or not x.strip() for x in assumptions
        ):
            errors.append(f"{hid}: assumptions must be non-empty strings")
            assumptions = []
        evidence_refs = item.get("evidence_refs", [])
        if not isinstance(evidence_refs, list) or any(
            not isinstance(x, str) or not x.strip() for x in evidence_refs
        ):
            errors.append(f"{hid}: evidence_refs must be non-empty strings")
            evidence_refs = []

        if state == "APPROVED":
            approved.append(hid)
            if evidence == "UNKNOWN":
                errors.append(f"{hid}: UNKNOWN evidence cannot support approval")
            if evidence == "HYPOTHESIS":
                warnings.append(f"{hid}: approval relies on a hypothesis; validation is required")
        if evidence in {"SOURCED", "OBSERVED"} and not evidence_refs:
            errors.append(f"{hid}: sourced/observed evidence requires evidence_refs")
        if evidence == "HYPOTHESIS" and not assumptions:
            warnings.append(f"{hid}: hypothesis has no recorded assumptions")

        # An episode can be both a unit and part of a series; do not force
        # the source labels into a mutually exclusive enum.
        parent = item.get("parent_work_id")
        if label == "EPISODE" and not parent:
            warnings.append(f"{hid}: episode has no parent_work_id; standalone status needs clarification")
        if label == "EDUCATIONAL_VIDEO" and "EDUCATIONAL" not in modes:
            warnings.append(f"{hid}: educational label is not reflected in content_modes")
        if label == "ADVERTISING_VIDEO" and "PROMOTIONAL" not in modes:
            warnings.append(f"{hid}: advertising label is not reflected in content_modes")

        normalized.append({
            **item, "hypothesis_id": hid, "source_format_label": label,
            "work_form": form, "narrative_structure": narrative,
            "content_modes": modes, "evidence_state": evidence,
            "decision_state": state, "assumptions": assumptions,
            "evidence_refs": evidence_refs,
        })

    if len(approved) > 1:
        warnings.append("multiple approved hypotheses are retained; confirm whether they are complementary or conflicting")
    if not hypotheses:
        warnings.append("no format hypotheses supplied; discovery is required")

    # Catch scope leakage rather than silently accepting a format engine
    # making decisions owned by adjacent source positions.
    for field, owner in OUT_OF_SCOPE_FIELDS.items():
        if field in package:
            warnings.append(f"{field} is owned by source position {owner}; preserve as an unresolved handoff")

    state = "NEEDS_HUMAN_REVIEW" if errors else (
        "NEEDS_DISCOVERY" if not hypotheses or warnings else "READY_FOR_HUMAN_DECISION"
    )
    return {
        "engine_id": ENGINE_ID,
        "engine_version": ENGINE_VERSION,
        "source_position": SOURCE_POSITION,
        "hypotheses": normalized,
        "approved_hypothesis_ids": approved,
        "errors": errors,
        "warnings": warnings,
        "status": state,
        "requires_human_approval": True,
        "automatic_winner": None,
        "out_of_scope_handoffs": OUT_OF_SCOPE_FIELDS.copy(),
    }
