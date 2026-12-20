import unittest
from item_063_dramatic_potential import compile_dossier

def sample():
    criteria=("central_conflict_strength","plot_development_potential","character_arc_potential","turning_point_quality","stakes_escalation","climax_potential","long_form_sustainability")
    return {"project_id":"DEMO-063","work_title":"Dramatic potential demo","concept_id":"CONCEPT-060","format":"Feature animation","intended_length":"90 minutes","facilitator_id":"PRODUCER","team_member_ids":["PRODUCER","WRITER"],"prepared_on":"2026-01-01",
      "story_engine":{"protagonist":"Young cartographer","dramatic_goal":"Find the lost archive","opposing_force":"A city council hiding its past","central_conflict":"Truth versus collective safety","stakes":"The city may lose its home","resolution_direction":"Truth enables a new civic pact"},
      "turning_points":[{"event_id":f"TP{i}","position":f"Act {i}","event":f"Event {i}","consequence":f"Consequence {i}","stakes_change":f"Stakes rise {i}","causal_link_refs":[f"CAUSE-{i}"]} for i in range(1,4)],
      "character_arcs":[{"character_id":"HERO","starting_state":"Avoids responsibility","pressure":"Must lead others","change":"Accepts responsibility","arc_evidence_ref":"ARC-1"}],
      "ratings":{k:{"score":4,"rationale":f"Human assessment for {k}","evidence_refs":[f"E-{k}"]} for k in criteria},
      "validation_checks":{"story_premise_confirmed":"pass","causal_logic_reviewed":"pass","character_arcs_reviewed":"pass","stakes_and_escalation_reviewed":"pass","format_and_length_reviewed":"pass"},"decision":{}}

class DramaticPotential063Tests(unittest.TestCase):
    def test_ready(self): self.assertEqual(compile_dossier(sample())["status"],"READY_FOR_REVIEW")
    def test_approved(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"PRODUCER","decision_ref":"DEC-63"}
        self.assertEqual(compile_dossier(p)["status"],"APPROVED")
    def test_missing_story_engine_field(self):
        p=sample();del p["story_engine"]["central_conflict"]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_turning_points_minimum(self):
        p=sample();p["turning_points"]=p["turning_points"][:2]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_turning_point_causality(self):
        p=sample();p["turning_points"][0]["causal_link_refs"]=[]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_unique_turning_point_ids(self):
        p=sample();p["turning_points"][1]["event_id"]="TP1"
        self.assertTrue(compile_dossier(p)["errors"])
    def test_character_arc_required(self):
        p=sample();p["character_arcs"]=[]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_character_arc_evidence(self):
        p=sample();p["character_arcs"][0]["arc_evidence_ref"]=""
        self.assertTrue(compile_dossier(p)["errors"])
    def test_score_range(self):
        p=sample();p["ratings"]["climax_potential"]["score"]=6
        self.assertTrue(compile_dossier(p)["errors"])
    def test_score_integer(self):
        p=sample();p["ratings"]["climax_potential"]["score"]=3.5
        self.assertTrue(compile_dossier(p)["errors"])
    def test_rationale_required(self):
        p=sample();p["ratings"]["climax_potential"]["rationale"]=""
        self.assertTrue(compile_dossier(p)["errors"])
    def test_evidence_required(self):
        p=sample();p["ratings"]["climax_potential"]["evidence_refs"]=[]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_all_criteria_required(self):
        p=sample();del p["ratings"]["stakes_escalation"]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_not_assessed_blocks_review(self):
        p=sample();p["validation_checks"]["causal_logic_reviewed"]="not_assessed"
        self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
    def test_revise_blocks_review(self):
        p=sample();p["validation_checks"]["character_arcs_reviewed"]="revise"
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
    def test_deterministic_hash(self): self.assertEqual(compile_dossier(sample())["dramatic_potential_sha256"],compile_dossier(sample())["dramatic_potential_sha256"])
    def test_hash_changes(self):
        p=sample();h=compile_dossier(p)["dramatic_potential_sha256"];p["ratings"]["climax_potential"]["score"]=2
        self.assertNotEqual(h,compile_dossier(p)["dramatic_potential_sha256"])

if __name__=="__main__": unittest.main()
