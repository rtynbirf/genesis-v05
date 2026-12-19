import unittest
from GENESIS.production.stages.stage_38_render_preparation import build_package,validate,FIELDS
def payload():
 p={}
 for n,f,k in FIELDS: p[f]={"ITEM-01":{"artifact_id":f,"uri":"stage/38/"+f,"description":f,"version":"1"}} if k=="artifact" else {"result":"pass","reviewer":"pipeline lead","notes":"Reviewed"} if k=="review" else {"approved":False,"approver":"director","decision_id":"S38"}
 return p
class Stage38Tests(unittest.TestCase):
 def test_valid_package(self):
  r=build_package(payload(),upstream_sha256="a"*64); self.assertEqual(r["validation_issues"],[])
 def test_missing_field(self):
  p=payload(); p.pop(FIELDS[0][1]); self.assertTrue(any(x["code"]=="MISSING" for x in validate(p)))
 def test_invalid_hash(self):
  r=build_package(payload(),upstream_sha256="bad"); self.assertTrue(any(x["code"] == "INVALID_UPSTREAM_HASH" for x in r["validation_issues"]))
if __name__=="__main__": unittest.main()
