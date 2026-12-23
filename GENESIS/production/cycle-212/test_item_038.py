import importlib.util,sys,unittest
from pathlib import Path
S=importlib.util.spec_from_file_location("item038",Path(__file__).with_name("item_038_technology_assessment.py")); M=importlib.util.module_from_spec(S); sys.modules[S.name]=M; S.loader.exec_module(M)
def brief(**kw):
 d={"project_id":"GENESIS-TECH-001","review_completed":True,"team_member_ids":["td","producer"],"production_context":{"format":"2D/3D hybrid short","target_resolution":"4K master","frame_rate":"24 fps","delivery_platforms":["festival","web"],"pipeline_constraints":["OpenEXR interchange"],"budget_band":"medium","schedule_constraints":["12-month delivery"]},"sources":[{"source_id":"S1","title":"Pipeline evaluation","source_type":"internal_test","reference":"https://example.org/test","published_at":"2026-01","access_status":"available","limitations":["Single pilot sequence"],"reviewed_by":"td"}],"technologies":[{"technology_id":"T1","name":"Real-time rendering","category":"rendering","maturity":"production_ready","use_case":"Look development and previs","capabilities":["Interactive lighting","Fast iteration"],"requirements":["GPU workstations","Validated asset pipeline"],"integration_effort":"medium","cost_band":"medium","performance_impact":"high","quality_impact":"medium","risks":["Hardware variability"],"limitations":["Final quality requires shot validation"],"evidence_ids":["S1"],"owner_id":"td","recommendation":"Run a representative sequence pilot"}]}
 d.update(kw); return d
class Tests(unittest.TestCase):
 def test_ready(self): self.assertEqual(M.compile_technology_assessment(brief())["status"],"READY_FOR_APPROVAL")
 def test_unreviewed_needs_input(self): self.assertEqual(M.compile_technology_assessment(brief(review_completed=False))["status"],"NEEDS_INPUT")
 def test_emerging_opens_analysis(self):
  d=brief(); d["technologies"][0]["maturity"]="emerging"; self.assertEqual(M.compile_technology_assessment(d)["status"],"OPEN_ANALYSIS")
 def test_unknown_cost_opens_analysis(self):
  d=brief(); d["technologies"][0]["cost_band"]="unknown"; self.assertEqual(M.compile_technology_assessment(d)["status"],"OPEN_ANALYSIS")
 def test_mature_requires_evidence(self):
  d=brief(); d["technologies"][0]["evidence_ids"]=[]
  with self.assertRaises(ValueError): M.compile_technology_assessment(d)
 def test_unavailable_evidence_rejected(self):
  d=brief(); d["sources"][0]["access_status"]="restricted"
  with self.assertRaises(ValueError): M.compile_technology_assessment(d)
 def test_owner_roster(self):
  d=brief(); d["technologies"][0]["owner_id"]="unknown"
  with self.assertRaises(ValueError): M.compile_technology_assessment(d)
 def test_reviewer_roster(self):
  d=brief(); d["sources"][0]["reviewed_by"]="unknown"
  with self.assertRaises(ValueError): M.compile_technology_assessment(d)
 def test_invalid_category(self):
  d=brief(); d["technologies"][0]["category"]="magic"
  with self.assertRaises(ValueError): M.compile_technology_assessment(d)
 def test_invalid_maturity(self):
  d=brief(); d["technologies"][0]["maturity"]="guaranteed"
  with self.assertRaises(ValueError): M.compile_technology_assessment(d)
 def test_duplicate_technology(self):
  d=brief(); d["technologies"].append(dict(d["technologies"][0]))
  with self.assertRaises(ValueError): M.compile_technology_assessment(d)
 def test_duplicate_source(self):
  d=brief(); d["sources"].append(dict(d["sources"][0]))
  with self.assertRaises(ValueError): M.compile_technology_assessment(d)
 def test_unknown_evidence_reference(self):
  d=brief(); d["technologies"][0]["evidence_ids"]=["missing"]
  with self.assertRaises(ValueError): M.compile_technology_assessment(d)
 def test_invalid_impact(self):
  d=brief(); d["technologies"][0]["quality_impact"]="excellent"
  with self.assertRaises(ValueError): M.compile_technology_assessment(d)
 def test_unknown_fields_rejected(self):
  with self.assertRaises(ValueError): M.compile_technology_assessment(brief(extra=True))
 def test_human_approval_locks(self):
  d=brief(); d["decision"]={"status":"APPROVED","approved_by":"producer","approved_at":"2026-12-20"}
  self.assertEqual(M.compile_technology_assessment(d)["status"],"LOCKED")
 def test_cannot_approve_open(self):
  d=brief(); d["technologies"][0]["maturity"]="experimental"; d["decision"]={"status":"APPROVED","approved_by":"producer","approved_at":"2026-12-20"}
  with self.assertRaises(ValueError): M.compile_technology_assessment(d)
 def test_deterministic_hash(self): self.assertEqual(M.compile_technology_assessment(brief())["technology_assessment_sha256"],M.compile_technology_assessment(brief())["technology_assessment_sha256"])

 def test_proven_requires_two_sources(self):
  d=brief(); d["technologies"][0]["maturity"]="proven"
  with self.assertRaises(ValueError): M.compile_technology_assessment(d)
 def test_proven_with_two_sources(self):
  d=brief(); d["technologies"][0]["maturity"]="proven"
  d["sources"].append({"source_id":"S2","title":"Independent production pilot","source_type":"independent_test","reference":"https://example.org/pilot","published_at":"2026-03","access_status":"available","limitations":["One validated sequence"],"reviewed_by":"td"})
  d["technologies"][0]["evidence_ids"]=["S1","S2"]
  self.assertEqual(M.compile_technology_assessment(d)["status"],"READY_FOR_APPROVAL")
 def test_source_metadata_required(self):
  d=brief(); d["sources"][0]["published_at"]=""
  with self.assertRaises(ValueError): M.compile_technology_assessment(d)
 def test_source_limitations_required(self):
  d=brief(); d["sources"][0]["limitations"]=[]
  with self.assertRaises(ValueError): M.compile_technology_assessment(d)
 def test_technology_risks_required(self):
  d=brief(); d["technologies"][0]["risks"]=[]
  with self.assertRaises(ValueError): M.compile_technology_assessment(d)
 def test_technology_limitations_required(self):
  d=brief(); d["technologies"][0]["limitations"]=[]
  with self.assertRaises(ValueError): M.compile_technology_assessment(d)
if __name__=="__main__": unittest.main()
