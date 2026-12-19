import importlib.util,sys,unittest
from pathlib import Path
S=importlib.util.spec_from_file_location("item047",Path(__file__).with_name("item_047_reference_library.py"));M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
def ref(**kw):
 d={"reference_id":"REF-1","kind":"paper","title":"Test paper","creator":"Author A","publisher":"Publisher A","source_url":"https://example.org/paper","canonical_url":"https://doi.org/10.0000/example","published_date":"2025-01-01","accessed_date":"2026-12-20","source_version":"v1","locator":"p. 4","language":"en","source_status":"verified","claim_ids":["CLAIM-1"],"summary":"Synthetic source summary","quoted_material":None,"attribution":"Author A, Test paper, 2025","rights_record_id":None,"reviewed_by":"researcher","reviewed_at":"2026-12-20","notes":"synthetic"}
 d.update(kw);return d
def brief(**kw):
 d={"project_id":"GENESIS-REF-001","team_member_ids":["researcher"],"references":[ref()],"review_completed":True,"open_questions":[]};d.update(kw);return d
class Tests(unittest.TestCase):
 def test_valid_library_ready(self):self.assertEqual(M.compile_reference_library(brief())["status"],"READY_FOR_APPROVAL")
 def test_deterministic_hash(self):self.assertEqual(M.compile_reference_library(brief())["reference_library_sha256"],M.compile_reference_library(brief())["reference_library_sha256"])
 def test_claim_index(self):self.assertEqual(M.compile_reference_library(brief())["claim_index"],{"CLAIM-1":["REF-1"]})
 def test_all_kinds_supported(self):
  for k in M.KINDS:self.assertEqual(M.compile_reference_library(brief(references=[ref(kind=k)]))["reference_count"],1)
 def test_duplicate_reference_rejected(self):
  with self.assertRaises(ValueError):M.compile_reference_library(brief(references=[ref(),ref()]))
 def test_invalid_kind_rejected(self):
  with self.assertRaises(ValueError):M.compile_reference_library(brief(references=[ref(kind="bogus")]))
 def test_invalid_url_rejected(self):
  with self.assertRaises(ValueError):M.compile_reference_library(brief(references=[ref(source_url="file:///tmp/x")]))
 def test_missing_attribution_rejected(self):
  with self.assertRaises(ValueError):M.compile_reference_library(brief(references=[ref(attribution="")]))
 def test_verified_needs_claim(self):
  with self.assertRaises(ValueError):M.compile_reference_library(brief(references=[ref(claim_ids=[])]))
 def test_unavailable_cannot_support_claim(self):
  with self.assertRaises(ValueError):M.compile_reference_library(brief(references=[ref(source_status="unavailable")]))
 def test_retracted_cannot_support_claim(self):
  with self.assertRaises(ValueError):M.compile_reference_library(brief(references=[ref(source_status="retracted")]))
 def test_quote_requires_rights_reference(self):
  with self.assertRaises(ValueError):M.compile_reference_library(brief(references=[ref(quoted_material="A quote")]))
 def test_reviewer_membership(self):
  with self.assertRaises(ValueError):M.compile_reference_library(brief(references=[ref(reviewed_by="outsider")]))
 def test_review_gate(self):self.assertIn("review_not_completed",M.compile_reference_library(brief(review_completed=False))["gaps"])
 def test_unverified_blocks_ready(self):self.assertIn("unverified_sources",M.compile_reference_library(brief(references=[ref(source_status="unverified",claim_ids=[])]))["gaps"])
 def test_partial_verification_gap(self):self.assertIn("partially_verified_sources",M.compile_reference_library(brief(references=[ref(source_status="partially_verified")]))["gaps"])
 def test_retracted_gap(self):self.assertIn("retracted_sources",M.compile_reference_library(brief(references=[ref(source_status="retracted",claim_ids=[])]))["gaps"])
 def test_open_question_blocks(self):self.assertIn("open_questions",M.compile_reference_library(brief(open_questions=["Check source"]))["gaps"])
 def test_empty_library_gap(self):self.assertIn("references_missing",M.compile_reference_library(brief(references=[]))["gaps"])
 def test_approval_locks(self):
  d=brief();d["decision"]={"status":"APPROVED","approved_by":"researcher","approved_at":"2026-12-20"};self.assertEqual(M.compile_reference_library(d)["status"],"LOCKED")
 def test_incomplete_cannot_approve(self):
  d=brief(open_questions=["Resolve"]);d["decision"]={"status":"APPROVED","approved_by":"researcher","approved_at":"2026-12-20"}
  with self.assertRaises(ValueError):M.compile_reference_library(d)
 def test_unknown_fields_rejected(self):
  with self.assertRaises(ValueError):M.compile_reference_library({**brief(),"unexpected":1})
if __name__=="__main__":unittest.main()
