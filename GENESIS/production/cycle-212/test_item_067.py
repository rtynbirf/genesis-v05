import unittest
from item_067_primary_concept import compile_dossier
C=("creative_strength","audience_fit","dramatic_potential","visual_potential","production_feasibility","distinctiveness","strategic_fit")
def sample():
    return {"project_id":"DEMO-067","work_title":"Concept selection","selection_round_id":"ROUND-1","facilitator_id":"PRODUCER","team_member_ids":["PRODUCER","WRITER"],"prepared_on":"2026-01-01",
      "candidates":[{"concept_id":"A","title":"Alpha","logline":"A story","owner_id":"WRITER"},{"concept_id":"B","title":"Beta","logline":"Another story","owner_id":"WRITER"}],
      "weights":{k:1 for k in C},
      "evaluations":[{"concept_id":cid,"ratings":{k:{"score":score,"rationale":"Synthetic human assessment","evidence_refs":["SYNTH-"+k]} for k in C}} for cid,score in (("A",5),("B",3))],
      "risks_and_constraints":["Synthetic risk: market assumptions untested"],
      "validation_checks":{"candidate_set_complete":"pass","evaluation_evidence_reviewed":"pass","weights_approved":"pass","risks_and_constraints_reviewed":"pass","selection_rationale_documented":"pass"},"decision":{}}
class PrimaryConcept067Tests(unittest.TestCase):
    def test_ready(self): self.assertEqual(compile_dossier(sample())["status"],"READY_FOR_REVIEW")
    def test_approved(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"PRODUCER","selected_concept_id":"A","decision_ref":"DEC-67"}
        self.assertEqual(compile_dossier(p)["status"],"APPROVED")
    def test_two_candidates_required(self):
        p=sample();p["candidates"]=p["candidates"][:1]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_unique_ids(self):
        p=sample();p["candidates"][1]["concept_id"]="A"
        self.assertTrue(compile_dossier(p)["errors"])
    def test_owner_member(self):
        p=sample();p["candidates"][0]["owner_id"]="OUT"
        self.assertTrue(compile_dossier(p)["errors"])
    def test_weights_complete(self):
        p=sample();del p["weights"]["audience_fit"]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_weights_positive(self):
        p=sample();p["weights"]={k:0 for k in C}
        self.assertTrue(compile_dossier(p)["errors"])
    def test_negative_weight(self):
        p=sample();p["weights"]["audience_fit"]=-1
        self.assertTrue(compile_dossier(p)["errors"])
    def test_evaluation_per_candidate(self):
        p=sample();p["evaluations"].pop()
        self.assertTrue(compile_dossier(p)["errors"])
    def test_duplicate_evaluation(self):
        p=sample();p["evaluations"].append(p["evaluations"][0])
        self.assertTrue(compile_dossier(p)["errors"])
    def test_unknown_candidate_evaluation(self):
        p=sample();p["evaluations"][0]["concept_id"]="X"
        self.assertTrue(compile_dossier(p)["errors"])
    def test_score_range(self):
        p=sample();p["evaluations"][0]["ratings"][C[0]]["score"]=6
        self.assertTrue(compile_dossier(p)["errors"])
    def test_score_integer(self):
        p=sample();p["evaluations"][0]["ratings"][C[0]]["score"]=2.5
        self.assertTrue(compile_dossier(p)["errors"])
    def test_rationale_required(self):
        p=sample();p["evaluations"][0]["ratings"][C[0]]["rationale"]=""
        self.assertTrue(compile_dossier(p)["errors"])
    def test_evidence_required(self):
        p=sample();p["evaluations"][0]["ratings"][C[0]]["evidence_refs"]=[]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_all_criteria_required(self):
        p=sample();del p["evaluations"][0]["ratings"][C[-1]]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_review_gate(self):
        p=sample();p["validation_checks"]["weights_approved"]="revise"
        self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
    def test_risks_required(self):
        p=sample();p["risks_and_constraints"]=[]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_approval_selected_id_must_match(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"PRODUCER","selected_concept_id":"B","decision_ref":"D"}
        self.assertNotEqual(compile_dossier(p)["status"],"APPROVED")
    def test_approval_member_required(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"OUT","selected_concept_id":"A","decision_ref":"D"}
        self.assertNotEqual(compile_dossier(p)["status"],"APPROVED")
    def test_average_weighted_score(self): self.assertEqual(compile_dossier(sample())["candidate_scores"]["A"],5.0)
    def test_tie_warning(self):
        p=sample();p["evaluations"][1]["ratings"]={k:{"score":5,"rationale":"Tie","evidence_refs":["E"]} for k in C}
        self.assertTrue(compile_dossier(p)["warnings"])
    def test_deterministic_hash(self): self.assertEqual(compile_dossier(sample())["selection_sha256"],compile_dossier(sample())["selection_sha256"])
    def test_hash_changes(self):
        p=sample();h=compile_dossier(p)["selection_sha256"];p["weights"]["audience_fit"]=2
        self.assertNotEqual(h,compile_dossier(p)["selection_sha256"])
if __name__=="__main__": unittest.main()
