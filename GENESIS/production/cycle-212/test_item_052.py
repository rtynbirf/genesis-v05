import unittest
from item_052_central_idea import compile_dossier

def sample():
    return {
        "project_id": "DEMO-052", "work_title": "The Lantern Keeper",
        "research_package_id": "RP-049", "creative_brief_id": "CB-050",
        "facilitator_id": "CREATIVE", "prepared_on": "2026-01-01",
        "team_member_ids": ["CREATIVE", "PRODUCER"],
        "central_idea": "Courage grows when people share responsibility for one another.",
        "thematic_question": "Can a community overcome fear by acting together?",
        "intended_audience_takeaway": "Mutual support makes difficult change possible.",
        "why_now": "A timely reflection on community resilience.",
        "dramatic_engine": {
            "protagonist_or_subject": "A young lighthouse keeper",
            "desire_or_goal": "Keep the coastal community safe",
            "obstacle_or_tension": "The community no longer trusts one another",
            "stakes": "Isolation leaves everyone vulnerable",
            "transformation_or_discovery": "The keeper learns to share responsibility"
        },
        "research_links": ["CLAIM-1"], "creative_boundaries": ["Family audience", "Rights-cleared assets"],
        "validation_checks": {"clarity":"pass","cohesion":"pass","audience_relevance":"pass","distinctiveness":"pass","dramatic_potential":"pass"},
        "decision": {}
    }

class CentralIdea052Tests(unittest.TestCase):
    def test_in_development_without_approval(self):
        self.assertEqual(compile_dossier(sample())["status"], "READY_FOR_REVIEW")
    def test_approved(self):
        p=sample(); p["decision"]={"approved":True,"approved_by":"CREATIVE","decision_ref":"DEC-52"}
        self.assertEqual(compile_dossier(p)["status"], "APPROVED")
    def test_approval_requires_team_member(self):
        p=sample(); p["decision"]={"approved":True,"approved_by":"OUT","decision_ref":"DEC"}
        self.assertNotEqual(compile_dossier(p)["status"], "APPROVED")
    def test_approval_requires_reference(self):
        p=sample(); p["decision"]={"approved":True,"approved_by":"CREATIVE","decision_ref":""}
        self.assertNotEqual(compile_dossier(p)["status"], "APPROVED")
    def test_missing_central_idea(self):
        p=sample(); p["central_idea"]=""
        self.assertTrue(compile_dossier(p)["errors"])
    def test_missing_dramatic_engine_field(self):
        p=sample(); del p["dramatic_engine"]["stakes"]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_missing_validation_criterion(self):
        p=sample(); del p["validation_checks"]["clarity"]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_revise_blocks_review(self):
        p=sample(); p["validation_checks"]["cohesion"]="revise"
        self.assertEqual(compile_dossier(p)["status"], "IN_DEVELOPMENT")
    def test_not_assessed_blocks_review(self):
        p=sample(); p["validation_checks"]["distinctiveness"]="not_assessed"
        self.assertEqual(compile_dossier(p)["status"], "IN_DEVELOPMENT")
    def test_missing_research_link_warns(self):
        p=sample(); p["research_links"]=[]
        self.assertTrue(compile_dossier(p)["warnings"])
    def test_facilitator_must_be_member(self):
        p=sample(); p["facilitator_id"]="OUT"
        self.assertTrue(compile_dossier(p)["errors"])
    def test_bad_research_links(self):
        p=sample(); p["research_links"]="CLAIM-1"
        self.assertTrue(compile_dossier(p)["errors"])
    def test_deterministic_hash(self):
        self.assertEqual(compile_dossier(sample())["central_idea_sha256"], compile_dossier(sample())["central_idea_sha256"])
    def test_hash_changes(self):
        p=sample(); h=compile_dossier(p)["central_idea_sha256"]; p["central_idea"]="A different idea."
        self.assertNotEqual(h, compile_dossier(p)["central_idea_sha256"])

if __name__ == "__main__":
    unittest.main()
