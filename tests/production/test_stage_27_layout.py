import unittest
from GENESIS.production.stages.stage_27_layout import build_layout_package,validate_layout,FIELDS
def art(i): return {"artifact_id":i,"uri":"layout/"+i,"description":i,"version":"1"}
def payload():
 p={}
 for n,f,k in FIELDS:
  p[f]={"SHOT-01":art(f)} if k=="artifact_map" else {"result":"pass","reviewer":"director","notes":"Approved staging and action readability"} if k=="review" else {"approved":False,"approver":"director","decision_id":"LAYOUT-628"}
 return p
class Stage27Tests(unittest.TestCase):
 def test_complete_layout_package(self):
  r=build_layout_package(payload(),shot_assembly_sha256="a"*64,composition_sha256="b"*64,camera_sha256="c"*64,animatic_sha256="d"*64)
  self.assertEqual(r["validation_issues"],[]); self.assertEqual(r["source_items"],list(range(608,629))); self.assertEqual(r["status"],"HUMAN_APPROVAL_REQUIRED")
 def test_occlusion_artifact_required(self):
  p=payload(); p.pop("occlusion_map")
  self.assertTrue(any(x.source_number==621 for x in validate_layout(p)))
 def test_failed_staging_blocks_approval(self):
  p=payload(); p["layout_approval"]["approved"]=True; p["staging_review"]["result"]="fail"
  self.assertTrue(any(x["code"]=="INVALID" or x["code"]=="LAYOUT_GATE_FAILED" for x in validate_layout(p)))
if __name__=="__main__": unittest.main()
