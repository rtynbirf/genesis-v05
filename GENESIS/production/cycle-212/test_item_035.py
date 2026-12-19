import importlib.util,sys,unittest
from pathlib import Path
S=importlib.util.spec_from_file_location("item035",Path(__file__).with_name("item_035_comparative_study.py"))
M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)

def brief(**kw):
 d={"project_id":"GENESIS-COMPARISON-PILOT","comparison_reviewed":True,"team_member_ids":["researcher-01","producer-01"],
 "comparison_scope":{"target_work_description":"A short animated mystery for digital release.","selection_rationale":"Works selected for comparable format, genre or narrative challenge.","selection_limitations":["Illustrative shortlist, not exhaustive."]},
 "sources":[{"source_id":"SRC-01","title":"Official production notes","source_type":"official","creator":"Studio","reference":"https://example.org/notes","access_status":"available","method":"Published production notes","scope":"One selected title","limitations":["Promotional source; claims may be selective."]}],
 "works":[{"work_id":"WORK-01","title":"Illustrative comparable work","creator":"Example Studio","year_or_period":"2024","medium":"animation","format":"short film","genre_tags":["mystery"],"theme_tags":["trust"],"narrative_structure":"Single central mystery with a reveal.","visual_language":"Restricted palette and graphic silhouettes.","sound_language":"Sparse score and environmental cues.","audience":"Audience description as stated by the cited source; not independently measured.","production_approach":"2D digital animation; supplied production notes.","outcome_claims":["The studio describes the title as festival-selected."],"source_ids":["SRC-01"],"selection_reason":"Comparable short-form mystery structure."}],
 "criteria":[{"criterion_id":"CRIT-01","label":"Narrative structure","description":"How the mystery is organized and revealed.","weight":1.0,"evaluation_question":"How is information withheld and disclosed?"}],
 "assessments":[{"assessment_id":"ASSESS-01","work_id":"WORK-01","criterion_id":"CRIT-01","observation":"Production notes describe a single reveal near the end.","assessment_type":"fact","confidence":"medium","evidence_ids":["SRC-01"],"limitations":["Promotional notes do not provide a complete script."]}],
 "insights":[{"insight_id":"INS-01","statement":"A late reveal may be useful for the target work's mystery structure.","work_ids":["WORK-01"],"criterion_ids":["CRIT-01"],"evidence_ids":["SRC-01"],"applicability":"Potentially applicable; target script still requires testing.","proposed_use":"Prototype two reveal timings.","validation_method":"Compare comprehension and suspense in a moderated story test.","status":"proposed"}],
 "open_questions":[],"synthesis":{"key_findings":["The selected work uses a single late reveal."],"limitations":["One illustrative title; one promotional source."],"recommended_validation":["Compare alternative reveal timings in a target-audience test."]}}
 d.update(kw);return d

