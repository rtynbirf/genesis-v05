import unittest
from GENESIS.production.stages.stage_55_defect_correction import FIELDS,build_package,validate
def sample():
 p={}
 for _,field,kind in FIELDS:
  p[field]=({"result":"pass","reviewer":"authorized lead","notes":"Verified"} if kind=="review" else {"ITEM-01":{"artifact_id":field,"uri":"stage/55/"+field,"description":field,"version":"1"}})
 return p
class Stage55Tests(unittest.TestCase):
 def test_all_source_items_covered(self):
  r=build_package(sample(),upstream_sha256="a"*64)
  self.assertEqual(r["validation_issues"],[])
  self.assertEqual(r["source_items"],list(range(1219,1237)))
 def test_missing_input_blocks(self):
  p=sample(); p.pop(FIELDS[0][1])
  self.assertTrue(any(x["code"]=="MISSING" for x in validate(p)))
 def test_bad_lineage_hash_blocks(self):
  r=build_package(sample(),upstream_sha256="bad")
  self.assertTrue(any(x["code"] == "INVALID_UPSTREAM_HASH" for x in r["validation_issues"]))
if __name__=="__main__": unittest.main()
