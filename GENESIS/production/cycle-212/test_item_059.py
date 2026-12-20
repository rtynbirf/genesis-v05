import unittest
from item_059_short_synopsis import compile_dossier

def sample():
    return {
      "project_id":"DEMO-059","work_title":"The Lantern Keeper",
      "genre":"Animated family adventure","intended_audience":"Family audience",
      "concept_id":"CONCEPT-053","logline_id":"LOGLINE-058",
      "conflict_id":"CONFLICT-056","differentiator_id":"DIFF-057",
      "facilitator_id":"WRITER","team_member_ids":["WRITER","PRODUCER"],
      "prepared_on":"2026-01-01","protagonist":"Mira, a young lighthouse apprentice",
      "initial_situation":"A coastal village depends on an ageing beacon.",
      "inciting_incident":"The beacon fails as a dangerous fog approaches.",
      "protagonist_goal":"Restore safe passage by uniting the divided villagers.",
      "central_conflict":"Mira must overcome distrust while time and weather close in.",
      "major_turning_points":["Mira discovers the villagers can signal with household lights.","A failed attempt exposes the limits of working alone.","The neighbours coordinate a new pattern across the village."],
      "climax":"Mira entrusts the final signal to a former rival, completing the beacon network.",
      "resolution":"The boats reach harbour and the village maintains its shared signal system.",
      "synopsis":"Mira is an apprentice in a coastal village whose ageing beacon has guided boats for generations. When the beacon fails as dense fog approaches, the community argues over who should repair it. Mira discovers that lamps in the villagers' homes can form a visible signal, but her first attempt fails because neighbours refuse to cooperate. She seeks help from a former rival and learns that each household must take responsibility for one part of the pattern. As the fog thickens, a second failure threatens the boats offshore. Mira gives the final signal to the rival, trusting the community rather than controlling every step. The coordinated lights guide the boats safely into harbour. The village restores the beacon and keeps its shared signal network, while Mira becomes a trusted member of the community.",
      "word_limit":500,"source_artifact_ids":["CONCEPT-053","LOGLINE-058","CONFLICT-056","DIFF-057"],
      "validation_checks":{"logline_alignment":"pass","causal_progression":"pass","protagonist_agency":"pass","conflict_escalation":"pass","character_arc":"pass","climax_resolves_central_conflict":"pass","resolution_follows_climax":"pass","genre_and_audience_fit":"pass","clarity_and_concision":"pass"},
      "decision":{}
    }

class ShortSynopsis059Tests(unittest.TestCase):
    def test_ready(self): self.assertEqual(compile_dossier(sample())["status"],"READY_FOR_REVIEW")
    def test_approved(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"WRITER","decision_ref":"DEC-59"}
        self.assertEqual(compile_dossier(p)["status"],"APPROVED")
    def test_approval_member_required(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"OUT","decision_ref":"D"}
        self.assertNotEqual(compile_dossier(p)["status"],"APPROVED")
    def test_approval_reference_required(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"WRITER","decision_ref":""}
        self.assertNotEqual(compile_dossier(p)["status"],"APPROVED")
    def test_missing_synopsis(self):
        p=sample();p["synopsis"]=""
        self.assertTrue(compile_dossier(p)["errors"])
    def test_missing_climax(self):
        p=sample();p["climax"]=""
        self.assertTrue(compile_dossier(p)["errors"])
    def test_missing_resolution(self):
        p=sample();p["resolution"]=""
        self.assertTrue(compile_dossier(p)["errors"])
    def test_turning_points_minimum(self):
        p=sample();p["major_turning_points"]=["Only one"]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_turning_points_content(self):
        p=sample();p["major_turning_points"]=["First", ""]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_word_limit_exceeded_blocks_review(self):
        p=sample();p["word_limit"]=100
        self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
    def test_invalid_word_limit(self):
        p=sample();p["word_limit"]=20
        self.assertTrue(compile_dossier(p)["errors"])
    def test_missing_sources_warns(self):
        p=sample();p["source_artifact_ids"]=[]
        self.assertTrue(compile_dossier(p)["warnings"])
    def test_revise_blocks_review(self):
        p=sample();p["validation_checks"]["character_arc"]="revise"
        self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
    def test_not_assessed_blocks_review(self):
        p=sample();p["validation_checks"]["climax_resolves_central_conflict"]="not_assessed"
        self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
    def test_missing_check(self):
        p=sample();del p["validation_checks"]["causal_progression"]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_facilitator_membership(self):
        p=sample();p["facilitator_id"]="OUT"
        self.assertTrue(compile_dossier(p)["errors"])
    def test_deterministic_hash(self):
        self.assertEqual(compile_dossier(sample())["synopsis_sha256"],compile_dossier(sample())["synopsis_sha256"])
    def test_hash_changes(self):
        p=sample();h=compile_dossier(p)["synopsis_sha256"];p["synopsis"]="Changed story."
        self.assertNotEqual(h,compile_dossier(p)["synopsis_sha256"])

if __name__ == "__main__": unittest.main()
