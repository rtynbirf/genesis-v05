import unittest
from item_050_creative_handoff import compile_dossier
def sample():
 return {"project_id":"DEMO-050","handoff_id":"HO-050","version":"1.0","prepared_on":"2026-01-01","prepared_by":"RESEARCH","team_member_ids":["RESEARCH","CREATIVE"],"recipients":[{"role":"creative_lead","member_id":"CREATIVE"}],"research_package_id":"RP-049","creative_brief":"Develop a visual story from the reviewed research.","key_findings":["Finding A"],"creative_opportunities":["Opportunity A"],"constraints":["Use only cleared assets"],"open_questions":["Confirm target duration"],"deliverables":["Concept brief","Moodboard"],"handoff_checklist":[{"id":"C1","description":"Research package attached","completed":True},{"id":"C2","description":"Rights constraints communicated","completed":True}],"approvals":{"creative_lead_approved":False,"research_lead_approved":False}}
class CreativeHandoff050Tests(unittest.TestCase):
 def test_ready_for_handoff(self): self.assertEqual(compile_dossier(sample())["status"],"READY_FOR_HANDOFF")
 def test_handed_off_after_dual_approval(self):
  p=sample();p["approvals"]={"creative_lead_approved":True,"research_lead_approved":True,"decision_ref":"DEC-50"};self.assertEqual(compile_dossier(p)["status"],"HANDED_OFF")
 def test_missing_checklist_item(self):
  p=sample();p["handoff_checklist"][0]["completed"]=False;self.assertEqual(compile_dossier(p)["status"],"HANDOFF_INCOMPLETE")
 def test_missing_recipient(self):
  p=sample();p["recipients"]=[];self.assertTrue(compile_dossier(p)["errors"])
 def test_recipient_not_in_team(self):
  p=sample();p["recipients"][0]["member_id"]="OUT";self.assertTrue(compile_dossier(p)["errors"])
 def test_empty_creative_opportunities(self):
  p=sample();p["creative_opportunities"]=[];self.assertTrue(compile_dossier(p)["errors"])
 def test_missing_deliverables(self):
  p=sample();p["deliverables"]=[];self.assertTrue(compile_dossier(p)["errors"])
 def test_research_package_required(self):
  p=sample();p["research_package_id"]="";self.assertTrue(compile_dossier(p)["errors"])
 def test_dual_approval_required(self):
  p=sample();p["approvals"]={"creative_lead_approved":True,"decision_ref":"DEC"};self.assertNotEqual(compile_dossier(p)["status"],"HANDED_OFF")
 def test_decision_reference_required(self):
  p=sample();p["approvals"]={"creative_lead_approved":True,"research_lead_approved":True,"decision_ref":""};self.assertNotEqual(compile_dossier(p)["status"],"HANDED_OFF")
 def test_preparer_membership(self):
  p=sample();p["prepared_by"]="OUT";self.assertTrue(compile_dossier(p)["errors"])
 def test_missing_required_section(self):
  p=sample();del p["creative_brief"];self.assertTrue(compile_dossier(p)["errors"])
 def test_deterministic_hash(self): self.assertEqual(compile_dossier(sample())["handoff_sha256"],compile_dossier(sample())["handoff_sha256"])
 def test_hash_changes(self):
  p=sample();h=compile_dossier(p)["handoff_sha256"];p["creative_brief"]="Changed";self.assertNotEqual(h,compile_dossier(p)["handoff_sha256"])
if __name__=="__main__": unittest.main()
