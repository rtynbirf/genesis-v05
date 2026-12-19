import unittest
from GENESIS.production.stages.stage_23_rigging import build_rig_package,validate_rig,FIELDS
def art(i): return {"artifact_id":i,"uri":"rig/"+i,"description":i,"version":"1"}
def payload():
 p={}
 for n,f,k in FIELDS:
  if k=="artifact_map": p[f]={"CHAR-01":art(f)}
  elif k=="review": p[f]={"result":"pass","reviewer":"rig lead","notes":"Passed automated and animator tests"}
  else: p[f]={"approved":False,"approver":"animation director","decision_id":"RIG-555"}
 return p
class Stage23Tests(unittest.TestCase):
 def test_complete_rig_package(self):
  r=build_rig_package(payload(),model_package_sha256="a"*64,geometry_sha256="b"*64,shading_sha256="c"*64,character_identity_sha256="d"*64)
  self.assertEqual(r["validation_issues"],[]); self.assertEqual(r["status"],"HUMAN_APPROVAL_REQUIRED"); self.assertEqual(r["source_items"],list(range(522,556)))
 def test_missing_animator_ui_detected(self):
  p=payload(); p.pop("animator_ui")
  self.assertTrue(any(x.source_number==548 for x in validate_rig(p)))
 def test_extreme_pose_failure_blocks_approval(self):
  p=payload(); p["approval"]["approved"]=True; p["extreme_pose_tests"]["result"]="fail"
  self.assertTrue(any(x["code"]=="INVALID" or x["code"]=="TEST_GATE_FAILED" for x in validate_rig(p)))
if __name__=="__main__": unittest.main()
