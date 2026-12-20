import unittest
from item_061_concept_scoring import compile_dossier

def sample():
    ids=["V1","V2","V3"]
    ratings={}
    for i,v in enumerate(ids):
        ratings[v]={"originality":5-i,"expressiveness":4+i%2,"feasibility":3+i,
                    "audience_potential":4-i%2,
                    "evidence_refs":{k:[f"{v}-{k}-REF"] for k in
                    ("originality","expressiveness","feasibility","audience_potential")}}
    return {"project_id":"DEMO-061","work_title":"Concept comparison","concept_variants_id":"VARIANTS-060",
      "facilitator_id":"PRODUCER","team_member_ids":["PRODUCER","WRITER"],"prepared_on":"2026-01-01",
      "variant_ids":ids,"weights":{"originality":0.25,"expressiveness":0.25,"feasibility":0.25,"audience_potential":0.25},
      "ratings":ratings,"decision":{"validation_checks":{"scoring_method_approved":"pass","evidence_reviewed":"pass","weights_approved":"pass","ranking_discussed":"pass"}}}

class ConceptScoring061Tests(unittest.TestCase):
    def test_ready(self): self.assertEqual(compile_dossier(sample())["status"],"READY_FOR_REVIEW")
    def test_approved(self):
        p=sample();p["decision"].update({"selected_variant_id":"V2","approved":True,"approved_by":"PRODUCER","decision_ref":"DEC-61"})
        self.assertEqual(compile_dossier(p)["status"],"APPROVED")
    def test_minimum_variants(self):
        p=sample();p["variant_ids"]=p["variant_ids"][:2]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_duplicate_variants(self):
        p=sample();p["variant_ids"]=["V1","V1","V3"]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_weights_sum(self):
        p=sample();p["weights"]["originality"]=0.5
        self.assertTrue(compile_dossier(p)["errors"])
    def test_negative_weight(self):
        p=sample();p["weights"]["originality"]=-0.1
        self.assertTrue(compile_dossier(p)["errors"])
    def test_missing_weight(self):
        p=sample();del p["weights"]["feasibility"]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_rating_range(self):
        p=sample();p["ratings"]["V1"]["originality"]=6
        self.assertTrue(compile_dossier(p)["errors"])
    def test_rating_integer(self):
        p=sample();p["ratings"]["V1"]["originality"]=3.5
        self.assertTrue(compile_dossier(p)["errors"])
    def test_evidence_required(self):
        p=sample();p["ratings"]["V1"]["evidence_refs"]["originality"]=[]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_all_criteria_required(self):
        p=sample();del p["ratings"]["V1"]["expressiveness"]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_unknown_selected_variant(self):
        p=sample();p["decision"]["selected_variant_id"]="V99"
        self.assertTrue(compile_dossier(p)["errors"])
    def test_human_approval_member(self):
        p=sample();p["decision"].update({"selected_variant_id":"V1","approved":True,"approved_by":"OUT","decision_ref":"D"})
        self.assertNotEqual(compile_dossier(p)["status"],"APPROVED")
    def test_decision_reference_required(self):
        p=sample();p["decision"].update({"selected_variant_id":"V1","approved":True,"approved_by":"PRODUCER","decision_ref":""})
        self.assertNotEqual(compile_dossier(p)["status"],"APPROVED")
    def test_not_assessed_blocks_review(self):
        p=sample();p["decision"]["validation_checks"]["evidence_reviewed"]="not_assessed"
        self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
    def test_revise_blocks_review(self):
        p=sample();p["decision"]["validation_checks"]["ranking_discussed"]="revise"
        self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
    def test_no_selection_warns(self): self.assertTrue(compile_dossier(sample())["warnings"])
    def test_weighted_score(self):
        out=compile_dossier(sample())
        self.assertEqual(out["variant_results"][0]["weighted_score"],4.0)
    def test_deterministic_hash(self):
        self.assertEqual(compile_dossier(sample())["evaluation_sha256"],compile_dossier(sample())["evaluation_sha256"])
    def test_hash_changes(self):
        p=sample();h=compile_dossier(p)["evaluation_sha256"];p["ratings"]["V1"]["originality"]=2
        self.assertNotEqual(h,compile_dossier(p)["evaluation_sha256"])

if __name__=="__main__": unittest.main()
