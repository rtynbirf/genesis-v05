import unittest
from GENESIS.production.stages.stage_29_blocking import build_blocking_package,validate_blocking,FIELDS
def art(i): return {"artifact_id":i,"uri":"blocking/"+i,"description":i,"version":"1"}
def payload():
 p={}
 for n,f,k in FIELDS: p[f]={"SHOT-01":art(f)} if k=="artifact_map" else {"result":"pass","reviewer":"animation director","notes":"Reviewed"} if k=="review" else {"approved":False,"approver":"director","decision_id":"BLOCK-668"}
 return p
class Stage29Tests(unittest.TestCase):
 def test_complete_blocking_package(self):
  r=build_blocking_package(payload(),acting_sha256="a"*64,layout_sha256="b"*64,dialogue_sha256="c"*64,shot_assembly_sha256="d"*64)
  self.assertEqual(r["validation_issues"],[]); self.assertEqual(r["source_items"],list(range(646,669)))
 def test_missing_timing_detected(self):
  p=payload(); p.pop("timing")
  self.assertTrue(any(x.source_number==656 for x in validate_blocking(p)))
 def test_dialogue_sync_failure_blocks_approval(self):
  p=payload(); p["blocking_approval"]["approved"]=True; p["dialogue_sync_review"]["result"]="fail"
  self.assertTrue(any(x["code"]=="INVALID" or x["code"]=="BLOCKING_GATE_FAILED" for x in validate_blocking(p)))
if __name__=="__main__": unittest.main()
