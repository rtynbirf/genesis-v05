import unittest
from item_058_logline import compile_dossier

def sample():
    return {
      "project_id":"DEMO-058","work_title":"The Lantern Keeper",
      "genre":"Animated family adventure","intended_audience":"Family audience",
      "concept_id":"CONCEPT-053","central_idea_id":"CI-052","theme_id":"THEME-054",
      "conflict_id":"CONFLICT-056","differentiator_id":"DIFF-057",
      "facilitator_id":"WRITER","team_member_ids":["WRITER","PRODUCER"],
      "prepared_on":"2026-01-01","protagonist":"A young lighthouse apprentice",
      "protagonist_goal":"Unite the village to restore its guiding beacon",
      "inciting_situation":"A dense fog threatens the coast as the beacon fails",
      "opposing_force":"Neighbourly distrust and worsening weather",
      "stakes":"The isolated village may lose its only safe route home",
      "distinctive_hook":"The villagers turn their homes into a coordinated living beacon",
      "logline":"When a failing beacon leaves her coastal village lost in deadly fog, a young apprentice must unite feuding neighbours to create a living network of lights before the community is cut off.",
      "word_limit":40,"source_artifact_ids":["CONCEPT-053","CONFLICT-056","DIFF-057"],
      "alternate_loglines":["A young apprentice turns a divided village into a living lighthouse."],
      "validation_checks":{"protagonist_agency":"pass","goal_clarity":"pass","conflict_clarity":"pass","stakes_clarity":"pass","distinctiveness":"pass","genre_and_audience_fit":"pass","brevity_and_cohesion":"pass"},
      "decision":{}
    }

class Logline058Tests(unittest.TestCase):
    def test_ready(self): self.assertEqual(compile_dossier(sample())["status"],"READY_FOR_REVIEW")
    def test_approved(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"WRITER","decision_ref":"DEC-58"}
        self.assertEqual(compile_dossier(p)["status"],"APPROVED")
    def test_approval_member_required(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"OUT","decision_ref":"D"}
        self.assertNotEqual(compile_dossier(p)["status"],"APPROVED")
    def test_approval_reference_required(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"WRITER","decision_ref":""}
        self.assertNotEqual(compile_dossier(p)["status"],"APPROVED")
    def test_missing_logline(self):
        p=sample();p["logline"]=""
        self.assertTrue(compile_dossier(p)["errors"])
    def test_missing_protagonist_goal(self):
        p=sample();p["protagonist_goal"]=""
        self.assertTrue(compile_dossier(p)["errors"])
    def test_missing_hook(self):
        p=sample();p["distinctive_hook"]=""
        self.assertTrue(compile_dossier(p)["errors"])
    def test_word_limit_exceeded_blocks_review(self):
        p=sample();p["word_limit"]=10
        self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
    def test_invalid_word_limit(self):
        p=sample();p["word_limit"]=5
        self.assertTrue(compile_dossier(p)["errors"])
    def test_missing_sources_warns(self):
        p=sample();p["source_artifact_ids"]=[]
        self.assertTrue(compile_dossier(p)["warnings"])
    def test_bad_alternate_variant(self):
        p=sample();p["alternate_loglines"]=[None]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_revise_blocks_review(self):
        p=sample();p["validation_checks"]["distinctiveness"]="revise"
        self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
    def test_not_assessed_blocks_review(self):
        p=sample();p["validation_checks"]["stakes_clarity"]="not_assessed"
        self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
    def test_missing_criterion(self):
        p=sample();del p["validation_checks"]["goal_clarity"]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_facilitator_membership(self):
        p=sample();p["facilitator_id"]="OUT"
        self.assertTrue(compile_dossier(p)["errors"])
    def test_deterministic_hash(self):
        self.assertEqual(compile_dossier(sample())["logline_sha256"],compile_dossier(sample())["logline_sha256"])
    def test_hash_changes(self):
        p=sample();h=compile_dossier(p)["logline_sha256"];p["logline"]="A changed premise."
        self.assertNotEqual(h,compile_dossier(p)["logline_sha256"])

if __name__ == "__main__": unittest.main()
