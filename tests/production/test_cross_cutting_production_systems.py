import unittest
from GENESIS.production.stages.cross_cutting_production_systems import FIELDS,build_package,validate
def sample():
 return {f:{"SYSTEM-01":{"artifact_id":f,"uri":"cross-cutting/"+f,"description":f,"version":"1"}} for _,f in FIELDS}
class CrossCuttingSystemsTests(unittest.TestCase):
 def test_source_coverage(self):
  r=build_package(sample(),upstream_sha256="a"*64)
  self.assertEqual(r["validation_issues"],[])
  self.assertEqual(r["source_items"],list(range(1561,1586)))
  self.assertEqual(r["artifact_type"],"GENESIS_CROSS_CUTTING_SYSTEMS_PACKAGE")
 def test_missing_system_blocks(self):
  p=sample(); p.pop(FIELDS[0][1])
  self.assertTrue(any(x.code=="MISSING" for x in validate(p)))
 def test_bad_lineage_hash_blocks(self):
  r=build_package(sample(),upstream_sha256="bad")
  self.assertTrue(any(x["code"] == "INVALID_UPSTREAM_HASH" for x in r["validation_issues"]))
if __name__=="__main__": unittest.main()
