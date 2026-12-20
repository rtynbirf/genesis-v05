import unittest
from item_056_story_conflict import compile_dossier

def sample():
    return {
      "project_id":"DEMO-056","work_title":"The Lantern Keeper",
      "concept_id":"CONCEPT-053","central_idea_id":"CI-052",
      "theme_id":"THEME-054","main_thought_id":"THOUGHT-055",
      "research_package_id":"RP-049","creative_brief_id":"CB-050",
      "facilitator_id":"WRITER","prepared_on":"2026-01-01",
      "team_member_ids":["WRITER","PRODUCER"],
      "problem_statement":"A coastal village loses its only reliable beacon as a dangerous fog approaches.",
      "conflict_statement":"An apprentice must persuade divided neighbours to cooperate before the community becomes isolated.",
      "conflict_type":"person_vs_society",
      "protagonist_or_subject":"A young lighthouse apprentice",
      "protagonist_goal":"Restore a safe guiding signal for the village.",
      "opposing_force":"Distrust among neighbours, worsening weather and limited resources.",
      "stakes":"The village may lose contact and the people may be stranded.",
      "irreconcilable_pressure":"The apprentice cannot restore the beacon alone, but asking for help exposes old rivalries.",
      "dramatic_question":"Can the apprentice unite the village before the beacon fails completely?",
      "escalation_and_turning_points":["The beacon becomes unreliable","A failed solo repair deepens distrust","A storm forces a public choice","The neighbours coordinate a new signal"],
      "difficult_choices":[{"choice":"Ask a rival family for help","cost":"Risk rejection and public humiliation"}],
      "possible_outcomes":["The village cooperates and restores a shared signal","The village remains divided and loses the route"],
      "narrative_links":{"theme_connection":"Makes collective responsibility tangible","main_thought_connection":"Tests whether shared action can overcome fear","concept_connection":"Uses the village light system as the story mechanism"},
      "research_links":["RESEARCH-CLAIM-1"],
      "validation_checks":{"clarity":"pass","goal_obstacle_alignment":"pass","stakes_significance":"pass","causal_coherence":"pass","theme_integration":"pass","dramatic_potential":"pass"},
      "decision":{}
    }

class StoryConflict056Tests(unittest.TestCase):
    def test_ready_for_review(self): self.assertEqual(compile_dossier(sample())["status"],"READY_FOR_REVIEW")
    def test_approved(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"WRITER","decision_ref":"DEC-56"}
        self.assertEqual(compile_dossier(p)["status"],"APPROVED")
    def test_approval_requires_team_member(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"OUTSIDER","decision_ref":"D"}
        self.assertNotEqual(compile_dossier(p)["status"],"APPROVED")
    def test_approval_requires_reference(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"WRITER","decision_ref":""}
        self.assertNotEqual(compile_dossier(p)["status"],"APPROVED")
    def test_missing_problem(self):
        p=sample();p["problem_statement"]=""
        self.assertTrue(compile_dossier(p)["errors"])
    def test_missing_goal(self):
        p=sample();p["protagonist_goal"]=""
        self.assertTrue(compile_dossier(p)["errors"])
    def test_invalid_conflict_type(self):
        p=sample();p["conflict_type"]="magic"
        self.assertTrue(compile_dossier(p)["errors"])
    def test_empty_escalation(self):
        p=sample();p["escalation_and_turning_points"]=[]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_bad_choice_shape(self):
        p=sample();p["difficult_choices"]=[{"choice":"Help"}]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_no_choices_warns(self):
        p=sample();p["difficult_choices"]=[]
        self.assertTrue(compile_dossier(p)["warnings"])
    def test_no_research_warns(self):
        p=sample();p["research_links"]=[]
        self.assertTrue(compile_dossier(p)["warnings"])
    def test_missing_narrative_link(self):
        p=sample();p["narrative_links"]["theme_connection"]=""
        self.assertTrue(compile_dossier(p)["errors"])
    def test_revise_blocks_review(self):
        p=sample();p["validation_checks"]["dramatic_potential"]="revise"
        self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
    def test_unassessed_blocks_review(self):
        p=sample();p["validation_checks"]["stakes_significance"]="not_assessed"
        self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
    def test_deterministic_hash(self):
        self.assertEqual(compile_dossier(sample())["conflict_sha256"],compile_dossier(sample())["conflict_sha256"])
    def test_hash_changes(self):
        p=sample();h=compile_dossier(p)["conflict_sha256"];p["stakes"]="A different consequence"
        self.assertNotEqual(h,compile_dossier(p)["conflict_sha256"])

if __name__ == "__main__": unittest.main()
