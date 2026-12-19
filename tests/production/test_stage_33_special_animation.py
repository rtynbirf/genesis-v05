import unittest
from GENESIS.production.stages.stage_33_special_animation import build_package,validate,FIELDS
def payload():
 p={}
 for n,f,k in FIELDS:
  p[f]={"ASSET-01":{"artifact_id":f,"uri":"special/"+f,"description":f,"version":"1"}} if k=="artifact" else {"result":"pass","reviewer":"animation lead","notes":"Reviewed"} if k=="review" else {"approved":False,"approver":"director","decision_id":"SPECIAL-762"}
 return p
class Stage33Tests(unittest.TestCase):
 def test_complete_package(self):
  r=build_package(payload(),animation_sha256="a"*64); self.assertEqual(r["validation_issues"],[]); self.assertEqual(r["source_items"],list(range(745,763)))
 def test_missing_water_animation(self):
  p=payload(); p.pop("water_animation"); self.assertTrue(any(x.source_number==752 for x in validate(p)))
 def test_failed_interaction_blocks_approval(self):
  p=payload(); p["special_animation_approval"]["approved"]=True; p["character_special_element_interaction_review"]["result"]="fail"; self.assertTrue(any(x["code"]=="INVALID" or x["code"]=="INTERACTION_GATE_FAILED" for x in validate(p)))
if __name__=="__main__": unittest.main()
