import unittest
from item_065_animation_scenes import compile_dossier

CRITERIA=("motion_readability","acting_and_performance","staging_and_screen_direction","timing_and_rhythm","emotional_expression","technical_feasibility","sequence_continuity")
def sample():
    return {"project_id":"DEMO-065","work_title":"Animation scene feasibility","concept_id":"CONCEPT-060","sequence_id":"SEQ-01","animation_format":"2D character animation","facilitator_id":"PRODUCER","team_member_ids":["PRODUCER","ANIMATION_DIRECTOR"],"prepared_on":"2026-01-01",
      "scenes":[{"scene_id":"SC-01","dramatic_intent":"Reveal the hero's doubt","animated_action":"A hesitant reach becomes a decisive gesture","character_performance":"Weight shift and eye-line change","staging":"Silhouette held against negative space","timing_plan":"Hold, hesitation, acceleration","transition_in":"Cut from wide shot","transition_out":"Match action to close-up","animation_method":"Hand-drawn character animation","production_estimate_ref":"EST-01","reference_refs":["BOARD-01"],"technical_risks":[]}],
      "production_constraints":["Limited animation team capacity","Fixed sequence runtime"],
      "ratings":{k:{"score":4,"rationale":f"Human review: {k}","evidence_refs":[f"E-{k}"]} for k in CRITERIA},
      "validation_checks":{"scene_intent_reviewed":"pass","motion_and_staging_reviewed":"pass","animation_method_selected":"pass","technical_risks_assessed":"pass","animatic_or_motion_test_reviewed":"pass"},"decision":{}}

class AnimationScenes065Tests(unittest.TestCase):
    def test_ready(self): self.assertEqual(compile_dossier(sample())["status"],"READY_FOR_REVIEW")
    def test_approved(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"PRODUCER","decision_ref":"DEC-65"}
        self.assertEqual(compile_dossier(p)["status"],"APPROVED")
    def test_scene_required_field(self):
        p=sample();del p["scenes"][0]["animated_action"]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_unique_scene_ids(self):
        p=sample();p["scenes"].append(dict(p["scenes"][0]))
        self.assertTrue(compile_dossier(p)["errors"])
    def test_references_required(self):
        p=sample();p["scenes"][0]["reference_refs"]=[]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_estimate_required(self):
        p=sample();p["scenes"][0]["production_estimate_ref"]=""
        self.assertTrue(compile_dossier(p)["errors"])
    def test_risks_list(self):
        p=sample();p["scenes"][0]["technical_risks"]="risk"
        self.assertTrue(compile_dossier(p)["errors"])
    def test_constraints_required(self):
        p=sample();p["production_constraints"]=[]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_score_range(self):
        p=sample();p["ratings"]["motion_readability"]["score"]=0
        self.assertTrue(compile_dossier(p)["errors"])
    def test_score_integer(self):
        p=sample();p["ratings"]["motion_readability"]["score"]=2.5
        self.assertTrue(compile_dossier(p)["errors"])
    def test_rationale_required(self):
        p=sample();p["ratings"]["motion_readability"]["rationale"]=""
        self.assertTrue(compile_dossier(p)["errors"])
    def test_evidence_required(self):
        p=sample();p["ratings"]["motion_readability"]["evidence_refs"]=[]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_all_criteria_required(self):
        p=sample();del p["ratings"]["sequence_continuity"]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_not_assessed_blocks_review(self):
        p=sample();p["validation_checks"]["animatic_or_motion_test_reviewed"]="not_assessed"
        self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
    def test_revise_blocks_review(self):
        p=sample();p["validation_checks"]["technical_risks_assessed"]="revise"
        self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
    def test_approval_member_required(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"OUT","decision_ref":"D"}
        self.assertNotEqual(compile_dossier(p)["status"],"APPROVED")
    def test_approval_reference_required(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"PRODUCER","decision_ref":""}
        self.assertNotEqual(compile_dossier(p)["status"],"APPROVED")
    def test_average_score(self): self.assertEqual(compile_dossier(sample())["average_score"],4.0)
    def test_low_score_warning(self):
        p=sample()
        for row in p["ratings"].values(): row["score"]=1
        self.assertTrue(compile_dossier(p)["warnings"])
    def test_deterministic_hash(self): self.assertEqual(compile_dossier(sample())["animation_scenes_sha256"],compile_dossier(sample())["animation_scenes_sha256"])
    def test_hash_changes(self):
        p=sample();h=compile_dossier(p)["animation_scenes_sha256"];p["ratings"]["motion_readability"]["score"]=2
        self.assertNotEqual(h,compile_dossier(p)["animation_scenes_sha256"])

if __name__=="__main__": unittest.main()
