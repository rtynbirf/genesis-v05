import unittest
from item_064_visual_potential import compile_dossier

CRITERIA=("visual_identity","style_coherence","visual_storytelling","character_environment_design","color_and_composition","recognizability","animation_realizability")
def sample():
    return {"project_id":"DEMO-064","work_title":"Visual potential demo","concept_id":"CONCEPT-060","visual_direction_id":"VD-01","format":"2D animation","facilitator_id":"PRODUCER","team_member_ids":["PRODUCER","ART_DIRECTOR"],"prepared_on":"2026-01-01",
      "visual_direction":{"style_description":"Graphic shapes and expressive silhouettes","visual_world":"Layered floating city","palette_direction":"Warm/cool contrast","composition_principles":"Clear focal hierarchy","reference_summary":"Synthetic reference board summary"},
      "design_targets":[{"target_id":"CHAR-01","target_type":"character","visual_description":"Distinct silhouette","design_evidence_ref":"DESIGN-01"}],
      "visual_scenes":[{"scene_id":"SC-01","dramatic_purpose":"Reveal isolation","visual_action":"Character framed against vast architecture","audience_read":"Scale communicates loneliness","visual_evidence_ref":"SCENE-01"}],
      "production_constraints":["Small art team","Limited frame-by-frame budget"],
      "ratings":{k:{"score":4,"rationale":f"Human assessment: {k}","evidence_refs":[f"E-{k}"]} for k in CRITERIA},
      "validation_checks":{"visual_references_reviewed":"pass","style_direction_defined":"pass","design_language_reviewed":"pass","production_constraints_assessed":"pass","visual_risks_reviewed":"pass"},"decision":{}}

class VisualPotential064Tests(unittest.TestCase):
    def test_ready(self): self.assertEqual(compile_dossier(sample())["status"],"READY_FOR_REVIEW")
    def test_approved(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"PRODUCER","decision_ref":"DEC-64"}
        self.assertEqual(compile_dossier(p)["status"],"APPROVED")
    def test_missing_direction_field(self):
        p=sample();del p["visual_direction"]["palette_direction"]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_design_target_required(self):
        p=sample();p["design_targets"]=[]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_design_target_evidence(self):
        p=sample();p["design_targets"][0]["design_evidence_ref"]=""
        self.assertTrue(compile_dossier(p)["errors"])
    def test_duplicate_target_ids(self):
        p=sample();p["design_targets"].append(dict(p["design_targets"][0]))
        self.assertTrue(compile_dossier(p)["errors"])
    def test_scene_required(self):
        p=sample();p["visual_scenes"]=[]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_scene_audience_read_required(self):
        p=sample();p["visual_scenes"][0]["audience_read"]=""
        self.assertTrue(compile_dossier(p)["errors"])
    def test_duplicate_scene_ids(self):
        p=sample();p["visual_scenes"].append(dict(p["visual_scenes"][0]))
        self.assertTrue(compile_dossier(p)["errors"])
    def test_score_range(self):
        p=sample();p["ratings"]["visual_identity"]["score"]=0
        self.assertTrue(compile_dossier(p)["errors"])
    def test_score_integer(self):
        p=sample();p["ratings"]["visual_identity"]["score"]=2.5
        self.assertTrue(compile_dossier(p)["errors"])
    def test_rationale_required(self):
        p=sample();p["ratings"]["visual_identity"]["rationale"]=""
        self.assertTrue(compile_dossier(p)["errors"])
    def test_evidence_required(self):
        p=sample();p["ratings"]["visual_identity"]["evidence_refs"]=[]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_all_criteria_required(self):
        p=sample();del p["ratings"]["recognizability"]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_constraints_required(self):
        p=sample();p["production_constraints"]=[]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_not_assessed_blocks_review(self):
        p=sample();p["validation_checks"]["visual_risks_reviewed"]="not_assessed"
        self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
    def test_revise_blocks_review(self):
        p=sample();p["validation_checks"]["design_language_reviewed"]="revise"
        self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
    def test_approval_requires_member(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"OUT","decision_ref":"D"}
        self.assertNotEqual(compile_dossier(p)["status"],"APPROVED")
    def test_approval_requires_reference(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"PRODUCER","decision_ref":""}
        self.assertNotEqual(compile_dossier(p)["status"],"APPROVED")
    def test_average_score(self): self.assertEqual(compile_dossier(sample())["average_score"],4.0)
    def test_low_score_warning(self):
        p=sample()
        for row in p["ratings"].values(): row["score"]=1
        self.assertTrue(compile_dossier(p)["warnings"])
    def test_deterministic_hash(self): self.assertEqual(compile_dossier(sample())["visual_potential_sha256"],compile_dossier(sample())["visual_potential_sha256"])
    def test_hash_changes(self):
        p=sample();h=compile_dossier(p)["visual_potential_sha256"];p["ratings"]["visual_identity"]["score"]=2
        self.assertNotEqual(h,compile_dossier(p)["visual_potential_sha256"])

if __name__=="__main__": unittest.main()
