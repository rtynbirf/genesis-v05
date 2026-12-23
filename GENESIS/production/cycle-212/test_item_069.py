import unittest

from item_069_concept_approval import (
    QUESTIONS,
    SOURCE_TITLE,
    approve_concept,
)
from test_item_068 import inputs as package_inputs


def approved_answers():
    return {q: True for q in QUESTIONS}


def inputs(decision="APPROVED", approver="Showrunner", answers=None):
    data = package_inputs()
    from item_068_concept_package import assemble_concept_package
    package = assemble_concept_package(data)
    return {
        "concept_package": package,
        "concept_package_sha256": package["concept_package_sha256"],
        "decision": decision,
        "approver": approver,
        "authority_role": "Head of Studio",
        "answers": dict(answers) if answers else approved_answers(),
        "rejection_reason": None if decision == "APPROVED" else "Conflict grounding unsupported",
        "signature_ref": "SIG-069-001",
        "approved_on": "2026-12-22",
    }


class ConceptApproval069Tests(unittest.TestCase):
    def test_verbatim_source_title(self):
        self.assertEqual(SOURCE_TITLE, "Утверждение концепции.")

    def test_valid_approval_unlocks_stage4(self):
        result = approve_concept(inputs())
        self.assertEqual(result["decision"], "APPROVED")
        self.assertEqual(result["concept_package_ref"], result["concept_package_sha256"])

    def test_five_questions_present(self):
        self.assertEqual(len(QUESTIONS), 5)
        result = approve_concept(inputs())
        self.assertEqual(set(result["answers"]), set(QUESTIONS))

    def test_deterministic_hash(self):
        self.assertEqual(approve_concept(inputs())["approval_sha256"],
                         approve_concept(inputs())["approval_sha256"])

    def test_one_false_answer_forces_rejection(self):
        answers = approved_answers()
        answers["q_rights_and_safety_clear"] = False
        with self.assertRaises(ValueError):
            approve_concept(inputs(answers=answers))

    def test_rejected_path(self):
        answers = approved_answers()
        answers["q_visual_feasibility"] = False
        result = approve_concept(inputs(decision="REJECTED", answers=answers))
        self.assertEqual(result["decision"], "REJECTED")
        self.assertTrue(result["rejection_reason"])

    def test_rejected_requires_reason(self):
        data = inputs(decision="REJECTED")
        data["rejection_reason"] = None
        with self.assertRaises(ValueError):
            approve_concept(data)

    def test_rejection_reason_not_allowed_on_approve(self):
        data = inputs()
        data["rejection_reason"] = "why not"
        with self.assertRaises(ValueError):
            approve_concept(data)

    def test_sha_binding_enforced(self):
        data = inputs()
        data["concept_package_sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            approve_concept(data)

    def test_wrong_package_item_rejected(self):
        data = inputs()
        data["concept_package"]["item_id"] = "GEN-PROD-067"
        with self.assertRaises(ValueError):
            approve_concept(data)

    def test_double_approval_rejected(self):
        data = inputs()
        data["concept_package"]["approval_status"] = "APPROVED"
        with self.assertRaises(ValueError):
            approve_concept(data)

    def test_missing_question_rejected(self):
        data = inputs()
        del data["answers"]["q_audience_fit"]
        with self.assertRaises(ValueError):
            approve_concept(data)

    def test_extra_question_rejected(self):
        data = inputs()
        data["answers"]["q_extra"] = True
        with self.assertRaises(ValueError):
            approve_concept(data)

    def test_non_boolean_answer_rejected(self):
        data = inputs()
        data["answers"]["q_audience_fit"] = "yes"
        with self.assertRaises(ValueError):
            approve_concept(data)

    def test_packager_cannot_approve(self):
        with self.assertRaises(ValueError):
            approve_concept(inputs(approver="Integration Engineer"))

    def test_invalid_date_rejected(self):
        data = inputs()
        data["approved_on"] = "2026-02-30"
        with self.assertRaises(ValueError):
            approve_concept(data)

    def test_missing_signature_rejected(self):
        data = inputs()
        data["signature_ref"] = "  "
        with self.assertRaises(ValueError):
            approve_concept(data)

    def test_unknown_input_field(self):
        data = inputs()
        data["auto_approve"] = True
        with self.assertRaises(ValueError):
            approve_concept(data)

    def test_missing_input_field(self):
        data = inputs()
        del data["answers"]
        with self.assertRaises(ValueError):
            approve_concept(data)


class MandateDecisionTests(unittest.TestCase):
    """Owner mandate РШ-028/РШ-029: decision by achieved criterion (AS-RV-7)."""

    def mandate_inputs(self, **overrides):
        data = inputs()
        data["authority_role"] = "polymath_agent_mandate_rsh029"
        data["mandate_ref"] = "РШ-028 + РШ-029 (ТЗ v2, раздел 12)"
        data["criteria_evidence_refs"] = [
            "EV-069-Q-audience", "EV-069-Q-causality", "EV-069-Q-visual",
            "EV-069-Q-gates", "EV-069-Q-rights"]
        data.update(overrides)
        return data

    def test_mandate_approval_records_as_rv7_signoff(self):
        result = approve_concept(self.mandate_inputs())
        self.assertEqual(result["decision"], "APPROVED")
        self.assertEqual(result["mandate"]["mandate_ref"],
                         "РШ-028 + РШ-029 (ТЗ v2, раздел 12)")
        self.assertEqual(
            result["mandate"]["signoff"],
            "мандат владельца: полимат-агент; критерии выполнены: "
            + ", ".join(QUESTIONS))

    def test_mandate_approval_sha_binds_record(self):
        first = approve_concept(self.mandate_inputs())
        second = approve_concept(self.mandate_inputs())
        self.assertEqual(first["approval_sha256"], second["approval_sha256"])

    def test_mandate_requires_mandate_ref(self):
        data = self.mandate_inputs()
        del data["mandate_ref"]
        with self.assertRaises(ValueError):
            approve_concept(data)

    def test_mandate_requires_criteria_evidence_refs(self):
        data = self.mandate_inputs(criteria_evidence_refs=[])
        with self.assertRaises(ValueError):
            approve_concept(data)

    def test_mandate_fields_forbidden_for_other_roles(self):
        data = inputs()
        data["mandate_ref"] = "unrelated ref"
        with self.assertRaises(ValueError):
            approve_concept(data)


if __name__ == "__main__":
    unittest.main()
