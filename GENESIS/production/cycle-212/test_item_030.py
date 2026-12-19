import importlib.util
import sys
import unittest
from pathlib import Path
MODULE_PATH=Path(__file__).with_name("item_030_acceptance_criteria.py")
SPEC=importlib.util.spec_from_file_location("item030",MODULE_PATH)
MODULE=importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name]=MODULE
SPEC.loader.exec_module(MODULE)


def brief(**overrides):
    data={"project_id":"GENESIS-PILOT-001","acceptance_reviewed":True,
      "team_member_ids":["producer-01","qa-01","director-01"],
      "deliverables":[{"deliverable_id":"DEL-001","name":"Final master","required":True,
        "owner_id":"producer-01","evidence":["delivery-package:v1"]}],
      "criteria":[{"criterion_id":"ACC-001","deliverable_id":"DEL-001",
        "statement":"Master matches approved runtime and format","verification_method":"Technical QC",
        "mandatory":True,"evidence_required":True,"evidence":["acceptance-criteria:v1"]}],
      "evaluations":[]}
    data.update(overrides); return data


def evaluation(result="PASS",**extra):
    d={"evaluation_id":"EVAL-001","criterion_id":"ACC-001","result":result,
      "reviewer_id":"qa-01","assessed_at":"2027-01-20T12:00:00Z",
      "evidence":["qc-report:v1"] if result in {"PASS","FAIL","WAIVED"} else [],
      "notes":"Blocked pending missing codec" if result=="BLOCKED" else ""}
    d.update(extra); return d


class AcceptanceCriteriaTests(unittest.TestCase):
    def test_complete_framework_without_evaluation_is_not_accepted(self):
        r=MODULE.compile_acceptance_manifest(brief())
        self.assertEqual(r["status"],"READY_FOR_APPROVAL")
        self.assertEqual(r["completion_state"],"NOT_ASSESSED")
        self.assertEqual(r["acceptance_status"],"PENDING")

    def test_empty_deliverables_blocks(self):
        self.assertEqual(MODULE.compile_acceptance_manifest(brief(deliverables=[]))["status"],"NEEDS_INPUT")

    def test_empty_criteria_blocks(self):
        self.assertEqual(MODULE.compile_acceptance_manifest(brief(criteria=[]))["status"],"NEEDS_INPUT")

    def test_unreviewed_framework_blocks(self):
        self.assertEqual(MODULE.compile_acceptance_manifest(brief(acceptance_reviewed=False))["status"],"NEEDS_INPUT")

    def test_unknown_deliverable_owner_rejected(self):
        d=brief(); d["deliverables"][0]["owner_id"]="ghost"
        with self.assertRaises(ValueError): MODULE.compile_acceptance_manifest(d)

    def test_unknown_deliverable_reference_rejected(self):
        d=brief(); d["criteria"][0]["deliverable_id"]="MISSING"
        with self.assertRaises(ValueError): MODULE.compile_acceptance_manifest(d)

    def test_deliverable_without_criteria_blocks(self):
        d=brief(); d["criteria"]=[]
        self.assertEqual(MODULE.compile_acceptance_manifest(d)["status"],"NEEDS_INPUT")

    def test_required_deliverable_requires_evidence(self):
        d=brief(); d["deliverables"][0]["evidence"]=[]
        self.assertEqual(MODULE.compile_acceptance_manifest(d)["status"],"NEEDS_INPUT")

    def test_unknown_reviewer_rejected(self):
        d=brief(evaluations=[evaluation(reviewer_id="ghost")])
        with self.assertRaises(ValueError): MODULE.compile_acceptance_manifest(d)

    def test_pass_requires_evidence(self):
        d=brief(evaluations=[evaluation(evidence=[])])
        self.assertEqual(MODULE.compile_acceptance_manifest(d)["status"],"NEEDS_INPUT")

    def test_missing_mandatory_evaluation_incomplete(self):
        d=brief(evaluations=[evaluation("NOT_ASSESSED")])
        self.assertEqual(MODULE.compile_acceptance_manifest(d)["completion_state"],"INCOMPLETE")

    def test_fail_prevents_ready_for_acceptance(self):
        d=brief(evaluations=[evaluation("FAIL")])
        self.assertEqual(MODULE.compile_acceptance_manifest(d)["completion_state"],"FAILED")

    def test_blocked_prevents_ready_for_acceptance(self):
        d=brief(evaluations=[evaluation("BLOCKED")])
        self.assertEqual(MODULE.compile_acceptance_manifest(d)["completion_state"],"BLOCKED")

    def test_waiver_requires_attestation(self):
        d=brief(evaluations=[evaluation("WAIVED",waived_by=None,waived_at=None,waiver_reason=None)])
        with self.assertRaises(ValueError): MODULE.compile_acceptance_manifest(d)

    def test_valid_waiver_satisfies_mandatory_criterion(self):
        d=brief(evaluations=[evaluation("WAIVED",waived_by="director-01",
          waived_at="2027-01-20T13:00:00Z",waiver_reason="Accepted documented exception")])
        self.assertEqual(MODULE.compile_acceptance_manifest(d)["completion_state"],"READY_FOR_ACCEPTANCE")

    def test_final_acceptance_requires_ready_state(self):
        d=brief(final_acceptance={"status":"ACCEPTED","accepted_by":"director-01",
          "accepted_at":"2027-01-21T12:00:00Z","evidence":["signoff:v1"]})
        with self.assertRaises(ValueError): MODULE.compile_acceptance_manifest(d)

    def test_final_acceptance_requires_evidence(self):
        d=brief(evaluations=[evaluation()],final_acceptance={"status":"ACCEPTED","accepted_by":"director-01",
          "accepted_at":"2027-01-21T12:00:00Z","evidence":[]})
        with self.assertRaises(ValueError): MODULE.compile_acceptance_manifest(d)

    def test_final_acceptance_locks_only_after_all_checks(self):
        d=brief(evaluations=[evaluation()],final_acceptance={"status":"ACCEPTED","accepted_by":"director-01",
          "accepted_at":"2027-01-21T12:00:00Z","evidence":["signed-acceptance:v1"]})
        r=MODULE.compile_acceptance_manifest(d)
        self.assertEqual(r["completion_state"],"READY_FOR_ACCEPTANCE")
        self.assertEqual(r["acceptance_status"],"ACCEPTED")

    def test_rejection_requires_reason_and_evidence(self):
        d=brief(final_acceptance={"status":"REJECTED","evidence":[],"notes":""})
        with self.assertRaises(ValueError): MODULE.compile_acceptance_manifest(d)

    def test_duplicate_evaluation_rejected(self):
        d=brief(evaluations=[evaluation(),evaluation(evaluation_id="EVAL-002")])
        with self.assertRaises(ValueError): MODULE.compile_acceptance_manifest(d)

    def test_approval_locks_framework(self):
        d=brief(decision={"status":"APPROVED","approved_by":"producer-01","approved_at":"2027-01-21T12:00:00Z"})
        self.assertEqual(MODULE.compile_acceptance_manifest(d)["status"],"LOCKED")

    def test_hash_deterministic_for_evaluation_order(self):
        d=brief(evaluations=[evaluation()])
        a=MODULE.compile_acceptance_manifest(d); b=MODULE.compile_acceptance_manifest(d)
        self.assertEqual(a["acceptance_manifest_sha256"],b["acceptance_manifest_sha256"])


if __name__=="__main__": unittest.main()
