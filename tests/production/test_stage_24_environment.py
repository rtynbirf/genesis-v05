import unittest
from GENESIS.production.stages.stage_24_environment import build_environment_package,validate_environment,FIELDS
def art(i): return {"artifact_id":i,"uri":"env/"+i,"description":i,"version":"1"}
def payload():
 p={}
 for n,f,k in FIELDS:
  if k=="artifact_map": p[f]={"ENV-01":art(f)}
  elif k=="review": p[f]={"result":"pass","reviewer":"environment lead","notes":"Reviewed in camera and lighting context"}
  else: p[f]={"approved":False,"approver":"art director","decision_id":"ENV-574"}
 return p
class Stage24Tests(unittest.TestCase):
 def test_complete_environment_package(self):
  r=build_environment_package(payload(),asset_registry_sha256="a"*64,previs_sha256="b"*64,visual_bible_sha256="c"*64)
  self.assertEqual(r["validation_issues"],[]); self.assertEqual(r["status"],"HUMAN_APPROVAL_REQUIRED"); self.assertEqual(r["source_items"],list(range(556,575)))
 def test_camera_navigation_review_required(self):
  p=payload(); p.pop("camera_navigation_review")
  self.assertTrue(any(x.source_number==570 for x in validate_environment(p)))
 def test_character_compatibility_failure_blocks_approval(self):
  p=payload(); p["approval"]["approved"]=True; p["character_compatibility_review"]["result"]="fail"
  self.assertTrue(any(x["code"]=="INVALID" or x["code"]=="REVIEW_GATE_FAILED" for x in validate_environment(p)))
if __name__=="__main__": unittest.main()
