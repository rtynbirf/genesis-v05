import unittest
from item_053_unique_creative_concept import compile_dossier

def sample():
    return {
        "project_id":"DEMO-053","work_title":"The Lantern Keeper",
        "central_idea_id":"CI-052","research_package_id":"RP-049",
        "creative_brief_id":"CB-050","facilitator_id":"CREATIVE",
        "prepared_on":"2026-01-01","team_member_ids":["CREATIVE","PRODUCER"],
        "concept_statement":"A lighthouse keeper discovers that the village itself can become a living beacon.",
        "audience_promise":"Wonder, suspense and a hopeful sense of belonging.",
        "creative_mechanism":"The village coordinates patterns of light to solve each new challenge.",
        "world_or_context":"A remote coast where fog distorts familiar landmarks.",
        "protagonist_or_subject":"A young apprentice lighthouse keeper.",
        "emotional_engine":"Fear of being alone transforms into trust.",
        "distinctive_difference":"The environment and community jointly function as the story's guiding character.",
        "concept_components":{"story_world_rule":"Fog changes how light travels","character_or_subject_hook":"An apprentice afraid of darkness","conflict_seed":"The lighthouse fails during a storm","visual_signature":"Moving constellations of village lights","viewer_experience":"The audience gradually reads light patterns"},
        "influences_and_references":[{"description":"Folklore about coastal beacons","relationship":"inspiration"}],
        "research_links":["CLAIM-1"],"creative_boundaries":["Rights-cleared assets only"],
        "validation_checks":{"clarity":"pass","coherence_with_central_idea":"pass","audience_fit":"pass","distinctiveness_hypothesis":"pass","production_plausibility":"pass"},
        "decision":{}
    }

class UniqueConcept053Tests(unittest.TestCase):
    def test_ready_for_review(self): self.assertEqual(compile_dossier(sample())["status"],"READY_FOR_REVIEW")
    def test_approved(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"CREATIVE","decision_ref":"DEC-53"}
        self.assertEqual(compile_dossier(p)["status"],"APPROVED")
    def test_approval_requires_member(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"OUT","decision_ref":"D"}
        self.assertNotEqual(compile_dossier(p)["status"],"APPROVED")
    def test_approval_requires_decision_ref(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"CREATIVE","decision_ref":""}
        self.assertNotEqual(compile_dossier(p)["status"],"APPROVED")
    def test_missing_unique_difference(self):
        p=sample();p["distinctive_difference"]=""
        self.assertTrue(compile_dossier(p)["errors"])
    def test_missing_component(self):
        p=sample();del p["concept_components"]["visual_signature"]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_revise_blocks_review(self):
        p=sample();p["validation_checks"]["audience_fit"]="revise"
        self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
    def test_unassessed_blocks_review(self):
        p=sample();p["validation_checks"]["production_plausibility"]="not_assessed"
        self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
    def test_invalid_reference_relationship(self):
        p=sample();p["influences_and_references"][0]["relationship"]="copy"
        self.assertTrue(compile_dossier(p)["errors"])
    def test_missing_research_links_warns(self):
        p=sample();p["research_links"]=[]
        self.assertTrue(compile_dossier(p)["warnings"])
    def test_facilitator_membership(self):
        p=sample();p["facilitator_id"]="OUT"
        self.assertTrue(compile_dossier(p)["errors"])
    def test_bad_boundaries(self):
        p=sample();p["creative_boundaries"]="none"
        self.assertTrue(compile_dossier(p)["errors"])
    def test_deterministic_hash(self):
        self.assertEqual(compile_dossier(sample())["concept_sha256"],compile_dossier(sample())["concept_sha256"])
    def test_hash_changes(self):
        p=sample();h=compile_dossier(p)["concept_sha256"];p["concept_statement"]="A changed premise."
        self.assertNotEqual(h,compile_dossier(p)["concept_sha256"])

if __name__=="__main__": unittest.main()
