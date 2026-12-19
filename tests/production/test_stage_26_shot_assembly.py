import unittest
from GENESIS.production.stages.stage_26_shot_assembly import build_shot_assembly,validate_shot_assembly
def art(i): return {"artifact_id":i,"uri":"shot/"+i,"description":i,"version":"1"}
def payload():
 p={"shot_id":"SH010","frame_rate":24,"frame_range":{"start":1,"end":120},"timecode_map":{"action":12.5},"resolution":{"width":1280,"height":720},"approval":{"approved":False,"approver":"supervisor","decision_id":"SHOT-607"}}
 for f in ("shot_file_structure","imported_assets","character_connections","prop_connections","environment_connections","camera_connections","audio_connections","shot_assembly"): p[f]={"main":art(f)}
 for f in ("units_review","color_space_review","asset_links_review","dependency_review","scene_integrity_review"): p[f]={"result":"pass","reviewer":"pipeline TD","notes":"Validated"}
 return p
class Stage26Tests(unittest.TestCase):
 def test_valid_shot_assembly(self):
  r=build_shot_assembly(payload(),layout_sha256="a"*64,animation_ready_sha256="b"*64,asset_registry_sha256="c"*64,audio_package_sha256="d"*64)
  self.assertEqual(r["validation_issues"],[]); self.assertEqual(r["source_items"],list(range(589,608))); self.assertEqual(r["status"],"HUMAN_APPROVAL_REQUIRED")
 def test_invalid_frame_range(self):
  p=payload(); p["frame_range"]={"start":120,"end":1}
  self.assertTrue(any(x.field=="frame_range" for x in validate_shot_assembly(p)))
 def test_scene_review_failure_blocks_approval(self):
  p=payload(); p["approval"]["approved"]=True; p["scene_integrity_review"]["result"]="fail"
  self.assertTrue(any(x["code"]=="INVALID" or x["code"]=="SCENE_GATE_FAILED" for x in validate_shot_assembly(p)))
if __name__=="__main__": unittest.main()
