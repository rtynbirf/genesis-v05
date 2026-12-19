import unittest
from GENESIS.production.stages.stage_45_dialogue_master import FIELDS,build_package,validate
def sample():
 p={}
 for _,field,kind in FIELDS:
  p[field]=({"ASSET-01":{"artifact_id":field,"uri":"stage/45/"+field,"description":field,"version":"1"}} if kind=="artifact" else {"result":"pass","reviewer":"sound lead","notes":"Reviewed"} if kind=="review" else {"approved":False,"approver":"director","decision_id":"STAGE-45"})
 return p
class Stage45Tests(unittest.TestCase):
 def test_complete_source_coverage(self):
  result=build_package(sample(),upstream_sha256="a"*64)
  self.assertEqual(result["validation_issues"],[])
  self.assertEqual(result["source_items"],list(range(1006,1021)))
 def test_missing_item_detected(self):
  payload=sample(); payload.pop(FIELDS[0][1])
  self.assertTrue(any(x["code"]=="MISSING" for x in validate(payload)))
 def test_bad_upstream_hash_rejected(self):
  result=build_package(sample(),upstream_sha256="bad")
  self.assertTrue(any(x["code"] == "INVALID_UPSTREAM_HASH" for x in result["validation_issues"]))
if __name__=="__main__": unittest.main()
