import unittest
from item_060_concept_variants import compile_dossier

def sample():
    variants=[]
    for i,(p,c,e) in enumerate([
      ("A child maps forgotten tunnels","A town hides its history","Decode maps"),
      ("A retired pilot trains birds","A storm disrupts migration","Guide a flock"),
      ("Two siblings build a floating market","A river community faces displacement","Negotiate alliances")],1):
        variants.append({"variant_id":f"V{i}","title":f"Variant {i}","premise":p,"protagonist":"Distinct lead",
          "goal":"Achieve a clear goal","central_conflict":c,"world":f"World {i}","dramatic_engine":e,
          "visual_identity":f"Visual system {i}","audience_promise":f"Audience appeal {i}",
          "production_feasibility":"medium","dimension_notes":{"premise":p},"evidence_refs":[f"REF-{i}"]})
    return {"project_id":"DEMO-060","work_title":"Concept exploration","concept_brief_id":"CB-059",
      "central_idea_id":"CI-052","genre":"Adventure","intended_audience":"Family",
      "facilitator_id":"PRODUCER","team_member_ids":["PRODUCER","WRITER"],"prepared_on":"2026-01-01",
      "variants":variants,"comparison_matrix":{k:{f"V{i}":f"{k} notes {i}" for i in range(1,4)} for k in
      ("variant_distinctness","concept_alignment","dramatic_potential","audience_fit","production_feasibility","differentiator_clarity","research_support")},
      "source_artifact_ids":["CB-059"],"decision":{"validation_checks":{k:"pass" for k in
      ("variant_distinctness","concept_alignment","dramatic_potential","audience_fit","production_feasibility","differentiator_clarity","research_support")}}}

class ConceptVariants060Tests(unittest.TestCase):
    def test_ready(self): self.assertEqual(compile_dossier(sample())["status"],"READY_FOR_REVIEW")
    def test_approved(self):
        p=sample();p["decision"].update({"selected_variant_id":"V2","approved":True,"approved_by":"PRODUCER","decision_ref":"DEC-60"})
        self.assertEqual(compile_dossier(p)["status"],"APPROVED")
    def test_minimum_three(self):
        p=sample();p["variants"]=p["variants"][:2]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_unique_ids(self):
        p=sample();p["variants"][1]["variant_id"]="V1"
        self.assertTrue(compile_dossier(p)["errors"])
    def test_missing_premise(self):
        p=sample();p["variants"][0]["premise"]=""
        self.assertTrue(compile_dossier(p)["errors"])
    def test_missing_engine(self):
        p=sample();p["variants"][0]["dramatic_engine"]=""
        self.assertTrue(compile_dossier(p)["errors"])
    def test_bad_feasibility(self):
        p=sample();p["variants"][0]["production_feasibility"]="maybe"
        self.assertTrue(compile_dossier(p)["errors"])
    def test_bad_comparison_matrix(self):
        p=sample();del p["comparison_matrix"]["audience_fit"]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_unknown_selected_variant(self):
        p=sample();p["decision"]["selected_variant_id"]="V99"
        self.assertTrue(compile_dossier(p)["errors"])
    def test_approval_needs_selection(self):
        p=sample();p["decision"].update({"approved":True,"approved_by":"PRODUCER","decision_ref":"D"})
        self.assertNotEqual(compile_dossier(p)["status"],"APPROVED")
    def test_approval_needs_member(self):
        p=sample();p["decision"].update({"selected_variant_id":"V1","approved":True,"approved_by":"OUT","decision_ref":"D"})
        self.assertNotEqual(compile_dossier(p)["status"],"APPROVED")
    def test_approval_needs_reference(self):
        p=sample();p["decision"].update({"selected_variant_id":"V1","approved":True,"approved_by":"PRODUCER","decision_ref":""})
        self.assertNotEqual(compile_dossier(p)["status"],"APPROVED")
    def test_not_assessed_blocks_review(self):
        p=sample();p["decision"]["validation_checks"]["research_support"]="not_assessed"
        self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
    def test_revise_blocks_review(self):
        p=sample();p["decision"]["validation_checks"]["dramatic_potential"]="revise"
        self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
    def test_no_sources_warns(self):
        p=sample();p["source_artifact_ids"]=[]
        self.assertTrue(compile_dossier(p)["warnings"])
    def test_no_selection_warns(self): self.assertTrue(compile_dossier(sample())["warnings"])
    def test_similar_variants_warn(self):
        p=sample();p["variants"][1]["premise"]=p["variants"][0]["premise"];p["variants"][1]["central_conflict"]=p["variants"][0]["central_conflict"];p["variants"][1]["dramatic_engine"]=p["variants"][0]["dramatic_engine"]
        self.assertTrue(compile_dossier(p)["warnings"])
    def test_deterministic_hash(self): self.assertEqual(compile_dossier(sample())["variants_sha256"],compile_dossier(sample())["variants_sha256"])
    def test_hash_changes(self):
        p=sample();h=compile_dossier(p)["variants_sha256"];p["variants"][0]["title"]="Changed"
        self.assertNotEqual(h,compile_dossier(p)["variants_sha256"])

if __name__=="__main__": unittest.main()
