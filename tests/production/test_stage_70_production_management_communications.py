import unittest
from GENESIS.production.stages.stage_70_production_management_communications import FIELDS,build_package,validate
def sample():
 return {f:{"ITEM-01":{"artifact_id":f,"uri":"stage/70/"+f,"description":f,"version":"1"}} for _,f in FIELDS}
class Stage70Tests(unittest.TestCase):
 def test_source_coverage(self):
  r=build_package(sample(),upstream_sha256="a"*64)
  self.assertEqual(r["validation_issues"],[])
  self.assertEqual(r["source_items"],list(range(1521,1547)))
 def test_missing_input_blocks(self):
  p=sample(); p.pop(FIELDS[0][1])
  self.assertTrue(any(x["code"]=="MISSING" for x in validate(p)))
 def test_bad_lineage_hash_blocks(self):
  r=build_package(sample(),upstream_sha256="bad")
  self.assertTrue(any(x["code"] == "INVALID_UPSTREAM_HASH" for x in r["validation_issues"]))
if __name__=="__main__": unittest.main()
