import unittest
from item_057_unique_differentiator import compile_dossier

def sample():
    return {
      "project_id":"DEMO-057","work_title":"The Lantern Keeper",
      "concept_id":"CONCEPT-053","central_idea_id":"CI-052","theme_id":"THEME-054",
      "conflict_id":"CONFLICT-056","research_package_id":"RP-049",
      "creative_brief_id":"CB-050","facilitator_id":"PRODUCER",
      "prepared_on":"2026-01-01","team_member_ids":["PRODUCER","WRITER"],
      "distinctive_claim":"The village itself becomes a coordinated living beacon, not merely a backdrop.",
      "audience_perceived_difference":"Viewers read collective light patterns as both setting and active problem-solving language.",
      "creative_mechanism":"Character decisions alter a shared network of lights whose patterns reveal routes and alliances.",
      "category_or_comparison_frame":"Animated family adventure about community resilience.",
      "why_it_matters":"The visual system makes cooperation legible and emotionally consequential.",
      "differentiator_dimensions":{"narrative":"Community coordination drives plot","character_or_subject":"Apprentice learns to ask for help","world":"Coastal village shaped by fog","visual_language":"Interlocking light constellations","sound_or_music":"Recurring signal motif","format_or_structure":"Mystery revealed through visual patterns","audience_experience":"Audience decodes signals alongside characters"},
      "primary_dimensions":["world","visual_language","audience_experience"],
      "comparison_references":[{"work_or_reference":"REFERENCE-A","comparison_basis":"Compare how setting participates in plot"}],
      "evidence_links":["RESEARCH-CLAIM-1"],"similarity_risks":["Beacon and fog are familiar genre motifs"],
      "risk_responses":["Differentiate through community-operated light grammar and character consequences"],
      "validation_checks":{"specificity":"pass","traceability_to_concept":"pass","audience_legibility":"pass","meaningful_difference":"pass","feasibility":"pass","evidence_quality":"pass"},
      "decision":{}
    }

class UniqueDifferentiator057Tests(unittest.TestCase):
    def test_ready(self): self.assertEqual(compile_dossier(sample())["status"],"READY_FOR_REVIEW")
    def test_approved(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"PRODUCER","decision_ref":"DEC-57"}
        self.assertEqual(compile_dossier(p)["status"],"APPROVED")
    def test_approval_member_required(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"OUT","decision_ref":"D"}
        self.assertNotEqual(compile_dossier(p)["status"],"APPROVED")
    def test_approval_reference_required(self):
        p=sample();p["decision"]={"approved":True,"approved_by":"PRODUCER","decision_ref":""}
        self.assertNotEqual(compile_dossier(p)["status"],"APPROVED")
    def test_missing_claim(self):
        p=sample();p["distinctive_claim"]=""
        self.assertTrue(compile_dossier(p)["errors"])
    def test_missing_mechanism(self):
        p=sample();p["creative_mechanism"]=""
        self.assertTrue(compile_dossier(p)["errors"])
    def test_unknown_primary_dimension(self):
        p=sample();p["primary_dimensions"]=["telepathy"]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_duplicate_primary_dimension(self):
        p=sample();p["primary_dimensions"]=["world","world"]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_comparison_shape(self):
        p=sample();p["comparison_references"]=[{"work_or_reference":"A"}]
        self.assertTrue(compile_dossier(p)["errors"])
    def test_missing_evidence_warns(self):
        p=sample();p["evidence_links"]=[]
        self.assertTrue(compile_dossier(p)["warnings"])
    def test_missing_comparison_warns(self):
        p=sample();p["comparison_references"]=[]
        self.assertTrue(compile_dossier(p)["warnings"])
    def test_bad_risk_response(self):
        p=sample();p["risk_responses"]="none"
        self.assertTrue(compile_dossier(p)["errors"])
    def test_revise_blocks_review(self):
        p=sample();p["validation_checks"]["meaningful_difference"]="revise"
        self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
    def test_not_assessed_blocks_review(self):
        p=sample();p["validation_checks"]["evidence_quality"]="not_assessed"
        self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
    def test_facilitator_membership(self):
        p=sample();p["facilitator_id"]="OUT"
        self.assertTrue(compile_dossier(p)["errors"])
    def test_deterministic_hash(self):
        self.assertEqual(compile_dossier(sample())["differentiator_sha256"],compile_dossier(sample())["differentiator_sha256"])
    def test_hash_changes(self):
        p=sample();h=compile_dossier(p)["differentiator_sha256"];p["distinctive_claim"]="Changed claim"
        self.assertNotEqual(h,compile_dossier(p)["differentiator_sha256"])

if __name__ == "__main__": unittest.main()
