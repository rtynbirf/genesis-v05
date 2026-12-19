import unittest
from GENESIS.production.stages.stage_25_animation_readiness import build_animation_ready_package,validate_animation_readiness,FIELDS
def art(i): return {"artifact_id":i,"uri":"ready/"+i,"description":i,"version":"1"}
def payload():
 p={}
 for n,f,k in FIELDS:
  p[f]={"CHAR-01":art(f)} if k=="artifact_map" else {"result":"pass","reviewer":"animation lead","notes":"Validated"} if k=="review" else {"approved":False,"approver":"animation director","decision_id":"READY-588"}
 return p
class Stage25Tests(unittest.TestCase):
 def test_package_ready_for_approval(self):
  r=build_animation_ready_package(payload(),rig_sha256="a"*64,model_sha256="b"*64,character_identity_sha256="c"*64,environment_sha256="d"*64)
  self.assertEqual(r["validation_issues"],[]); self.assertEqual(r["source_items"],list(range(575,589))); self.assertEqual(r["status"],"HUMAN_APPROVAL_REQUIRED")
 def test_identity_failure_blocks_approval(self):
  p=payload(); p["approval"]["approved"]=True; p["character_identity"]["result"]="fail"
  self.assertTrue(any(x["code"]=="INVALID" or x["code"]=="READINESS_GATE_FAILED" for x in validate_animation_readiness(p)))
 def test_missing_animation_ready_asset(self):
  p=payload(); p.pop("animation_ready_asset")
  self.assertTrue(any(x.source_number==587 for x in validate_animation_readiness(p)))
if __name__=="__main__": unittest.main()
