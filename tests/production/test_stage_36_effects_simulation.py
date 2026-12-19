import unittest
from GENESIS.production.stages.stage_36_effects_simulation import build_package,validate,FIELDS
def payload():
 p={}
 for n,f,k in FIELDS: p[f]={"ASSET-01":{"artifact_id":f,"uri":"stage/36/"+f,"description":f,"version":"1"}} if k=="artifact" else {"result":"pass","reviewer":"department lead","notes":"Reviewed"} if k=="review" else {"approved":False,"approver":"director","decision_id":"S36"}
 return p
class Stage36Tests(unittest.TestCase):
 def test_valid_package(self):
  r=build_package(payload(),upstream_sha256="a"*64); self.assertEqual(r["validation_issues"],[]); self.assertEqual(r["source_items"],list(range(805,833)))
 def test_missing_field(self):
  p=payload(); p.pop(FIELDS[0][1]); self.assertTrue(any(x["code"]=="MISSING" for x in validate(p)))
 def test_invalid_hash(self):
  r=build_package(payload(),upstream_sha256="bad"); self.assertTrue(any(x["code"] == "INVALID_UPSTREAM_HASH" for x in r["validation_issues"]))
if __name__=="__main__": unittest.main()
