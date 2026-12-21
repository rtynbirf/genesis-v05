import importlib.util,sys,unittest
from pathlib import Path
S=importlib.util.spec_from_file_location("item043",Path(__file__).with_name("item_043_physics_materials.py"));M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
def brief():
 return {"project_id":"P1","review_completed":True,"team_member_ids":["artist","lead"],"scope":{"application":"VFX reference","visual_style":"stylized realism","target_platform":"feature animation"},"sources":[{"source_id":"SRC1","title":"Material lab notes","creator":"Research team","source_url":"https://example.org/materials","source_type":"lab notes","published_at":"2026-01","accessed_at":"2026-02","rights_status":"cleared","permitted_use":"internal_reference","reviewer_id":"lead","limitations":["illustrative test record"]}],"materials":[{"material_id":"MAT1","source_id":"SRC1","name":"Generic water","material_kind":"liquid","state_and_conditions":"ambient; conditions unspecified","physical_properties":"not quantified","response_to_forces":"flows under gravity","surface_and_optical_properties":"reflective highlights","thermal_properties":"not measured","variation_factors":["temperature"],"evidence_type":"documented","confidence":"low","production_translation":"layered flow simulation","limitations":"No numeric constants supplied"}],"phenomena":[{"phenomenon_id":"PH1","source_id":"SRC1","name":"Illustrative falling droplets","phenomenon_type":"rain","initial_conditions":"droplets released above ground","driving_forces":"gravity and air resistance","process_description":"droplets descend and interact with surfaces","temporal_profile":"continuous","spatial_scale":"small-scale close-up","measurable_parameters":["droplet diameter (unit to be sourced)"],"visual_cues":["streaks","splash crowns"],"interactions":["surface impact"],"evidence_type":"observed","confidence":"medium","production_translation":["vary droplet scale and timing"],"safety_constraints":["synthetic example only"]}],"open_questions":[]}
class Tests(unittest.TestCase):
 def test_ready(self):self.assertEqual(M.compile_physics_research(brief())["status"],"READY_FOR_APPROVAL")
 def test_hash_stable(self):self.assertEqual(M.compile_physics_research(brief())["physics_research_sha256"],M.compile_physics_research(brief())["physics_research_sha256"])
 def test_hash_length(self):self.assertEqual(len(M.compile_physics_research(brief())["physics_research_sha256"]),64)
 def test_no_source(self):
  d=brief();d["sources"]=[];d["materials"]=[];d["phenomena"]=[];self.assertIn("sources",M.compile_physics_research(d)["gaps"])
 def test_no_research_records(self):
  d=brief();d["materials"]=[];d["phenomena"]=[];self.assertIn("research_records",M.compile_physics_research(d)["gaps"])
 def test_review_gate(self):
  d=brief();d["review_completed"]=False;self.assertIn("review_completed",M.compile_physics_research(d)["gaps"])
 def test_unknown_rights(self):
  d=brief();d["sources"][0]["rights_status"]="unknown";self.assertIn("rights_review",M.compile_physics_research(d)["gaps"])
 def test_pending_rights(self):
  d=brief();d["sources"][0]["rights_status"]="permission_pending";self.assertIn("rights_review",M.compile_physics_research(d)["gaps"])
 def test_restricted_production(self):
  d=brief();d["sources"][0].update(rights_status="restricted",permitted_use="production")
  with self.assertRaises(ValueError):M.compile_physics_research(d)
 def test_bad_url(self):
  d=brief();d["sources"][0]["source_url"]="bad"
  with self.assertRaises(ValueError):M.compile_physics_research(d)
 def test_duplicate_source(self):
  d=brief();d["sources"].append(dict(d["sources"][0]))
  with self.assertRaises(ValueError):M.compile_physics_research(d)
 def test_material_source_integrity(self):
  d=brief();d["materials"][0]["source_id"]="missing"
  with self.assertRaises(ValueError):M.compile_physics_research(d)
 def test_phenomenon_source_integrity(self):
  d=brief();d["phenomena"][0]["source_id"]="missing"
  with self.assertRaises(ValueError):M.compile_physics_research(d)
 def test_invalid_material_kind(self):
  d=brief();d["materials"][0]["material_kind"]="unobtainium"
  with self.assertRaises(ValueError):M.compile_physics_research(d)
 def test_invalid_phenomenon(self):
  d=brief();d["phenomena"][0]["phenomenon_type"]="magic"
  with self.assertRaises(ValueError):M.compile_physics_research(d)
 def test_hypothesis_high_confidence(self):
  d=brief();d["materials"][0].update(evidence_type="hypothesis",confidence="high")
  with self.assertRaises(ValueError):M.compile_physics_research(d)
 def test_unknown_high_confidence(self):
  d=brief();d["phenomena"][0].update(evidence_type="unknown",confidence="high")
  with self.assertRaises(ValueError):M.compile_physics_research(d)
 def test_hypothesis_open(self):
  d=brief();d["materials"][0].update(evidence_type="hypothesis",confidence="low")
  self.assertEqual(M.compile_physics_research(d)["status"],"OPEN_ANALYSIS")
 def test_reviewer_team(self):
  d=brief();d["sources"][0]["reviewer_id"]="stranger"
  with self.assertRaises(ValueError):M.compile_physics_research(d)
 def test_questions_open(self):
  d=brief();d["open_questions"]=["Measure viscosity under specified temperature."]
  self.assertEqual(M.compile_physics_research(d)["status"],"OPEN_ANALYSIS")
 def test_approval_locks(self):
  d=brief();d["decision"]={"status":"APPROVED","approved_by":"lead","approved_at":"2026-12-20"}
  self.assertEqual(M.compile_physics_research(d)["status"],"LOCKED")
 def test_approval_identity(self):
  d=brief();d["decision"]={"status":"APPROVED","approved_by":"outsider","approved_at":"2026-12-20"}
  with self.assertRaises(ValueError):M.compile_physics_research(d)
 def test_unknown_fields(self):
  d=brief();d["extra"]=1
  with self.assertRaises(ValueError):M.compile_physics_research(d)
if __name__=="__main__":unittest.main()
