import unittest
from item_054_main_theme import compile_dossier

def sample():
    return {
      "project_id":"DEMO-054","work_title":"The Lantern Keeper",
      "concept_id":"CONCEPT-053","central_idea_id":"CI-052",
      "research_package_id":"RP-049","creative_brief_id":"CB-050",
      "facilitator_id":"EDITOR","prepared_on":"2026-01-01",
      "team_member_ids":["EDITOR","PRODUCER"],
      "main_theme":"Collective responsibility in the face of fear",
      "theme_statement":"The work explores how shared responsibility can transform fear into solidarity.",
      "thematic_scope":"Community, trust, courage and mutual care.",
      "audience_relevance":"Invites viewers to reflect on belonging and cooperation.",
      "theme_dimensions":{
        "human_or_social_concern":"Isolation versus mutual support",
        "value_or_tension":"Individual safety versus collective responsibility",
        "story_world_expression":"The village must coordinate to keep its beacon lit",
        "recurring_motifs":["Light","Shared signals","Neighbourhood rituals"]},
      "related_elements":{
        "central_idea_difference":"The theme is the broad field of inquiry; the central idea states this story's specific premise.",
        "thesis_difference":"The theme raises an area for exploration; the thesis expresses the work's particular conclusion.",
        "concept_connection":"The lighthouse community dramatizes the theme through coordinated action."},
      "research_links":["CLAIM-1"],
      "validation_checks":{"clarity":"pass","alignment_with_concept":"pass","depth":"pass","audience_relevance":"pass","dramatic_expressibility":"pass"},
      "decision":{}
    }

class MainTheme054Tests(unittest.TestCase):
    def test_ready(self): self.assertEqual(compile_dossier(sample())["status"],"READY_FOR_REVIEW")
    def test_approved(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"EDITOR","decision_ref":"DEC-54"}
        self.assertEqual(compile_dossier(p)["status"],"APPROVED")
    def test_approval_requires_member(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"OUT","decision_ref":"D"}
        self.assertNotEqual(compile_dossier(p)["status"],"APPROVED")
    def test_approval_requires_ref(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"EDITOR","decision_ref":""}
        self.assertNotEqual(compile_dossier(p)["status"],"APPROVED")
    def test_missing_theme(self):
        p=sample();p["main_theme"]=""
        self.assertTrue(compile_dossier(p)["errors"])
    def test_missing_dimension(self):
        p=sample();p["theme_dimensions"]["value_or_tension"]=""
        self.assertTrue(compile_dossier(p)["errors"])
    def test_bad_motifs(self):
        p=sample();p["theme_dimensions"]["recurring_motifs"]="light"
        self.assertTrue(compile_dossier(p)["errors"])
    def test_missing_concept_distinction(self):
        p=sample();p["related_elements"]["concept_connection"]=""
        self.assertTrue(compile_dossier(p)["errors"])
    def test_revise_blocks_review(self):
        p=sample();p["validation_checks"]["depth"]="revise"
        self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
    def test_not_assessed_blocks_review(self):
        p=sample();p["validation_checks"]["audience_relevance"]="not_assessed"
        self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
    def test_no_research_warns(self):
        p=sample();p["research_links"]=[]
        self.assertTrue(compile_dossier(p)["warnings"])
    def test_facilitator_membership(self):
        p=sample();p["facilitator_id"]="OUT"
        self.assertTrue(compile_dossier(p)["errors"])
    def test_bad_research_links(self):
        p=sample();p["research_links"]="CLAIM-1"
        self.assertTrue(compile_dossier(p)["errors"])
    def test_deterministic_hash(self):
        self.assertEqual(compile_dossier(sample())["theme_sha256"],compile_dossier(sample())["theme_sha256"])
    def test_hash_changes(self):
        p=sample();h=compile_dossier(p)["theme_sha256"];p["main_theme"]="A changed theme"
        self.assertNotEqual(h,compile_dossier(p)["theme_sha256"])

if __name__=="__main__": unittest.main()
