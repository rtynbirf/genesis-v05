import importlib.util
import sys
import unittest
from pathlib import Path
MODULE_PATH=Path(__file__).with_name("item_027_approval_rules.py")
SPEC=importlib.util.spec_from_file_location("item027",MODULE_PATH)
MODULE=importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name]=MODULE
SPEC.loader.exec_module(MODULE)


def brief(**overrides):
    data={"project_id":"GENESIS-PILOT-001","approval_rules_reviewed":True,
      "team_member_ids":["producer-01","director-01","reviewer-01","qa-01"],
      "policies":[{"policy_id":"POLICY-SOURCE","applies_to":"source","owner_id":"producer-01",
        "reviewer_ids":["reviewer-01"],"approver_ids":["director-01","producer-01"],
        "min_approvals":1,"separation_of_duties":True,
        "required_evidence":["source-file","version-reference"],
        "required_checks":["integrity","completeness"],"rejection_requires_reason":True,
        "evidence":["approval-policy:v1"]}]}
    data.update(overrides)
    return data


class ApprovalRulesTests(unittest.TestCase):
    def test_complete_rulebook_compiles(self):
        r=MODULE.compile_material_approval_rules(brief())
        self.assertEqual(r["status"],"READY_FOR_APPROVAL")
        self.assertEqual(r["policy_count"],1)
        self.assertEqual(r["reviewer_assignment_count"],1)

    def test_empty_policies_blocks(self):
        self.assertEqual(MODULE.compile_material_approval_rules(brief(policies=[]))["status"],"NEEDS_INPUT")

    def test_unreviewed_rulebook_blocks(self):
        self.assertEqual(MODULE.compile_material_approval_rules(brief(approval_rules_reviewed=False))["status"],"NEEDS_INPUT")

    def test_unknown_owner_rejected(self):
        d=brief(); d["policies"][0]["owner_id"]="ghost"
        with self.assertRaises(ValueError): MODULE.compile_material_approval_rules(d)

    def test_unknown_reviewer_rejected(self):
        d=brief(); d["policies"][0]["reviewer_ids"]=["ghost"]
        with self.assertRaises(ValueError): MODULE.compile_material_approval_rules(d)

    def test_unknown_approver_rejected(self):
        d=brief(); d["policies"][0]["approver_ids"]=["ghost"]
        with self.assertRaises(ValueError): MODULE.compile_material_approval_rules(d)

    def test_empty_reviewers_rejected(self):
        d=brief(); d["policies"][0]["reviewer_ids"]=[]
        with self.assertRaises(ValueError): MODULE.compile_material_approval_rules(d)

    def test_empty_approvers_rejected(self):
        d=brief(); d["policies"][0]["approver_ids"]=[]
        with self.assertRaises(ValueError): MODULE.compile_material_approval_rules(d)

    def test_invalid_quorum_rejected(self):
        for v in (0,3,True):
            d=brief(); d["policies"][0]["min_approvals"]=v
            with self.subTest(value=v), self.assertRaises(ValueError): MODULE.compile_material_approval_rules(d)

    def test_separation_of_duties_enforced(self):
        d=brief(); d["policies"][0]["approver_ids"]=["reviewer-01"]
        with self.assertRaises(ValueError): MODULE.compile_material_approval_rules(d)

    def test_separation_can_be_disabled(self):
        d=brief(); d["policies"][0]["approver_ids"]=["reviewer-01"]; d["policies"][0]["separation_of_duties"]=False
        self.assertEqual(MODULE.compile_material_approval_rules(d)["status"],"READY_FOR_APPROVAL")

    def test_invalid_category_rejected(self):
        d=brief(); d["policies"][0]["applies_to"]="draft"
        with self.assertRaises(ValueError): MODULE.compile_material_approval_rules(d)

    def test_duplicate_policy_id_rejected(self):
        d=brief(); d["policies"].append(dict(d["policies"][0],applies_to="working"))
        with self.assertRaises(ValueError): MODULE.compile_material_approval_rules(d)

    def test_duplicate_category_policy_rejected(self):
        d=brief(); d["policies"].append(dict(d["policies"][0],policy_id="POLICY-SOURCE-2"))
        with self.assertRaises(ValueError): MODULE.compile_material_approval_rules(d)

    def test_missing_policy_evidence_blocks(self):
        d=brief(); d["policies"][0]["evidence"]=[]
        self.assertEqual(MODULE.compile_material_approval_rules(d)["status"],"NEEDS_INPUT")

    def test_empty_required_checks_rejected(self):
        d=brief(); d["policies"][0]["required_checks"]=[]
        with self.assertRaises(ValueError): MODULE.compile_material_approval_rules(d)

    def test_invalid_boolean_rejected(self):
        d=brief(); d["policies"][0]["rejection_requires_reason"]="yes"
        with self.assertRaises(ValueError): MODULE.compile_material_approval_rules(d)

    def test_approval_locks_rulebook(self):
        d=brief(decision={"status":"APPROVED","approved_by":"producer-01","approved_at":"2027-01-06T12:00:00Z"})
        self.assertEqual(MODULE.compile_material_approval_rules(d)["status"],"LOCKED")

    def test_incomplete_rulebook_cannot_be_locked(self):
        d=brief(policies=[],decision={"status":"APPROVED","approved_by":"producer-01","approved_at":"2027-01-06T12:00:00Z"})
        self.assertEqual(MODULE.compile_material_approval_rules(d)["status"],"NEEDS_INPUT")

    def test_order_independent_hash(self):
        d=brief(); first=MODULE.compile_material_approval_rules(d)
        d["policies"].reverse(); second=MODULE.compile_material_approval_rules(d)
        self.assertEqual(first["approval_rules_sha256"],second["approval_rules_sha256"])


if __name__=="__main__": unittest.main()
