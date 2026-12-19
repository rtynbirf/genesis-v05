import unittest
from GENESIS.production.stages.stage_58_localization_adaptation import FIELDS,build_package,validate
def sample():
 return {f:({"result":"pass","reviewer":"authorized lead","notes":"Verified"} if k=="review" else {"ITEM-01":{"artifact_id":f,"uri":"stage/58/"+f,"description":f,"version":"1"}}) for _,f,k in FIELDS}
class Stage58Tests(unittest.TestCase):
 def test_source_coverage(self):
  r=build_package(sample(),upstream_sha256="a"*64); self.assertEqual(r["validation_issues"],[]); self.assertEqual(r["source_items"],list(range(1277,1291)))
 def test_missing_input(self):
  p=sample(); p.pop(FIELDS[0][1]); self.assertTrue(any(x["code"]=="MISSING" for x in validate(p)))
 def test_bad_hash(self):
  r=build_package(sample(),upstream_sha256="bad"); self.assertTrue(any(x["code"] == "INVALID_UPSTREAM_HASH" for x in r["validation_issues"]))
if __name__=="__main__": unittest.main()
