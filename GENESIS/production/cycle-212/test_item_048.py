import importlib.util,sys,unittest
from pathlib import Path
S=importlib.util.spec_from_file_location("item048",Path(__file__).with_name("item_048_claim_ledger.py"));M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
FIELDS={"claim_id":"C-1","statement":"The synthetic pipeline emits deterministic output.","status":"FACT","supporting_reference_ids":["R-1"],"contradicting_reference_ids":[],"reasoning":"Reproduced and reviewed against source R-1.","confidence":0.95,"owner":"producer","reviewer":"reviewer","reviewed_at":"2026-12-20","next_review_at":"2027-01-20","scope":"Synthetic fixture only","limitations":[],"decision_note":"Accepted within stated scope."}
def claim(**kw):d=dict(FIELDS);d.update(kw);return d
def brief(**kw):d={"project_id":"GENESIS-CLAIMS-001","team_member_ids":["producer","reviewer"],"reference_ids":["R-1","R-2"],"claims":[claim()],"review_completed":True,"open_questions":[]};d.update(kw);return d
class Tests(unittest.TestCase):
 def test_fact_ready(self):self.assertEqual(M.compile_claim_ledger(brief())["status"],"READY_FOR_APPROVAL")
 def test_deterministic_hash(self):self.assertEqual(M.compile_claim_ledger(brief())["claim_ledger_sha256"],M.compile_claim_ledger(brief())["claim_ledger_sha256"])
 def test_fact_index(self):self.assertEqual(M.compile_claim_ledger(brief())["fact_index"],["C-1"])
 def test_all_statuses_counted(self):
  d=brief(claims=[claim(),claim(claim_id="C-2",status="HYPOTHESIS",supporting_reference_ids=[],confidence=.5),claim(claim_id="C-3",status="DISPUTED",contradicting_reference_ids=["R-2"]),claim(claim_id="C-4",status="REJECTED",contradicting_reference_ids=["R-2"]),claim(claim_id="C-5",status="UNKNOWN",supporting_reference_ids=[],confidence=0)])
  self.assertEqual(M.compile_claim_ledger(d)["claim_count"],5)
 def test_hypothesis_not_fact(self):
  o=M.compile_claim_ledger(brief(claims=[claim(status="HYPOTHESIS",supporting_reference_ids=[],confidence=.5)]));self.assertIn("C-1:not_established_fact",o["gaps"])
 def test_disputed_needs_both_sides(self):
  with self.assertRaises(ValueError):M.compile_claim_ledger(brief(claims=[claim(status="DISPUTED")]))
 def test_disputed_is_not_fact(self):
  o=M.compile_claim_ledger(brief(claims=[claim(status="DISPUTED",contradicting_reference_ids=["R-2"])]));self.assertNotIn("C-1",o["fact_index"])
 def test_fact_requires_support(self):
  with self.assertRaises(ValueError):M.compile_claim_ledger(brief(claims=[claim(supporting_reference_ids=[])]))
 def test_fact_cannot_have_contradiction(self):
  with self.assertRaises(ValueError):M.compile_claim_ledger(brief(claims=[claim(contradicting_reference_ids=["R-2"])]))
 def test_rejected_requires_contradiction(self):
  with self.assertRaises(ValueError):M.compile_claim_ledger(brief(claims=[claim(status="REJECTED")]))
 def test_unknown_reference_rejected(self):
  with self.assertRaises(ValueError):M.compile_claim_ledger(brief(claims=[claim(supporting_reference_ids=["R-X"])]))
 def test_reference_cannot_be_both(self):
  with self.assertRaises(ValueError):M.compile_claim_ledger(brief(claims=[claim(contradicting_reference_ids=["R-1"])]))
 def test_confidence_range(self):
  with self.assertRaises(ValueError):M.compile_claim_ledger(brief(claims=[claim(confidence=1.1)]))
 def test_hypothesis_confidence_cap(self):
  with self.assertRaises(ValueError):M.compile_claim_ledger(brief(claims=[claim(status="HYPOTHESIS",supporting_reference_ids=[],confidence=.9)]))
 def test_owner_membership(self):
  with self.assertRaises(ValueError):M.compile_claim_ledger(brief(claims=[claim(owner="outsider")]))
 def test_review_date_order(self):
  with self.assertRaises(ValueError):M.compile_claim_ledger(brief(claims=[claim(next_review_at="2026-01-01")]))
 def test_review_gate(self):self.assertIn("review_not_completed",M.compile_claim_ledger(brief(review_completed=False))["gaps"])
 def test_open_question_blocks(self):self.assertIn("open_questions",M.compile_claim_ledger(brief(open_questions=["Resolve scope"]))["gaps"])
 def test_empty_ledger_blocks(self):self.assertIn("claims_missing",M.compile_claim_ledger(brief(claims=[]))["gaps"])
 def test_human_approval_locks(self):
  d=brief();d["decision"]={"status":"APPROVED","approved_by":"reviewer","approved_at":"2026-12-20"};self.assertEqual(M.compile_claim_ledger(d)["status"],"LOCKED")
 def test_cannot_approve_open_gaps(self):
  d=brief(claims=[claim(status="HYPOTHESIS",supporting_reference_ids=[],confidence=.5)]);d["decision"]={"status":"APPROVED","approved_by":"reviewer","approved_at":"2026-12-20"}
  with self.assertRaises(ValueError):M.compile_claim_ledger(d)
 def test_unknown_input_field(self):
  with self.assertRaises(ValueError):M.compile_claim_ledger({**brief(),"extra":True})
if __name__=="__main__":unittest.main()
