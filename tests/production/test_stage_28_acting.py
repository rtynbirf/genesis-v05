import unittest
from GENESIS.production.stages.stage_28_acting import build_acting_package,validate_acting,FIELDS
def art(i): return {"artifact_id":i,"uri":"acting/"+i,"description":i,"version":"1"}
def payload():
 p={}
 for n,f,k in FIELDS: p[f]={"SHOT-01":art(f)} if k=="artifact_map" else {"approved":False,"approver":"director","decision_id":"ACT-645"}
 return p
class Stage28Tests(unittest.TestCase):
 def test_complete_acting_package(self):
  r=build_acting_package(payload(),layout_sha256="a"*64,character_identity_sha256="b"*64,dialogue_sha256="c"*64,composition_sha256="d"*64)
  self.assertEqual(r["validation_issues"],[]); self.assertEqual(r["source_items"],list(range(629,646)))
 def test_missing_action_intent_detected(self):
  p=payload(); p.pop("character_intentions")
  self.assertTrue(any(x.source_number==629 for x in validate_acting(p)))
 def test_approval_is_explicit(self):
  p=payload(); p["acting_approval"]["approved"]=True
  self.assertEqual(validate_acting(p),[])
if __name__=="__main__": unittest.main()
