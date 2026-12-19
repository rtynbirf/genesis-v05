import unittest
from GENESIS.production.stages.stage_48_final_picture_audio_assembly import FIELDS,build_package,validate
def sample():
 p={}
 for _,field,kind in FIELDS:
  p[field]=({"ITEM-01":{"artifact_id":field,"uri":"stage/48/"+field,"description":field,"version":"1"}} if kind=="artifact" else {"result":"pass","reviewer":"post-production lead","notes":"Reviewed"} if kind=="review" else {"approved":False,"approver":"director","decision_id":"STAGE-48"})
 return p
class Stage48Tests(unittest.TestCase):
 def test_complete_source_coverage(self):
  result=build_package(sample(),upstream_sha256="a"*64)
  self.assertEqual(result["validation_issues"],[])
  self.assertEqual(result["source_items"],list(range(1068,1086)))
 def test_missing_source_item(self):
  payload=sample(); payload.pop(FIELDS[0][1])
  self.assertTrue(any(x["code"]=="MISSING" for x in validate(payload)))
 def test_invalid_upstream_hash(self):
  result=build_package(sample(),upstream_sha256="bad")
  self.assertTrue(any(x["code"] == "INVALID_UPSTREAM_HASH" for x in result["validation_issues"]))
if __name__=="__main__": unittest.main()
