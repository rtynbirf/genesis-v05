import importlib.util
import sys
import unittest
from pathlib import Path
MODULE_PATH=Path(__file__).with_name("item_028_quality_control.py")
SPEC=importlib.util.spec_from_file_location("item028",MODULE_PATH)
MODULE=importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name]=MODULE
SPEC.loader.exec_module(MODULE)


def brief(**overrides):
    data={"project_id":"GENESIS-PILOT-001","quality_system_reviewed":True,
      "team_member_ids":["qa-01","artist-01","producer-01"],
      "criteria":[{"criterion_id":"QC-001","domain":"visual","description":"No visible model defects",
        "verification_method":"Visual inspection","acceptance_condition":"No blocker or major defect",
        "severity":"major","owner_id":"qa-01","mandatory":True,"evidence_required":True,
        "evidence":["visual-standard:v1"]},
        {"criterion_id":"QC-002","domain":"technical","description":"Asset opens in target pipeline",
        "verification_method":"Open in supported DCC","acceptance_condition":"No import or load errors",
        "severity":"blocker","owner_id":"artist-01","mandatory":True,"evidence_required":True,
        "evidence":["pipeline-compatibility:v1"]}],
      "gates":[{"gate_id":"GATE-ASSET","name":"Asset quality gate","applies_to":"approved assets",
        "criterion_ids":["QC-001","QC-002"],"owner_id":"producer-01","min_passed":2,
        "failure_action":"BLOCK","evidence":["quality-plan:v1"]}],
      "assessments":[]}
    data.update(overrides)
    return data


def assessment(aid,cid,result,**extra):
    d={"assessment_id":aid,"gate_id":"GATE-ASSET","criterion_id":cid,"result":result,
       "reviewer_id":"qa-01","assessed_at":"2027-01-08T12:00:00Z",
       "evidence":["inspection:v1"] if result in {"PASS","FAIL"} else [],
       "notes":"Blocked by missing source" if result=="BLOCKED" else ""}
    d.update(extra); return d


class QualityControlTests(unittest.TestCase):
    def test_quality_plan_compiles_without_claiming_gate_pass(self):
        r=MODULE.compile_quality_system(brief())
        self.assertEqual(r["status"],"READY_FOR_APPROVAL")
        self.assertEqual(r["gates"][0]["execution_state"],"NOT_ASSESSED")

    def test_empty_criteria_blocks(self):
        self.assertEqual(MODULE.compile_quality_system(brief(criteria=[]))["status"],"NEEDS_INPUT")

    def test_empty_gates_blocks(self):
        self.assertEqual(MODULE.compile_quality_system(brief(gates=[]))["status"],"NEEDS_INPUT")

    def test_unreviewed_plan_blocks(self):
        self.assertEqual(MODULE.compile_quality_system(brief(quality_system_reviewed=False))["status"],"NEEDS_INPUT")

    def test_unknown_criterion_owner_rejected(self):
        d=brief(); d["criteria"][0]["owner_id"]="ghost"
        with self.assertRaises(ValueError): MODULE.compile_quality_system(d)

    def test_unknown_gate_owner_rejected(self):
        d=brief(); d["gates"][0]["owner_id"]="ghost"
        with self.assertRaises(ValueError): MODULE.compile_quality_system(d)

    def test_unknown_criterion_reference_rejected(self):
        d=brief(); d["gates"][0]["criterion_ids"]=["MISSING"]
        with self.assertRaises(ValueError): MODULE.compile_quality_system(d)

    def test_unassigned_criterion_blocks_plan(self):
        d=brief(); d["gates"][0]["criterion_ids"]=["QC-001"]; d["gates"][0]["min_passed"]=1
        r=MODULE.compile_quality_system(d)
        self.assertEqual(r["status"],"NEEDS_INPUT")

    def test_invalid_severity_rejected(self):
        d=brief(); d["criteria"][0]["severity"]="catastrophic"
        with self.assertRaises(ValueError): MODULE.compile_quality_system(d)

    def test_invalid_boolean_rejected(self):
        d=brief(); d["criteria"][0]["mandatory"]="yes"
        with self.assertRaises(ValueError): MODULE.compile_quality_system(d)

    def test_gate_minimum_out_of_range_rejected(self):
        d=brief(); d["gates"][0]["min_passed"]=3
        with self.assertRaises(ValueError): MODULE.compile_quality_system(d)

    def test_not_assessed_is_not_pass(self):
        r=MODULE.compile_quality_system(brief())
        self.assertEqual(r["gates"][0]["execution_state"],"NOT_ASSESSED")

    def test_gate_pass_requires_all_mandatory_pass(self):
        d=brief(assessments=[assessment("A1","QC-001","PASS"),assessment("A2","QC-002","PASS")])
        self.assertEqual(MODULE.compile_quality_system(d)["gates"][0]["execution_state"],"PASS")

    def test_failed_mandatory_criterion_fails_gate(self):
        d=brief(assessments=[assessment("A1","QC-001","PASS"),assessment("A2","QC-002","FAIL")])
        self.assertEqual(MODULE.compile_quality_system(d)["gates"][0]["execution_state"],"FAIL")

    def test_blocked_mandatory_criterion_blocks_gate(self):
        d=brief(assessments=[assessment("A1","QC-001","PASS"),assessment("A2","QC-002","BLOCKED")])
        self.assertEqual(MODULE.compile_quality_system(d)["gates"][0]["execution_state"],"BLOCKED")

    def test_missing_assessment_makes_gate_incomplete(self):
        d=brief(assessments=[assessment("A1","QC-001","PASS")])
        self.assertEqual(MODULE.compile_quality_system(d)["gates"][0]["execution_state"],"INCOMPLETE")

    def test_pass_requires_evidence_when_configured(self):
        d=brief(assessments=[assessment("A1","QC-001","PASS",evidence=[]),assessment("A2","QC-002","PASS")])
        self.assertEqual(MODULE.compile_quality_system(d)["status"],"NEEDS_INPUT")

    def test_blocked_requires_notes(self):
        d=brief(assessments=[assessment("A1","QC-001","BLOCKED",notes=""),assessment("A2","QC-002","PASS")])
        self.assertEqual(MODULE.compile_quality_system(d)["status"],"NEEDS_INPUT")

    def test_duplicate_assessment_for_gate_criterion_rejected(self):
        d=brief(assessments=[assessment("A1","QC-001","PASS"),assessment("A2","QC-001","PASS")])
        with self.assertRaises(ValueError): MODULE.compile_quality_system(d)

    def test_invalid_reviewer_rejected(self):
        d=brief(assessments=[assessment("A1","QC-001","PASS",reviewer_id="ghost")])
        with self.assertRaises(ValueError): MODULE.compile_quality_system(d)

    def test_approval_locks_quality_plan(self):
        d=brief(decision={"status":"APPROVED","approved_by":"producer-01","approved_at":"2027-01-09T12:00:00Z"})
        self.assertEqual(MODULE.compile_quality_system(d)["status"],"LOCKED")

    def test_hash_is_deterministic_for_assessment_order(self):
        a1=assessment("A1","QC-001","PASS"); a2=assessment("A2","QC-002","PASS")
        d=brief(assessments=[a1,a2]); first=MODULE.compile_quality_system(d)
        d["assessments"].reverse(); second=MODULE.compile_quality_system(d)
        self.assertEqual(first["quality_system_sha256"],second["quality_system_sha256"])


if __name__=="__main__": unittest.main()
