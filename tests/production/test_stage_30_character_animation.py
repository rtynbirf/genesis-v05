import unittest
from GENESIS.production.stages.stage_30_character_animation import build_package,validate,FIELDS
def payload():
 p={}
 for n,f,k in FIELDS:
  p[f]={"SHOT-01":{"artifact_id":f,"uri":"stage/30/"+f,"description":f,"version":"1"}} if k=="artifact" else {"result":"pass","reviewer":"animation lead","notes":"Reviewed"} if k=="review" else {"approved":False,"approver":"director","decision_id":"STAGE-30"}
 return p
class Stage30Tests(unittest.TestCase):
 def test_complete_package(self):
  r=build_package(payload(),upstream_sha256="a"*64)
  self.assertEqual(r["validation_issues"],[]); self.assertEqual(r["source_items"],list(range(669,706)))
 def test_missing_source_item(self):
  p=payload(); p.pop(FIELDS[0][1]); self.assertTrue(any(x["code"]=="MISSING" for x in validate(p)))
 def test_invalid_upstream_hash(self):
  r=build_package(payload(),upstream_sha256="bad"); self.assertTrue(any(x["code"] == "INVALID_UPSTREAM_HASH" for x in r["validation_issues"]))
if __name__=="__main__": unittest.main()
