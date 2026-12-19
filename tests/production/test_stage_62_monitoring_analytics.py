import unittest
from GENESIS.production.stages.stage_62_monitoring_analytics import FIELDS,build_package,validate
def sample():
 return {f:{"ITEM-01":{"artifact_id":f,"uri":"stage/62/"+f,"description":f,"version":"1"}} for _,f in FIELDS}
class Stage62Tests(unittest.TestCase):
 def test_complete_source_coverage(self):
  r=build_package(sample(),upstream_sha256="a"*64)
  self.assertEqual(r["validation_issues"],[])
  self.assertEqual(r["source_items"],list(range(1347,1363)))
 def test_missing_source_item_blocks(self):
  p=sample(); p.pop(FIELDS[0][1])
  self.assertTrue(any(x["code"]=="MISSING" for x in validate(p)))
 def test_invalid_lineage_hash_blocks(self):
  r=build_package(sample(),upstream_sha256="bad")
  self.assertTrue(any(x["code"] == "INVALID_UPSTREAM_HASH" for x in r["validation_issues"]))
if __name__=="__main__": unittest.main()
