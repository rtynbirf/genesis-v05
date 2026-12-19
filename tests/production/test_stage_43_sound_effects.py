import unittest
from GENESIS.production.stages.stage_43_sound_effects import FIELDS,build_package,validate
def sample():
 p={}
 for _,field,kind in FIELDS:
  p[field]=({"ASSET-01":{"artifact_id":field,"uri":"stage/43/"+field,"description":field,"version":"1"}} if kind=="artifact" else {"result":"pass","reviewer":"sound lead","notes":"Reviewed"} if kind=="review" else {"approved":False,"approver":"director","decision_id":"STAGE-43"})
 return p
class Stage43Tests(unittest.TestCase):
 def test_complete_source_coverage(self):
  result=build_package(sample(),upstream_sha256="a"*64)
  self.assertEqual(result["validation_issues"],[])
  self.assertEqual(result["source_items"],list(range(961,985)))
 def test_missing_item_detected(self):
  payload=sample(); payload.pop(FIELDS[0][1])
  self.assertTrue(any(x["code"]=="MISSING" for x in validate(payload)))
 def test_bad_upstream_hash_rejected(self):
  result=build_package(sample(),upstream_sha256="bad")
  self.assertTrue(any(x["code"] == "INVALID_UPSTREAM_HASH" for x in result["validation_issues"]))
if __name__=="__main__": unittest.main()
