import unittest
from GENESIS.production.stages.stage_42_picture_editing import build_package,validate,FIELDS
def payload():
 p={}
 for n,f,k in FIELDS: p[f]={"ITEM-01":{"artifact_id":f,"uri":"stage/42/"+f,"description":f,"version":"1"}} if k=="artifact" else {"result":"pass","reviewer":"editorial lead","notes":"Reviewed"} if k=="review" else {"approved":False,"approver":"director","decision_id":"PICTURE-LOCK-960"}
 return p
class Stage42Tests(unittest.TestCase):
 def test_valid_package(self):
  r=build_package(payload(),upstream_sha256="a"*64); self.assertEqual(r["validation_issues"],[]); self.assertEqual(r["source_items"],list(range(944,961)))
 def test_missing_screen_axis_review(self):
  p=payload(); p.pop("screen_axis_review"); self.assertTrue(any(x.source_number==955 for x in validate(p)))
 def test_approval_requires_all_reviews(self):
  p=payload(); p["picture_edit_approval"]["approved"]=True; p["animatic_compliance_review"]["result"]="fail"; self.assertTrue(any(x["code"]=="INVALID" or x["code"]=="REVIEW_GATE_FAILED" for x in validate(p)))
 def test_invalid_hash(self):
  r=build_package(payload(),upstream_sha256="bad"); self.assertTrue(any(x["code"] == "INVALID_UPSTREAM_HASH" for x in r["validation_issues"]))
if __name__=="__main__": unittest.main()
