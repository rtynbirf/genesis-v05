import unittest
from item_062_audience_fit import compile_dossier

def sample():
    criteria=("needs_alignment","interest_and_appeal","age_suitability","cultural_accessibility","representation_and_inclusion","format_and_channel_fit")
    return {"project_id":"DEMO-062","work_title":"Audience fit test","concept_id":"CONCEPT-060",
      "audience_profile_id":"AUD-PROFILE-01","primary_segment":"Family co-viewers",
      "facilitator_id":"PRODUCER","team_member_ids":["PRODUCER","RESEARCHER"],"prepared_on":"2026-01-01",
      "audience_profile":{"needs":["shared experience"],"interests":["adventure"],"age_range":["8-12"],"viewing_context":["family viewing"],"accessibility_needs":["clear dialogue and captions"]},
      "secondary_segments":["animation enthusiasts"],
      "assessments":[{"segment_id":"PRIMARY","scores":{k:4 for k in criteria},
        "evidence_refs":{k:[f"E-{k}"] for k in criteria},"risks":["Avoid confusing plot exposition"],"recommendations":["Test an animatic"]}],
      "validation_checks":{"audience_profile_validated":"pass","evidence_reviewed":"pass","risks_assessed":"pass","recommendations_agreed":"pass"},
      "decision":{}}

class AudienceFit062Tests(unittest.TestCase):
    def test_ready(self): self.assertEqual(compile_dossier(sample())["status"],"READY_FOR_REVIEW")
    def test_approved(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"PRODUCER","decision_ref":"DEC-62"}
        self.assertEqual(compile_dossier(p)["status"],"APPROVED")
    def test_missing_profile_field(self):
        p=sample();del p["audience_profile"]["needs"]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_empty_profile_list(self):
        p=sample();p["audience_profile"]["interests"]=[]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_score_range(self):
        p=sample();p["assessments"][0]["scores"]["age_suitability"]=0
        self.assertTrue(compile_dossier(p)["errors"])
    def test_score_must_be_integer(self):
        p=sample();p["assessments"][0]["scores"]["age_suitability"]=3.5
        self.assertTrue(compile_dossier(p)["errors"])
    def test_evidence_required(self):
        p=sample();p["assessments"][0]["evidence_refs"]["needs_alignment"]=[]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_all_criteria_required(self):
        p=sample();del p["assessments"][0]["scores"]["interest_and_appeal"]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_unique_segment_ids(self):
        p=sample();p["assessments"].append(dict(p["assessments"][0]))
        self.assertTrue(compile_dossier(p)["errors"])
    def test_risks_must_be_list(self):
        p=sample();p["assessments"][0]["risks"]="risk"
        self.assertTrue(compile_dossier(p)["errors"])
    def test_recommendations_must_be_list(self):
        p=sample();p["assessments"][0]["recommendations"]="test"
        self.assertTrue(compile_dossier(p)["errors"])
    def test_secondary_segment_warning(self):
        p=sample();p["secondary_segments"]=[]
        self.assertTrue(compile_dossier(p)["warnings"])
    def test_not_assessed_blocks_review(self):
        p=sample();p["validation_checks"]["evidence_reviewed"]="not_assessed"
        self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
    def test_revise_blocks_review(self):
        p=sample();p["validation_checks"]["risks_assessed"]="revise"
        self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
    def test_approval_needs_team_member(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"OUT","decision_ref":"D"}
        self.assertNotEqual(compile_dossier(p)["status"],"APPROVED")
    def test_approval_needs_reference(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"PRODUCER","decision_ref":""}
        self.assertNotEqual(compile_dossier(p)["status"],"APPROVED")
    def test_average_score(self): self.assertEqual(compile_dossier(sample())["assessments"][0]["average_score"],4.0)
    def test_deterministic_hash(self): self.assertEqual(compile_dossier(sample())["audience_fit_sha256"],compile_dossier(sample())["audience_fit_sha256"])
    def test_hash_changes(self):
        p=sample();h=compile_dossier(p)["audience_fit_sha256"];p["assessments"][0]["scores"]["age_suitability"]=2
        self.assertNotEqual(h,compile_dossier(p)["audience_fit_sha256"])

if __name__=="__main__": unittest.main()
