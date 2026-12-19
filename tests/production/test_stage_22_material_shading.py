import unittest
from GENESIS.production.stages.stage_22_material_shading import build_shading_package,validate_shading,FIELDS
def art(i): return {"artifact_id":i,"uri":"lookdev/"+i,"description":i,"version":"1"}
def payload():
 p={}
 for n,f,k in FIELDS:
  if k=="artifact": p[f]=art(f)
  elif k=="artifact_map": p[f]={"MAT-01":art(f)}
  elif k=="map": p[f]={"MAT-01":{"roughness":0.5}}
  elif k=="review": p[f]={"result":"pass","reviewer":"lookdev lead","notes":"Reviewed under key/fill/back lighting"}
  else: p[f]={"approved":False,"approver":"art director","decision_id":"LOOK-521"}
 return p
class Stage22Tests(unittest.TestCase):
 def test_package_complete(self):
  r=build_shading_package(payload(),geometry_sha256="a"*64,visual_bible_sha256="b"*64,asset_registry_sha256="c"*64)
  self.assertEqual(r["validation_issues"],[]); self.assertEqual(r["status"],"HUMAN_APPROVAL_REQUIRED"); self.assertEqual(r["source_items"],list(range(498,522)))
 def test_style_failure_blocks(self):
  p=payload(); p["style_compliance_review"]["result"]="fail"
  self.assertTrue(any(x["code"]=="REVIEW_FAILED" for x in validate_shading(p)))
 def test_missing_shader_detected(self):
  p=payload(); p.pop("shaders")
  self.assertTrue(any(x.source_number==509 for x in validate_shading(p)))
if __name__=="__main__": unittest.main()
