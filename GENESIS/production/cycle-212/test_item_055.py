import unittest
from item_055_main_thought import compile_dossier

def sample():
 return {"project_id":"DEMO-055","work_title":"The Lantern Keeper","theme_id":"THEME-054","central_idea_id":"CI-052","concept_id":"CONCEPT-053","research_package_id":"RP-049","creative_brief_id":"CB-050","facilitator_id":"EDITOR","prepared_on":"2026-01-01","team_member_ids":["EDITOR","PRODUCER"],"main_thought":"Shared responsibility can turn fear into collective courage.","thesis_statement":"When people share responsibility, they can face dangers that isolate them when faced alone.","reasoning":"The story demonstrates this through the village rebuilding a common beacon.","audience_takeaway":"Cooperation creates agency without erasing individual differences.","nuance_or_counterpoint":"Collective action requires trust and can be difficult; it is not automatically harmonious.","supporting_claims":[{"claim":"Mutual aid can strengthen community resilience","source_ref":"RESEARCH-CLAIM-1"}],"scope_boundaries":["A thematic proposition, not a universal rule"],"validation_checks":{"clarity":"pass","consistency_with_theme":"pass","supportability":"pass","audience_relevance":"pass","nuance":"pass","dramatic_integration":"pass"},"decision":{}}

class MainThought055Tests(unittest.TestCase):
 def test_ready(self): self.assertEqual(compile_dossier(sample())["status"],"READY_FOR_REVIEW")
 def test_approved(self):
  p=sample();p["decision"]={"approved":True,"approved_by":"EDITOR","decision_ref":"DEC-55"}
  self.assertEqual(compile_dossier(p)["status"],"APPROVED")
 def test_requires_team_approval(self):
  p=sample();p["decision"]={"approved":True,"approved_by":"OUT","decision_ref":"D"}
  self.assertNotEqual(compile_dossier(p)["status"],"APPROVED")
 def test_requires_decision_ref(self):
  p=sample();p["decision"]={"approved":True,"approved_by":"EDITOR","decision_ref":""}
  self.assertNotEqual(compile_dossier(p)["status"],"APPROVED")
 def test_missing_thought(self):
  p=sample();p["main_thought"]=""
  self.assertTrue(compile_dossier(p)["errors"])
 def test_missing_nuance(self):
  p=sample();p["nuance_or_counterpoint"]=""
  self.assertTrue(compile_dossier(p)["errors"])
 def test_bad_claim_structure(self):
  p=sample();p["supporting_claims"]=[{"claim":"claim"}]
  self.assertTrue(compile_dossier(p)["errors"])
 def test_empty_claims_warn(self):
  p=sample();p["supporting_claims"]=[]
  self.assertTrue(compile_dossier(p)["warnings"])
 def test_revise_blocks_review(self):
  p=sample();p["validation_checks"]["nuance"]="revise"
  self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
 def test_unassessed_blocks_review(self):
  p=sample();p["validation_checks"]["dramatic_integration"]="not_assessed"
  self.assertEqual(compile_dossier(p)["status"],"IN_DEVELOPMENT")
 def test_missing_criterion(self):
  p=sample();del p["validation_checks"]["clarity"]
  self.assertTrue(compile_dossier(p)["errors"])
 def test_facilitator_membership(self):
  p=sample();p["facilitator_id"]="OUT"
  self.assertTrue(compile_dossier(p)["errors"])
 def test_bad_boundaries(self):
  p=sample();p["scope_boundaries"]="none"
  self.assertTrue(compile_dossier(p)["errors"])
 def test_deterministic_hash(self):
  self.assertEqual(compile_dossier(sample())["thesis_sha256"],compile_dossier(sample())["thesis_sha256"])
 def test_hash_changes(self):
  p=sample();h=compile_dossier(p)["thesis_sha256"];p["main_thought"]="A changed thesis."
  self.assertNotEqual(h,compile_dossier(p)["thesis_sha256"])

if __name__=="__main__": unittest.main()
