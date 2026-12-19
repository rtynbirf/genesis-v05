import unittest
from GENESIS.production.stages.stage_51_audio_technical_qc import FIELDS,build_package,validate
def sample():
 return {field:{"ITEM-01":{"artifact_id":field,"uri":"stage/51/"+field,"description":field,"version":"1"}} for _,field,_ in FIELDS}
class Stage51Tests(unittest.TestCase):
 def test_complete_source_coverage(self):
  result=build_package(sample(),upstream_sha256="a"*64)
  self.assertEqual(result["validation_issues"],[])
  self.assertEqual(result["source_items"],list(range(1137,1157)))
 def test_missing_check_detected(self):
  payload=sample(); payload.pop(FIELDS[0][1])
  self.assertTrue(any(x["code"]=="MISSING" for x in validate(payload)))
 def test_bad_upstream_hash(self):
  result=build_package(sample(),upstream_sha256="bad")
  self.assertTrue(any(x["code"] == "INVALID_UPSTREAM_HASH" for x in result["validation_issues"]))
if __name__=="__main__": unittest.main()
