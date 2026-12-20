import unittest
from item_069_concept_approval import approve_concept, REQUIRED_GATES, REQUIRED_REVIEWS

def sample():
    members=["PRODUCER","CREATIVE","PRODUCTION","LEGAL","FINANCE"]
    return {"project_id":"DEMO-069","concept_id":"CONCEPT-01","concept_package_ref":"PKG-01","package_version":"1.0.0","approval_round_id":"ROUND-01","prepared_on":"2026-01-01","chair_id":"PRODUCER","approver_ids":members,
      "reviews":{role:{"reviewer_id":members[i+1],"status":"approved","decision_ref":"SYNTH-"+role} for i,role in enumerate(REQUIRED_REVIEWS)},
      "gates":{k:"pass" for k in REQUIRED_GATES},"decision":{"outcome":"approve","decided_by":"PRODUCER","decision_ref":"SYNTH-DECISION","conditions":[]}}
class ConceptApproval069Tests(unittest.TestCase):
    def test_approved(self): self.assertEqual(approve_concept(sample())["status"],"APPROVED")
    def test_missing_review(self):
        p=sample();del p["reviews"]["legal"];self.assertTrue(approve_concept(p)["errors"])
    def test_reviewer_must_be_member(self):
        p=sample();p["reviews"]["creative"]["reviewer_id"]="OUT";self.assertTrue(approve_concept(p)["errors"])
    def test_invalid_review_status(self):
        p=sample();p["reviews"]["finance"]["status"]="maybe";self.assertTrue(approve_concept(p)["errors"])
    def test_waiver_required(self):
        p=sample();p["reviews"]["legal"]={"reviewer_id":"LEGAL","status":"not_required","decision_ref":"D"};self.assertTrue(approve_concept(p)["errors"])
    def test_waiver_with_reference(self):
        p=sample();p["reviews"]["legal"]={"reviewer_id":"LEGAL","status":"not_required","decision_ref":"D","waiver_ref":"W"};self.assertEqual(approve_concept(p)["status"],"APPROVED")
    def test_gate_blocks_approval(self):
        p=sample();p["gates"]["rights_status_documented"]="not_assessed";self.assertEqual(approve_concept(p)["status"],"IN_DEVELOPMENT")
    def test_gate_enum(self):
        p=sample();p["gates"]["concept_package_complete"]="yes";self.assertTrue(approve_concept(p)["errors"])
    def test_revision_outcome(self):
        p=sample();p["decision"]["outcome"]="revise";self.assertEqual(approve_concept(p)["status"],"REVISION_REQUIRED")
    def test_reject_outcome(self):
        p=sample();p["decision"]["outcome"]="reject";self.assertEqual(approve_concept(p)["status"],"REJECTED")
    def test_conditional_requires_conditions(self):
        p=sample();p["decision"]["outcome"]="conditional_approve";self.assertTrue(approve_concept(p)["errors"])
    def test_conditional_approval(self):
        p=sample();p["decision"]["outcome"]="conditional_approve";p["decision"]["conditions"]=["Confirm final cast"];self.assertEqual(approve_concept(p)["status"],"CONDITIONALLY_APPROVED")
    def test_decider_member(self):
        p=sample();p["decision"]["decided_by"]="OUT";self.assertTrue(approve_concept(p)["errors"])
    def test_decision_reference_required(self):
        p=sample();p["decision"]["decision_ref"]="";self.assertTrue(approve_concept(p)["errors"])
    def test_chair_member(self):
        p=sample();p["chair_id"]="OUT";self.assertTrue(approve_concept(p)["errors"])
    def test_unique_approvers(self):
        p=sample();p["approver_ids"].append("LEGAL");self.assertTrue(approve_concept(p)["errors"])
    def test_revision_review_not_approved(self):
        p=sample();p["reviews"]["creative"]["status"]="revise";self.assertEqual(approve_concept(p)["status"],"IN_DEVELOPMENT")
    def test_all_required_gates(self):
        p=sample();del p["gates"]["budget_and_schedule_basis_documented"];self.assertTrue(approve_concept(p)["errors"])
    def test_conditions_type(self):
        p=sample();p["decision"]["conditions"]="not a list";self.assertTrue(approve_concept(p)["errors"])
    def test_deterministic_hash(self):self.assertEqual(approve_concept(sample())["approval_sha256"],approve_concept(sample())["approval_sha256"])
    def test_hash_changes(self):
        p=sample();h=approve_concept(p)["approval_sha256"];p["decision"]["decision_ref"]="OTHER";self.assertNotEqual(h,approve_concept(p)["approval_sha256"])
if __name__=="__main__":unittest.main()
