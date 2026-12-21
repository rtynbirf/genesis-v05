import importlib.util,sys,unittest
from pathlib import Path
S=importlib.util.spec_from_file_location("item037",Path(__file__).with_name("item_037_trend_analysis.py"));M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
def brief(**kw):
 d={"project_id":"GENESIS-TRENDS-001","review_completed":True,"team_member_ids":["researcher","producer"],
 "scope":{"genre_focus":"short animation","geography":"EU","platforms":["festival","online"],"time_window":"2024-2026","sampling_method":"Documented purposive sample"},
 "sources":[{"source_id":"S1","title":"Industry report A","source_type":"report","reference":"https://example.org/a","published_at":"2025","access_status":"available","scope_note":"EU animation","limitations":["Sample limited"],"reviewed_by":"researcher"},{"source_id":"S2","title":"Festival catalogue B","source_type":"catalogue","reference":"https://example.org/b","published_at":"2026","access_status":"available","scope_note":"Selected festivals","limitations":["Curated selection"],"reviewed_by":"researcher"}],
 "trends":[{"trend_id":"T1","category":"visual","label":"Graphic stylisation","description":"Graphic shapes appear in selected reviewed works","evidence_class":"observed","evidence_ids":["S1","S2"],"confidence":"high","prevalence":"recurring","trajectory":"stable","period_comparison":"Comparable catalogues reviewed for 2025 and 2026","limitations":["Not a representative market sample"],"creative_implication":"Prototype a distinctive graphic system","owner_id":"producer"}],
 "synthesis":{"recurring_genre_patterns":["Hybrid genre conventions"],"visual_language_patterns":["Graphic stylisation"],"emerging_opportunities":["Distinctive art direction"],"fatigue_or_overuse_risks":["Generic imitation"],"creative_recommendations":["Test original visual grammar"],"unanswered_questions":["How do audience segments respond?"]}}
 d.update(kw);return d
class Tests(unittest.TestCase):
 def test_complete_open_questions(self):self.assertEqual(M.compile_trend_dossier(brief())["status"],"OPEN_ANALYSIS")
 def test_no_open_questions_ready(self):
  d=brief();d["synthesis"]["unanswered_questions"]=[];self.assertEqual(M.compile_trend_dossier(d)["status"],"READY_FOR_APPROVAL")
 def test_unreviewed_needs_input(self):self.assertEqual(M.compile_trend_dossier(brief(review_completed=False))["status"],"NEEDS_INPUT")
 def test_observed_requires_source(self):
  d=brief();d["trends"][0]["evidence_ids"]=[]
  with self.assertRaises(ValueError):M.compile_trend_dossier(d)
 def test_high_confidence_requires_two_sources(self):
  d=brief();d["trends"][0]["evidence_ids"]=["S1"]
  with self.assertRaises(ValueError):M.compile_trend_dossier(d)
 def test_widespread_requires_three_sources(self):
  d=brief();d["trends"][0]["prevalence"]="widespread"
  with self.assertRaises(ValueError):M.compile_trend_dossier(d)
 def test_hypothesis_opens_analysis(self):
  d=brief();d["trends"][0]["evidence_class"]="hypothesis";d["trends"][0]["confidence"]="medium";d["trends"][0]["evidence_ids"]=[];d["trends"][0]["trajectory"]="unclear"
  self.assertEqual(M.compile_trend_dossier(d)["status"],"OPEN_ANALYSIS")
 def test_unavailable_source_cannot_support_trend(self):
  d=brief();d["sources"][0]["access_status"]="unavailable"
  with self.assertRaises(ValueError):M.compile_trend_dossier(d)
 def test_source_reviewer_must_be_roster(self):
  d=brief();d["sources"][0]["reviewed_by"]="stranger"
  with self.assertRaises(ValueError):M.compile_trend_dossier(d)
 def test_owner_must_be_roster(self):
  d=brief();d["trends"][0]["owner_id"]="stranger"
  with self.assertRaises(ValueError):M.compile_trend_dossier(d)
 def test_invalid_category(self):
  d=brief();d["trends"][0]["category"]="business"
  with self.assertRaises(ValueError):M.compile_trend_dossier(d)
 def test_unknown_evidence_reference(self):
  d=brief();d["trends"][0]["evidence_ids"]=["missing"]
  with self.assertRaises(ValueError):M.compile_trend_dossier(d)
 def test_limits_required(self):
  d=brief();d["trends"][0]["limitations"]=[]
  with self.assertRaises(ValueError):M.compile_trend_dossier(d)
 def test_invalid_confidence(self):
  d=brief();d["trends"][0]["confidence"]="certain"
  with self.assertRaises(ValueError):M.compile_trend_dossier(d)
 def test_duplicate_trend(self):
  d=brief();d["trends"].append(dict(d["trends"][0]))
  with self.assertRaises(ValueError):M.compile_trend_dossier(d)
 def test_human_approval_locks(self):
  d=brief();d["synthesis"]["unanswered_questions"]=[];d["decision"]={"status":"APPROVED","approved_by":"producer","approved_at":"2026-12-20"}
  self.assertEqual(M.compile_trend_dossier(d)["status"],"LOCKED")
 def test_cannot_approve_open(self):
  d=brief();d["decision"]={"status":"APPROVED","approved_by":"producer","approved_at":"2026-12-20"}
  with self.assertRaises(ValueError):M.compile_trend_dossier(d)
 def test_deterministic_hash(self):self.assertEqual(M.compile_trend_dossier(brief())["trend_dossier_sha256"],M.compile_trend_dossier(brief())["trend_dossier_sha256"])

 def test_stable_requires_distinct_periods(self):
  d=brief();d["sources"][1]["published_at"]="2025"
  with self.assertRaises(ValueError):M.compile_trend_dossier(d)
 def test_trajectory_requires_observed_evidence(self):
  d=brief();d["trends"][0]["evidence_class"]="inferred"
  with self.assertRaises(ValueError):M.compile_trend_dossier(d)
 def test_inferred_keeps_analysis_open(self):
  d=brief();d["trends"][0]["evidence_class"]="inferred";d["trends"][0]["confidence"]="medium";d["trends"][0]["trajectory"]="unclear"
  self.assertEqual(M.compile_trend_dossier(d)["status"],"OPEN_ANALYSIS")
 def test_period_comparison_must_be_explained(self):
  d=brief();d["trends"][0]["period_comparison"]="same"
  with self.assertRaises(ValueError):M.compile_trend_dossier(d)
 def test_source_publication_period_required(self):
  d=brief();d["sources"][0]["published_at"]=""
  with self.assertRaises(ValueError):M.compile_trend_dossier(d)
if __name__=="__main__":unittest.main()
