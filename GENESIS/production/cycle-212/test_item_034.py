import importlib.util, sys, unittest
from pathlib import Path
S=importlib.util.spec_from_file_location("item034",Path(__file__).with_name("item_034_audience_research.py"))
M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
def brief(**kw):
 d={"project_id":"GENESIS-PILOT-001","research_brief_reviewed":True,"team_member_ids":["researcher-01","producer-01"],
 "research_methodology":{"methods":["interview","literature"],"sample_description":"Small exploratory sample; illustrative only","sampling_limitations":["Not statistically representative"],"collection_period":"2026-Q4"},
 "segments":[{"segment_id":"SEG-01","label":"Primary viewers","role":"primary","description":"Intended core audience","needs":["Clear motivation"],"viewing_context":"Mobile or home viewing","inclusion_rationale":"Matches project purpose"}],
 "perception_profiles":[{"profile_id":"P-01","segment_id":"SEG-01","dimension":"comprehension","finding":"The central premise may need early clarification","confidence":"medium","evidence_ids":["EV-01"],"implication":"Introduce the premise clearly","limitations":["Illustrative evidence"]}],
 "evidence":[{"evidence_id":"EV-01","evidence_type":"interview","description":"Illustrative interview summary","source_reference":"INT-001","collected_by":"researcher-01","collected_at":"2026-12-20","segment_ids":["SEG-01"],"limitations":["Small sample"]}],
 "hypotheses":[{"hypothesis_id":"H-01","statement":"A clearer opening improves comprehension","segment_ids":["SEG-01"],"test_method":"Compare moderated concept tests","success_signal":"Higher correct recall","status":"untested","owner_id":"producer-01"}],
 "synthesis":{"key_insights":["Opening clarity matters"],"design_implications":["Clarify the premise early"],"unanswered_questions":["How does this vary by platform?"],"risks":["Sample bias"]}}
 d.update(kw);return d
class AudienceResearchTests(unittest.TestCase):
 def test_complete_open_research(self): self.assertEqual(M.compile_audience_research(brief())["status"],"OPEN_RESEARCH")
 def test_all_hypotheses_closed_ready(self):
  d=brief();d["hypotheses"][0]["status"]="supported";self.assertEqual(M.compile_audience_research(d)["status"],"READY_FOR_APPROVAL")
 def test_unreviewed_needs_input(self): self.assertEqual(M.compile_audience_research(brief(research_brief_reviewed=False))["status"],"NEEDS_INPUT")
 def test_primary_segment_required(self):
  d=brief();d["segments"][0]["role"]="secondary";self.assertEqual(M.compile_audience_research(d)["status"],"NEEDS_INPUT")
 def test_unknown_profile_segment_rejected(self):
  d=brief();d["perception_profiles"][0]["segment_id"]="missing"
  with self.assertRaises(ValueError):M.compile_audience_research(d)
 def test_profile_requires_linked_evidence(self):
  d=brief();d["perception_profiles"][0]["evidence_ids"]=["missing"]
  with self.assertRaises(ValueError):M.compile_audience_research(d)
 def test_evidence_must_cover_segment(self):
  d=brief();d["segments"].append(dict(d["segments"][0],segment_id="SEG-02"))
  d["perception_profiles"][0]["segment_id"]="SEG-02"
  with self.assertRaises(ValueError):M.compile_audience_research(d)
 def test_collector_must_be_roster_member(self):
  d=brief();d["evidence"][0]["collected_by"]="unknown"
  with self.assertRaises(ValueError):M.compile_audience_research(d)
 def test_hypothesis_owner_must_be_roster_member(self):
  d=brief();d["hypotheses"][0]["owner_id"]="unknown"
  with self.assertRaises(ValueError):M.compile_audience_research(d)
 def test_invalid_dimension_rejected(self):
  d=brief();d["perception_profiles"][0]["dimension"]="personality"
  with self.assertRaises(ValueError):M.compile_audience_research(d)
 def test_hypothesis_not_empirical_warning(self):
  d=brief()
  d["evidence"][0]["source_reference"]=None
  d["evidence"][0]["evidence_type"]="hypothesis"
  d["evidence"].append({**d["evidence"][0],"evidence_id":"EV-02","evidence_type":"interview","source_reference":"INT-002"})
  d["perception_profiles"][0]["evidence_ids"]=["EV-01","EV-02"]
  self.assertTrue(M.compile_audience_research(d)["warnings"])
 def test_missing_sampling_limitations_blocks_readiness(self):
  d=brief();d["research_methodology"]["sampling_limitations"]=[]
  d["hypotheses"][0]["status"]="supported"
  self.assertEqual(M.compile_audience_research(d)["status"],"NEEDS_INPUT")
 def test_cannot_approve_open_research(self):
  d=brief();d["decision"]={"status":"APPROVED","approved_by":"producer-01","approved_at":"2026-12-20"}
  with self.assertRaises(ValueError):M.compile_audience_research(d)
 def test_approval_locks_ready_research(self):
  d=brief();d["hypotheses"][0]["status"]="supported";d["decision"]={"status":"APPROVED","approved_by":"producer-01","approved_at":"2026-12-20"}
  self.assertEqual(M.compile_audience_research(d)["status"],"LOCKED")
 def test_duplicate_segment_rejected(self):
  d=brief();d["segments"].append(dict(d["segments"][0]))
  with self.assertRaises(ValueError):M.compile_audience_research(d)
 def test_deterministic_hash(self): self.assertEqual(M.compile_audience_research(brief())["audience_research_sha256"],M.compile_audience_research(brief())["audience_research_sha256"])
 def test_non_hypothesis_evidence_requires_source_reference(self):
  d=brief();d["evidence"][0]["source_reference"]=None
  with self.assertRaises(ValueError):M.compile_audience_research(d)
 def test_invalid_collection_date_rejected(self):
  d=brief();d["evidence"][0]["collected_at"]="sometime yesterday"
  with self.assertRaises(ValueError):M.compile_audience_research(d)
 def test_evidence_limitations_required(self):
  d=brief();d["evidence"][0]["limitations"]=[]
  self.assertEqual(M.compile_audience_research(d)["status"],"NEEDS_INPUT")
 def test_hypothesis_alone_cannot_support_perception_profile(self):
  d=brief();d["evidence"][0]["evidence_type"]="hypothesis";d["evidence"][0]["source_reference"]=None
  with self.assertRaises(ValueError):M.compile_audience_research(d)
 def test_hypothesis_cannot_be_given_source_reference(self):
  d=brief();d["evidence"][0]["evidence_type"]="hypothesis"
  with self.assertRaises(ValueError):M.compile_audience_research(d)
 def test_duplicate_team_member_rejected(self):
  d=brief();d["team_member_ids"].append("researcher-01")
  with self.assertRaises(ValueError):M.compile_audience_research(d)
if __name__=="__main__":unittest.main()