class ComparativeWorksTests(unittest.TestCase):
 def test_complete_comparison_is_open_while_insight_proposed(self): self.assertEqual(M.compile_comparative_study(brief())["status"],"OPEN_COMPARISON")
 def test_review_missing_needs_input(self): self.assertEqual(M.compile_comparative_study(brief(comparison_reviewed=False))["status"],"NEEDS_INPUT")
 def test_no_work_needs_input(self): self.assertEqual(M.compile_comparative_study(brief(works=[]))["status"],"NEEDS_INPUT")
 def test_duplicate_work_rejected(self):
  d=brief();d["works"].append(dict(d["works"][0]))
  with self.assertRaises(ValueError):M.compile_comparative_study(d)
 def test_invalid_medium_rejected(self):
  d=brief();d["works"][0]["medium"]="telepathy"
  with self.assertRaises(ValueError):M.compile_comparative_study(d)
 def test_work_requires_declared_available_source(self):
  d=brief();d["works"][0]["source_ids"]=["missing"]
  with self.assertRaises(ValueError):M.compile_comparative_study(d)
 def test_unavailable_source_cannot_back_work(self):
  d=brief();d["sources"][0]["access_status"]="unavailable"
  with self.assertRaises(ValueError):M.compile_comparative_study(d)
 def test_duplicate_criterion_rejected(self):
  d=brief();d["criteria"].append(dict(d["criteria"][0]))
  with self.assertRaises(ValueError):M.compile_comparative_study(d)
 def test_negative_weight_rejected(self):
  d=brief();d["criteria"][0]["weight"]=-1
  with self.assertRaises(ValueError):M.compile_comparative_study(d)
 def test_infinite_weight_rejected(self):
  d=brief();d["criteria"][0]["weight"]=float("inf")
  with self.assertRaises(ValueError):M.compile_comparative_study(d)
 def test_unknown_work_in_assessment_rejected(self):
  d=brief();d["assessments"][0]["work_id"]="missing"
  with self.assertRaises(ValueError):M.compile_comparative_study(d)
 def test_assessment_evidence_must_be_declared_for_work(self):
  d=brief();d["sources"].append({"source_id":"SRC-02","title":"Other source","source_type":"analysis","creator":"Analyst","reference":"https://example.org/other","access_status":"available","method":"Desk review","scope":"Other title","limitations":["Limited scope"]})
  d["assessments"][0]["evidence_ids"]=["SRC-02"]
  with self.assertRaises(ValueError):M.compile_comparative_study(d)
 def test_restricted_source_cannot_support_assessment(self):
  d=brief();d["sources"][0]["access_status"]="restricted"
  d["assessments"][0]["evidence_ids"]=["SRC-01"]
  with self.assertRaises(ValueError):M.compile_comparative_study(d)
 def test_unknown_criterion_in_assessment_rejected(self):
  d=brief();d["assessments"][0]["criterion_id"]="missing"
  with self.assertRaises(ValueError):M.compile_comparative_study(d)
 def test_fact_requires_evidence(self):
  d=brief();d["assessments"][0]["evidence_ids"]=[]
  with self.assertRaises(ValueError):M.compile_comparative_study(d)
 def test_unknown_assessment_cannot_claim_evidence(self):
  d=brief();d["assessments"][0]["assessment_type"]="unknown"
  with self.assertRaises(ValueError):M.compile_comparative_study(d)
 def test_insight_evidence_must_match_selected_assessment(self):
  d=brief();d["insights"][0]["evidence_ids"]=["missing"]
  with self.assertRaises(ValueError):M.compile_comparative_study(d)
 def test_validated_insight_requires_evidence(self):
  d=brief();d["insights"][0]["status"]="validated";d["insights"][0]["evidence_ids"]=[]
  with self.assertRaises(ValueError):M.compile_comparative_study(d)
 def test_unknown_insight_work_rejected(self):
  d=brief();d["insights"][0]["work_ids"]=["missing"]
  with self.assertRaises(ValueError):M.compile_comparative_study(d)
 def test_open_question_blocks_readiness(self):
  d=brief();d["insights"][0]["status"]="validated";d["open_questions"]=["Compare a second title."]
  self.assertEqual(M.compile_comparative_study(d)["status"],"OPEN_COMPARISON")
 def test_ready_after_validated_insight(self):
  d=brief();d["insights"][0]["status"]="validated"
  self.assertEqual(M.compile_comparative_study(d)["status"],"READY_FOR_APPROVAL")
 def test_human_approval_locks_ready_comparison(self):
  d=brief();d["insights"][0]["status"]="validated";d["decision"]={"status":"APPROVED","approved_by":"producer-01","approved_at":"2026-12-20"}
  self.assertEqual(M.compile_comparative_study(d)["status"],"LOCKED")
 def test_cannot_approve_open_comparison(self):
  d=brief();d["decision"]={"status":"APPROVED","approved_by":"producer-01","approved_at":"2026-12-20"}
  with self.assertRaises(ValueError):M.compile_comparative_study(d)
 def test_deterministic_digest(self): self.assertEqual(M.compile_comparative_study(brief())["comparison_sha256"],M.compile_comparative_study(brief())["comparison_sha256"])
 def test_duplicate_team_member_rejected(self):
  d=brief();d["team_member_ids"].append("researcher-01")
  with self.assertRaises(ValueError):M.compile_comparative_study(d)
if __name__=="__main__":unittest.main()
