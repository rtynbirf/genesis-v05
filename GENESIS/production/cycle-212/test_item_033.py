import importlib.util,sys,unittest
from pathlib import Path
S=importlib.util.spec_from_file_location("item033",Path(__file__).with_name("item_033_fact_check.py"))
M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
def brief(**kw):
 d={"project_id":"GENESIS-PILOT-001","fact_check_reviewed":True,"team_member_ids":["researcher-01","qa-01"],
 "claims":[{"claim_id":"C-001","statement":"A sample claim","context":"Historical context","importance":"high","source_ids":["S-001"]}],
 "sources":[{"source_id":"S-001","title":"Sample source","creator":"Research group","source_type":"paper","url":"https://example.org/source","accessed_at":"2026-12-20T12:00:00Z","access_status":"available","notes":"Illustrative only"}],
 "assessments":[{"assessment_id":"A-001","claim_id":"C-001","reviewer_id":"qa-01","reviewed_at":"2026-12-20T12:30:00Z","status":"VERIFIED","source_ids":["S-001"],"methodology":"moderate","independence":"moderate","directness":"strong","currency":"moderate","limitations":["Single source"],"rationale":"Illustrative assessment"}],
 "synthesis":{"conflicts":[],"gaps":["Independent corroboration needed"],"recommendations":["Seek a second source"]}}
 d.update(kw);return d
class FactCheckTests(unittest.TestCase):
 def test_complete_ready(self): self.assertEqual(M.compile_fact_check(brief())["status"],"READY_FOR_APPROVAL")
 def test_missing_review_blocks(self): self.assertEqual(M.compile_fact_check(brief(fact_check_reviewed=False))["status"],"NEEDS_INPUT")
 def test_unknown_reviewer_rejected(self):
  d=brief();d["assessments"][0]["reviewer_id"]="ghost"
  with self.assertRaises(ValueError):M.compile_fact_check(d)
 def test_unknown_claim_rejected(self):
  d=brief();d["assessments"][0]["claim_id"]="missing"
  with self.assertRaises(ValueError):M.compile_fact_check(d)
 def test_unknown_source_rejected(self):
  d=brief();d["claims"][0]["source_ids"]=["missing"]
  with self.assertRaises(ValueError):M.compile_fact_check(d)
 def test_unavailable_source_cannot_assess(self):
  d=brief();d["sources"][0]["access_status"]="unavailable"
  with self.assertRaises(ValueError):M.compile_fact_check(d)
 def test_bad_url_rejected(self):
  d=brief();d["sources"][0]["url"]="file:///secret"
  with self.assertRaises(ValueError):M.compile_fact_check(d)
 def test_duplicate_claim_rejected(self):
  d=brief();d["claims"].append(dict(d["claims"][0]))
  with self.assertRaises(ValueError):M.compile_fact_check(d)
 def test_disputed_is_preserved(self):
  d=brief();d["assessments"][0]["status"]="DISPUTED"
  self.assertEqual(M.compile_fact_check(d)["claims"][0]["status"],"DISPUTED")
 def test_empty_assessments_insufficient(self):
  d=brief(assessments=[])
  self.assertEqual(M.compile_fact_check(d)["claims"][0]["status"],"INSUFFICIENT_EVIDENCE")
 def test_open_conflict_not_auto_resolved(self):
  d=brief();d["assessments"][0]["status"]="UNVERIFIED"
  d["assessments"].append(dict(d["assessments"][0],assessment_id="A-002",status="VERIFIED",reviewer_id="researcher-01"))
  self.assertEqual(M.compile_fact_check(d)["claims"][0]["status"],"DISPUTED")
 def test_approval_locks(self):
  d=brief();d["decision"]={"status":"APPROVED","approved_by":"producer-01","approved_at":"2026-12-20T13:00:00Z"}
  d["team_member_ids"].append("producer-01")
  self.assertEqual(M.compile_fact_check(d)["status"],"LOCKED")
 def test_incomplete_cannot_lock(self):
  d=brief(assessments=[]);d["decision"]={"status":"APPROVED","approved_by":"qa-01","approved_at":"2026-12-20T13:00:00Z"}
  self.assertEqual(M.compile_fact_check(d)["status"],"NEEDS_INPUT")

 def test_assessment_source_must_be_declared_for_claim(self):
  d=brief();d["sources"].append({"source_id":"S-002","title":"Other source","creator":"Other","source_type":"paper","url":"https://example.org/other","accessed_at":"2026-12-20T12:00:00Z","access_status":"available","notes":"Example"})
  d["assessments"][0]["source_ids"]=["S-002"]
  with self.assertRaises(ValueError):M.compile_fact_check(d)
 def test_assessment_duplicate_id_rejected(self):
  d=brief();d["assessments"].append(dict(d["assessments"][0]))
  with self.assertRaises(ValueError):M.compile_fact_check(d)
 def test_claim_source_list_duplicate_rejected(self):
  d=brief();d["claims"][0]["source_ids"]=["S-001","S-001"]
  with self.assertRaises(ValueError):M.compile_fact_check(d)
 def test_missing_claim_sources_is_needs_input(self):
  d=brief();d["claims"][0]["source_ids"]=[]
  self.assertEqual(M.compile_fact_check(d)["status"],"NEEDS_INPUT")
 def test_restricted_source_is_not_silently_promoted_to_verified(self):
  d=brief();d["sources"][0]["access_status"]="restricted"
  d["assessments"][0]["status"]="PARTIALLY_VERIFIED"
  self.assertEqual(M.compile_fact_check(d)["claims"][0]["status"],"PARTIALLY_VERIFIED")
 def test_hash_deterministic(self): self.assertEqual(M.compile_fact_check(brief())["manifest_sha256"],M.compile_fact_check(brief())["manifest_sha256"])
if __name__=="__main__":unittest.main()
