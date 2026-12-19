import importlib.util,sys,unittest
from pathlib import Path
S=importlib.util.spec_from_file_location("item036",Path(__file__).with_name("item_036_competitive_projects.py"));M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
def brief(**kw):
 d={"project_id":"GENESIS-COMPETITIVE-PILOT","review_completed":True,"team_member_ids":["producer-01"],"target_profile":{"product_scope":"Short-form animation studio","target_segments":["digital audiences"],"geography":"EU","time_window":"2024-2026","strategic_questions":["Which production models are transferable?"]},
 "sources":[{"source_id":"SRC-01","title":"Official studio report","source_type":"official","reference":"https://example.org/report","access_status":"available","method":"Published report","scope":"One studio","limitations":["Self-reported; unaudited."]}],
 "projects":[{"project_id":"P-01","name":"Illustrative Studio","relationship":"reference_project","market":"Animation","positioning":"Premium short-form storytelling","offerings":"Animated shorts","audience":"As described by studio","distribution_channels":"Festival and online","business_model":"Not independently verified","team_model":"Small distributed team","production_model":"Pipeline-based production","technology_stack":"2D digital tools","partnerships":"Not stated","lifecycle":"Active during reported period","source_ids":["SRC-01"],"inclusion_rationale":"Comparable production scale."}],
 "dimensions":[{"dimension_id":"D-01","label":"Production model","evaluation_question":"How is work organized?","weight":1.0}],
 "observations":[{"observation_id":"O-01","project_id":"P-01","dimension_id":"D-01","statement":"The report describes a distributed team.","kind":"claim","metric_name":None,"metric_value":None,"metric_unit":None,"period":None,"evidence_ids":["SRC-01"],"limitations":["Self-reported."]}],
 "findings":[{"finding_id":"F-01","statement":"Distributed teams may inform the target operating model.","project_ids":["P-01"],"dimension_ids":["D-01"],"evidence_ids":["SRC-01"],"strategic_relevance":"Potentially relevant to remote production.","applicability":"Requires capacity and communication testing.","validation_method":"Run a bounded pilot.","status":"proposed"}],
 "open_questions":[],"synthesis":{"key_findings":["The source describes a distributed team."],"limitations":["One self-reported source."],"recommended_validation":["Test a small remote production pilot."]}}
 d.update(kw);return d
class Tests(unittest.TestCase):
 def test_proposed_finding_open(self):self.assertEqual(M.compile_competitive_projects(brief())["status"],"OPEN_ANALYSIS")
 def test_unreviewed_needs_input(self):self.assertEqual(M.compile_competitive_projects(brief(review_completed=False))["status"],"NEEDS_INPUT")
 def test_missing_projects_needs_input(self):self.assertEqual(M.compile_competitive_projects(brief(projects=[]))["status"],"NEEDS_INPUT")
 def test_duplicate_project_rejected(self):
  d=brief();d["projects"].append(dict(d["projects"][0]))
  with self.assertRaises(ValueError):M.compile_competitive_projects(d)
 def test_invalid_relationship_rejected(self):
  d=brief();d["projects"][0]["relationship"]="winner"
  with self.assertRaises(ValueError):M.compile_competitive_projects(d)
 def test_unavailable_project_source_rejected(self):
  d=brief();d["sources"][0]["access_status"]="unavailable"
  with self.assertRaises(ValueError):M.compile_competitive_projects(d)
 def test_unknown_project_in_observation_rejected(self):
  d=brief();d["observations"][0]["project_id"]="P-404"
  with self.assertRaises(ValueError):M.compile_competitive_projects(d)
 def test_unknown_dimension_rejected(self):
  d=brief();d["observations"][0]["dimension_id"]="D-404"
  with self.assertRaises(ValueError):M.compile_competitive_projects(d)
 def test_fact_requires_evidence(self):
  d=brief();d["observations"][0]["kind"]="fact";d["observations"][0]["evidence_ids"]=[]
  with self.assertRaises(ValueError):M.compile_competitive_projects(d)
 def test_claim_requires_evidence(self):
  d=brief();d["observations"][0]["evidence_ids"]=[]
  with self.assertRaises(ValueError):M.compile_competitive_projects(d)
 def test_observation_evidence_must_belong_to_project(self):
  d=brief();d["sources"].append({"source_id":"SRC-02","title":"Other","source_type":"analysis","reference":"https://example.org/other","access_status":"available","method":"Review","scope":"Other","limitations":["Limited"]})
  d["observations"][0]["evidence_ids"]=["SRC-02"]
  with self.assertRaises(ValueError):M.compile_competitive_projects(d)
 def test_restricted_source_not_evidence(self):
  d=brief();d["sources"][0]["access_status"]="restricted"
  with self.assertRaises(ValueError):M.compile_competitive_projects(d)
 def test_metric_requires_unit_period_name(self):
  d=brief();d["observations"][0].update(metric_name="Revenue",metric_value=100,metric_unit=None,period="2025")
  with self.assertRaises(ValueError):M.compile_competitive_projects(d)
 def test_nonfinite_metric_rejected(self):
  d=brief();d["observations"][0].update(metric_name="Revenue",metric_value=float("nan"),metric_unit="EUR",period="2025")
  with self.assertRaises(ValueError):M.compile_competitive_projects(d)
 def test_negative_weight_rejected(self):
  d=brief();d["dimensions"][0]["weight"]=-1
  with self.assertRaises(ValueError):M.compile_competitive_projects(d)
 def test_duplicate_dimension_rejected(self):
  d=brief();d["dimensions"].append(dict(d["dimensions"][0]))
  with self.assertRaises(ValueError):M.compile_competitive_projects(d)
 def test_finding_evidence_must_be_linked(self):
  d=brief();d["findings"][0]["evidence_ids"]=["SRC-404"]
  with self.assertRaises(ValueError):M.compile_competitive_projects(d)
 def test_finding_project_must_exist(self):
  d=brief();d["findings"][0]["project_ids"]=["P-404"]
  with self.assertRaises(ValueError):M.compile_competitive_projects(d)
 def test_validated_finding_requires_evidence(self):
  d=brief();d["findings"][0].update(status="validated",evidence_ids=[])
  with self.assertRaises(ValueError):M.compile_competitive_projects(d)
 def test_question_keeps_analysis_open(self):
  d=brief();d["findings"][0]["status"]="validated";d["open_questions"]=["Check market scope."]
  self.assertEqual(M.compile_competitive_projects(d)["status"],"OPEN_ANALYSIS")
 def test_validated_complete_ready(self):
  d=brief();d["findings"][0]["status"]="validated"
  self.assertEqual(M.compile_competitive_projects(d)["status"],"READY_FOR_APPROVAL")
 def test_human_approval_locks(self):
  d=brief();d["findings"][0]["status"]="validated";d["decision"]={"status":"APPROVED","approved_by":"producer-01","approved_at":"2026-12-20"}
  self.assertEqual(M.compile_competitive_projects(d)["status"],"LOCKED")
 def test_cannot_approve_open(self):
  d=brief();d["decision"]={"status":"APPROVED","approved_by":"producer-01","approved_at":"2026-12-20"}
  with self.assertRaises(ValueError):M.compile_competitive_projects(d)
 def test_deterministic_digest(self):self.assertEqual(M.compile_competitive_projects(brief())["dossier_sha256"],M.compile_competitive_projects(brief())["dossier_sha256"])
 def test_duplicate_team_rejected(self):
  d=brief();d["team_member_ids"].append("producer-01")
  with self.assertRaises(ValueError):M.compile_competitive_projects(d)
if __name__=="__main__":unittest.main()
