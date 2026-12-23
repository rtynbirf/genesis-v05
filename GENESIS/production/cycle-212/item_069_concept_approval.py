#!/usr/bin/env python3
"""GEN-PROD-069: approval gate for the Concept Package.

Source title (verbatim): «Утверждение концепции.»

An authorized decision-maker answers five fixed acceptance questions and
signs the decision. APPROVED requires every question answered true; any
false answer forces REJECTED with a reason. The module binds the decision
to the exact package hash, refuses double approval of an already approved
package, and emits the approval record that unlocks GEN-PROD-070 (story
structure). The module never approves by itself: it only records a
complete, verifiable attestation.

Decision authority (wave 2, aligned with governance 2026-12-22): under
the owner mandate (РШ-028, РШ-029) the polymath agent decides by
"achieved criterion" — the AS-RV-7 rule for gates that formerly required
a human. Mandate decisions use authority_role
``polymath_agent_mandate_rsh029`` and MUST carry ``mandate_ref`` plus
``criteria_evidence_refs``; the record then embeds the AS-RV-7 signoff
string «мандат владельца: полимат-агент; критерии выполнены: …». The
child-safety and science-correctness criteria inside the five questions
are never weakened by the mandate (AS-RV-7). Approval of the downstream
SCREENPLAY remains with the user per РШ-027 / AS-LC-7 and cannot be
delegated by this record.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

SOURCE_ID = 69
SOURCE_TITLE = "Утверждение концепции."
ALGORITHM_VERSION = "1.1.0"
MANDATE_ROLE = "polymath_agent_mandate_rsh029"

# Five fixed acceptance questions (GENESIS 3.1 audit discipline).
QUESTIONS = (
    "q_audience_fit",
    "q_dramatic_causality",
    "q_visual_feasibility",
    "q_gate_evidence_complete",
    "q_rights_and_safety_clear",
)
QUESTION_TEXT = {
    "q_audience_fit": "Концепция соответствует объявленной аудитории и творческой цели.",
    "q_dramatic_causality": "Центральный конфликт обоснован необходимостью или вероятностью.",
    "q_visual_feasibility": "Визуальное обещание реализуемо в заявленном визуальном архетипе.",
    "q_gate_evidence_complete": "Все врата GEN-PROD-062..066 имеют подписанные доказательства.",
    "q_rights_and_safety_clear": "Правовые и безопасностные риски концепции отсутствуют или разрешены.",
}
DECISIONS = ("APPROVED", "REJECTED")
INPUT_FIELDS = {
    "concept_package",
    "concept_package_sha256",
    "decision",
    "approver",
    "authority_role",
    "answers",
    "rejection_reason",
    "signature_ref",
    "approved_on",
}
OPTIONAL_FIELDS = {
    "mandate_ref",
    "criteria_evidence_refs",
}


def _req(value: object, key: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key}: non-empty string required")
    return value.strip()


def _sha256(value: object) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True,
                         separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _validate_package(data: dict) -> dict:
    package = data["concept_package"]
    if not isinstance(package, dict) or package.get("item_id") != "GEN-PROD-068":
        raise ValueError("concept_package must be a GEN-PROD-068 Concept Package")
    if data["concept_package_sha256"] != package.get("concept_package_sha256"):
        raise ValueError("concept_package_sha256 does not bind the supplied package")
    if package.get("package_status") != "ASSEMBLED_PENDING_APPROVAL":
        raise ValueError("concept package must be ASSEMBLED_PENDING_APPROVAL")
    if package.get("approval_status") != "NOT_APPROVED":
        raise ValueError("concept package is already approved; a new package version "
                         "is required for a changed decision")
    return package


def approve_concept(data: dict) -> dict:
    """Record a complete attestation for the Concept Package."""
    if not isinstance(data, dict):
        raise ValueError("input must be an object")
    allowed = INPUT_FIELDS | OPTIONAL_FIELDS
    unknown = set(data) - allowed
    if unknown:
        raise ValueError(f"unknown input fields {sorted(unknown)}")
    missing = INPUT_FIELDS - set(data)
    if missing:
        raise ValueError(f"missing input fields {sorted(missing)}")

    package = _validate_package(data)
    decision = data["decision"]
    if decision not in DECISIONS:
        raise ValueError(f"decision must be one of {list(DECISIONS)}")
    answers = data["answers"]
    if not isinstance(answers, dict) or set(answers) != set(QUESTIONS):
        raise ValueError(f"answers must contain exactly {list(QUESTIONS)}")
    for key, value in answers.items():
        if not isinstance(value, bool):
            raise ValueError(f"answers.{key} must be a boolean")

    approver = _req(data["approver"], "approver")
    authority_role = _req(data["authority_role"], "authority_role")
    packaged_by = package.get("packaged_by")
    if approver == packaged_by:
        raise ValueError("approver must differ from the packager")

    approved_on = _req(data["approved_on"], "approved_on")
    try:
        date.fromisoformat(approved_on)
    except ValueError:
        raise ValueError("approved_on must be a real ISO date YYYY-MM-DD") from None
    signature_ref = _req(data["signature_ref"], "signature_ref")

    mandate_ref = data.get("mandate_ref")
    criteria_refs = data.get("criteria_evidence_refs")
    mandate = {}
    if authority_role == MANDATE_ROLE:
        if not isinstance(mandate_ref, str) or not mandate_ref.strip():
            raise ValueError(
                f"authority_role {MANDATE_ROLE} requires a non-empty mandate_ref "
                "(the recorded owner mandate decision)")
        if not isinstance(criteria_refs, list) or not criteria_refs or any(
                not isinstance(x, str) or not x.strip() for x in criteria_refs):
            raise ValueError(
                f"authority_role {MANDATE_ROLE} requires non-empty criteria_evidence_refs "
                "(evidence per acceptance question, AS-RV-7)")
        criteria_refs = [x.strip() for x in criteria_refs]
        fulfilled = ", ".join(q for q in QUESTIONS if answers[q]) if decision == "APPROVED" else "—"
        mandate = {
            "mandate_ref": mandate_ref.strip(),
            "criteria_evidence_refs": criteria_refs,
            "signoff": f"мандат владельца: полимат-агент; критерии выполнены: {fulfilled}",
        }
    elif mandate_ref not in (None, "") or criteria_refs not in (None, ""):
        raise ValueError(
            "mandate_ref/criteria_evidence_refs are only allowed with authority_role "
            f"{MANDATE_ROLE}")

    rejection_reason = data["rejection_reason"]
    if decision == "REJECTED":
        if not isinstance(rejection_reason, str) or not rejection_reason.strip():
            raise ValueError("REJECTED requires a non-empty rejection_reason")
        rejection_reason = rejection_reason.strip()
    else:
        if rejection_reason not in (None, ""):
            raise ValueError("rejection_reason is only allowed with REJECTED")
        false_answers = [q for q in QUESTIONS if not answers[q]]
        if false_answers:
            raise ValueError(f"APPROVED requires all five questions true; false: {false_answers}")
        rejection_reason = None

    result = {
        "item_id": "GEN-PROD-069",
        "source_title": SOURCE_TITLE,
        "algorithm_version": ALGORITHM_VERSION,
        "concept_id": package["concept_id"],
        "project_id": package["project_id"],
        "concept_package_sha256": data["concept_package_sha256"],
        "concept_package_ref": data["concept_package_sha256"],
        "decision": decision,
        "answers": {q: answers[q] for q in QUESTIONS},
        "question_text": {q: QUESTION_TEXT[q] for q in QUESTIONS},
        "approver": {
            "name": approver,
            "authority_role": authority_role,
            "signature_ref": signature_ref,
            "approved_on": approved_on,
        },
        "mandate": mandate,
        "rejection_reason": rejection_reason,
        "guardrails": [
            "APPROVED requires all five acceptance questions answered true; any false forces REJECTED.",
            "The decision is cryptographically bound to the exact package hash.",
            "An already approved package cannot be approved again; changes require a new package version.",
            "The approver must differ from the packager; the module never approves by itself.",
            "APPROVED unlocks GEN-PROD-070 (story structure); REJECTED returns the concept to rework.",
            "Mandate decisions (polymath_agent_mandate_rsh029) require mandate_ref + per-question evidence and embed the AS-RV-7 signoff string; child-safety and science criteria are never weakened (AS-RV-7).",
            "Screenplay approval downstream remains with the user (РШ-027, AS-LC-7); this record does not lift the project pause.",
        ],
    }
    result["approval_sha256"] = _sha256(result)
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args(argv)
    try:
        out = json.dumps(approve_concept(json.loads(args.input.read_text(encoding="utf-8"))),
                         ensure_ascii=False, indent=2) + "\n"
        if args.output:
            args.output.write_text(out, encoding="utf-8")
        else:
            sys.stdout.write(out)
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("GEN-PROD-069 ERROR:", exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
