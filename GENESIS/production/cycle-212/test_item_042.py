import importlib.util,sys,unittest
from pathlib import Path
S=importlib.util.spec_from_file_location("item042",Path(__file__).with_name("item_042_anatomy_biomechanics.py"));M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
def brief():
 return {"project_id":"P1","review_completed":True,"team_member_ids":["artist","lead"],"scope":{"application":"character design","stylization_level":"stylized","subjects":["adult human"]},"sources":[{"source_id":"SRC1","title":"Anatomy field notes","creator":"Research team","source_url":"https://example.org/anatomy","source_type":"reference notes","published_at":"2026-01","accessed_at":"2026-02","rights_status":"cleared","permitted_use":"internal_reference","reviewer_id":"lead","limitations":["illustrative sample"]}],"profiles":[{"profile_id":"AN1","source_id":"SRC1","subject_kind":"human","subject_name":"Generic adult","anatomical_systems":["musculoskeletal"],"structures":["shoulder complex","upper limb"],"joint_or_linkage_model":"multi-axis shoulder articulation","range_of_motion":"Qualitative; consult source for measured values","load_and_force":"Not quantified","biomechanical_constraints":["joint limits","muscle leverage"],"variation_factors":["individual anatomy"],"evidence_type":"documented","confidence":"medium","production_translation":["preserve shoulder continuity"],"safety_notes":["not medical guidance"]}],"open_questions":[]}
class Tests(unittest.TestCase):
 def test_ready(self):self.assertEqual(M.compile_anatomy_research(brief())["status"],"READY_FOR_APPROVAL")
 def test_hash_stable(self):self.assertEqual(M.compile_anatomy_research(brief())["anatomy_research_sha256"],M.compile_anatomy_research(brief())["anatomy_research_sha256"])
 def test_hash_length(self):self.assertEqual(len(M.compile_anatomy_research(brief())["anatomy_research_sha256"]),64)
 def test_no_sources(self):
  d=brief();d["sources"]=[];d["profiles"]=[];self.assertIn("sources",M.compile_anatomy_research(d)["gaps"])
 def test_no_profiles(self):
  d=brief();d["profiles"]=[];self.assertIn("profiles",M.compile_anatomy_research(d)["gaps"])
 def test_review_required(self):
  d=brief();d["review_completed"]=False;self.assertIn("review_completed",M.compile_anatomy_research(d)["gaps"])
 def test_unknown_rights(self):
  d=brief();d["sources"][0]["rights_status"]="unknown";self.assertIn("rights_review",M.compile_anatomy_research(d)["gaps"])
 def test_pending_rights(self):
  d=brief();d["sources"][0]["rights_status"]="permission_pending";self.assertIn("rights_review",M.compile_anatomy_research(d)["gaps"])
 def test_restricted_production(self):
  d=brief();d["sources"][0].update(rights_status="restricted",permitted_use="production")
  with self.assertRaises(ValueError):M.compile_anatomy_research(d)
 def test_bad_url(self):
  d=brief();d["sources"][0]["source_url"]="bad"
  with self.assertRaises(ValueError):M.compile_anatomy_research(d)
 def test_duplicate_source(self):
  d=brief();d["sources"].append(dict(d["sources"][0]))
  with self.assertRaises(ValueError):M.compile_anatomy_research(d)
 def test_unknown_source(self):
  d=brief();d["profiles"][0]["source_id"]="missing"
  with self.assertRaises(ValueError):M.compile_anatomy_research(d)
 def test_invalid_kind(self):
  d=brief();d["profiles"][0]["subject_kind"]="imaginary"
  with self.assertRaises(ValueError):M.compile_anatomy_research(d)
 def test_hypothesis_high_confidence(self):
  d=brief();d["profiles"][0].update(evidence_type="hypothesis",confidence="high")
  with self.assertRaises(ValueError):M.compile_anatomy_research(d)
 def test_hypothesis_open(self):
  d=brief();d["profiles"][0].update(evidence_type="hypothesis",confidence="low")
  self.assertEqual(M.compile_anatomy_research(d)["status"],"OPEN_ANALYSIS")
 def test_unknown_high_confidence(self):
  d=brief();d["profiles"][0].update(evidence_type="unknown",confidence="high")
  with self.assertRaises(ValueError):M.compile_anatomy_research(d)
 def test_reviewer_team(self):
  d=brief();d["sources"][0]["reviewer_id"]="outsider"
  with self.assertRaises(ValueError):M.compile_anatomy_research(d)
 def test_questions_open(self):
  d=brief();d["open_questions"]=["Which age range is represented?"]
  self.assertEqual(M.compile_anatomy_research(d)["status"],"OPEN_ANALYSIS")
 def test_approval_locks(self):
  d=brief();d["decision"]={"status":"APPROVED","approved_by":"lead","approved_at":"2026-12-20"}
  self.assertEqual(M.compile_anatomy_research(d)["status"],"LOCKED")
 def test_approval_identity(self):
  d=brief();d["decision"]={"status":"APPROVED","approved_by":"outsider","approved_at":"2026-12-20"}
  with self.assertRaises(ValueError):M.compile_anatomy_research(d)
 def test_unknown_fields(self):
  d=brief();d["extra"]=1
  with self.assertRaises(ValueError):M.compile_anatomy_research(d)
if __name__=="__main__":unittest.main()
