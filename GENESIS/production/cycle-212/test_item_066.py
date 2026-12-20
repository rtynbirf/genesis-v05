import unittest
from item_066_franchise_potential import compile_dossier

CRITERIA=("world_expansion","character_longevity","story_engine_repeatability","thematic_sustainability","format_flexibility","audience_promise_clarity","creative_distinctiveness")
def sample():
    return {"project_id":"DEMO-066","work_title":"Franchise potential demo","concept_id":"CONCEPT-060","expansion_intent":"yes","facilitator_id":"PRODUCER","team_member_ids":["PRODUCER","WRITER"],"prepared_on":"2026-01-01",
      "standalone_story":{"central_resolution":"The city reconciles with its past","emotional_payoff":"Hero accepts responsibility","closure_evidence_ref":"ENDING-01"},
      "expansion_paths":[{"path_id":"PATH-01","format":"sequel","premise":"A new generation explores the archive","new_value":"New moral dilemma","continuity_link":"The archive remains public","creative_owner_id":"WRITER","feasibility_evidence_ref":"FEAS-01"},{"path_id":"PATH-02","format":"series","premise":"Stories from neighboring districts","new_value":"Wider world perspectives","continuity_link":"Shared city history","creative_owner_id":"WRITER","feasibility_evidence_ref":"FEAS-02"}],
      "franchise_assets":[{"asset_id":"WORLD-01","asset_type":"world","description":"Layered floating city","ownership_status":"to_be_confirmed","evidence_ref":"IP-01"}],
      "ratings":{k:{"score":4,"rationale":f"Human assessment: {k}","evidence_refs":[f"E-{k}"]} for k in CRITERIA},
      "assumptions_and_risks":["Audience demand is untested","Rights status requires legal confirmation"],
      "validation_checks":{"core_story_stands_alone":"pass","expansion_paths_documented":"pass","character_and_world_bible_reviewed":"pass","rights_and_ownership_checked":"pass","production_and_market_assumptions_reviewed":"pass"},"decision":{}}

class FranchisePotential066Tests(unittest.TestCase):
    def test_ready(self): self.assertEqual(compile_dossier(sample())["status"],"READY_FOR_REVIEW")
    def test_approved(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"PRODUCER","decision_ref":"DEC-66"}
        self.assertEqual(compile_dossier(p)["status"],"APPROVED")
    def test_no_expansion_is_not_applicable(self):
        p=sample();p["expansion_intent"]="no";p["expansion_paths"]=[]
        self.assertEqual(compile_dossier(p)["status"],"NOT_APPLICABLE")
    def test_standalone_closure_required(self):
        p=sample();p["standalone_story"]["closure_evidence_ref"]=""
        self.assertTrue(compile_dossier(p)["errors"])
    def test_expansion_path_required(self):
        p=sample();p["expansion_paths"]=[]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_path_fields_required(self):
        p=sample();del p["expansion_paths"][0]["new_value"]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_path_format_enum(self):
        p=sample();p["expansion_paths"][0]["format"]="unspecified"
        self.assertTrue(compile_dossier(p)["errors"])
    def test_unique_path_ids(self):
        p=sample();p["expansion_paths"][1]["path_id"]="PATH-01"
        self.assertTrue(compile_dossier(p)["errors"])
    def test_owner_must_be_team_member(self):
        p=sample();p["expansion_paths"][0]["creative_owner_id"]="OUT"
        self.assertTrue(compile_dossier(p)["errors"])
    def test_assets_required(self):
        p=sample();p["franchise_assets"]=[]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_asset_ownership_evidence(self):
        p=sample();p["franchise_assets"][0]["evidence_ref"]=""
        self.assertTrue(compile_dossier(p)["errors"])
    def test_score_range(self):
        p=sample();p["ratings"]["world_expansion"]["score"]=0
        self.assertTrue(compile_dossier(p)["errors"])
    def test_score_integer(self):
        p=sample();p["ratings"]["world_expansion"]["score"]=2.5
        self.assertTrue(compile_dossier(p)["errors"])
    def test_rationale_required(self):
        p=sample();p["ratings"]["world_expansion"]["rationale"]=""
        self.assertTrue(compile_dossier(p)["errors"])
    def test_evidence_required(self):
        p=sample();p["ratings"]["world_expansion"]["evidence_refs"]=[]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_all_criteria_required(self):
        p=sample();del p["ratings"]["creative_distinctiveness"]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_risks_required(self):
        p=sample();p["assumptions_and_risks"]=[]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_review_gate(self):
        p=sample();p["validation_checks"]["rights_and_ownership_checked"]="not_assessed"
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
    def test_standalone_duplication_warning(self):
        p=sample();p["expansion_paths"][0]["premise"]=p["standalone_story"]["central_resolution"]
        self.assertTrue(compile_dossier(p)["warnings"])
    def test_deterministic_hash(self): self.assertEqual(compile_dossier(sample())["franchise_potential_sha256"],compile_dossier(sample())["franchise_potential_sha256"])
    def test_hash_changes(self):
        p=sample();h=compile_dossier(p)["franchise_potential_sha256"];p["ratings"]["world_expansion"]["score"]=2
        self.assertNotEqual(h,compile_dossier(p)["franchise_potential_sha256"])

if __name__=="__main__": unittest.main()
