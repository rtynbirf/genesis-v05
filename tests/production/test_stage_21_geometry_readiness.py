import unittest
from GENESIS.production.stages.stage_21_geometry_readiness import build_geometry_package,validate_geometry
def art(i): return {"artifact_id":i,"uri":"geo/"+i,"description":i,"version":"1"}
def payload():
 p={"uv_layouts":{"CHAR-01":art("UV-01")},"uv_space_optimization":{"CHAR-01":art("UV-OPT")},"texture_coordinates":{"CHAR-01":art("TEXCOORD")},"technical_reports":{"CHAR-01":art("REPORT")},"lod_assets":{},"approval":{"approved":False,"approver":"TD lead","decision_id":"GEO-497"}}
 for f in ("mesh_density_review","uv_island_review","uv_overlap_review","deformation_suitability_review","subdivision_geometry_review","subdivision_surface_review","detail_level_review"): p[f]={"result":"pass","reviewer":"TD lead","notes":"Validated"}
 return p
class Stage21Tests(unittest.TestCase):
 def test_complete_geometry_package(self):
  r=build_geometry_package(payload(),model_package_sha256="a"*64,asset_registry_sha256="b"*64)
  self.assertEqual(r["validation_issues"],[]); self.assertEqual(r["status"],"HUMAN_APPROVAL_REQUIRED"); self.assertEqual(r["source_items"],list(range(485,498)))
 def test_uv_overlap_review_failure_blocks(self):
  p=payload(); p["uv_overlap_review"]["result"]="fail"
  self.assertTrue(any(x["code"]=="REVIEW_FAILED" for x in validate_geometry(p)))
 def test_lod_optional(self):
  p=payload(); p.pop("lod_assets")
  self.assertFalse(any(x.field=="lod_assets" for x in validate_geometry(p)))
if __name__=="__main__": unittest.main()
