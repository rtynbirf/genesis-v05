import importlib.util
import sys
import unittest
from pathlib import Path
SPEC=importlib.util.spec_from_file_location("item031",Path(__file__).with_name("item_031_theme_research.py"))
MODULE=importlib.util.module_from_spec(SPEC); sys.modules[SPEC.name]=MODULE; SPEC.loader.exec_module(MODULE)


def brief(**overrides):
    d={"project_id":"GENESIS-PILOT-001","topic":"How communities preserve collective memory",
      "research_brief_reviewed":True,"team_member_ids":["researcher-01","producer-01"],
      "research_questions":[{"question_id":"Q-001","question":"Which mechanisms preserve collective memory?","priority":"high","status":"answered","owner_id":"researcher-01"}],
      "scope":{"included":["oral history","public archives"],"excluded":["private diaries"],"time_period":"1900-present","geography":"Comparative","languages":["en","de"]},
      "sources":[{"source_id":"SRC-001","title":"Community Memory Study","creator":"Research Group","publisher":"Open Research Press","publication_date":"2024","source_type":"paper","url":"https://example.org/study","accessed_at":"2027-01-10T12:00:00Z","access_status":"available","reliability_assessment":"Peer-reviewed; methodology to be appraised","notes":"Example only."}],
      "findings":[{"finding_id":"F-001","question_id":"Q-001","statement":"The study identifies oral testimony and shared archives as complementary mechanisms.","source_ids":["SRC-001"],"finding_type":"interpretation","confidence":"medium","limitations":["Single study; external validity not established"]}],
      "synthesis":{"themes":[{"theme_id":"T-001","label":"Distributed memory practices","finding_ids":["F-001"]}],"contradictions":[],"knowledge_gaps":["Cross-cultural comparison is missing"],"next_questions":["How do practices differ across generations?"]}}
    d.update(overrides); return d


class ThemeResearchTests(unittest.TestCase):
    def test_complete_dossier_ready(self): self.assertEqual(MODULE.compile_theme_research(brief())["status"],"READY_FOR_APPROVAL")
    def test_empty_questions_block(self): self.assertEqual(MODULE.compile_theme_research(brief(research_questions=[]))["status"],"NEEDS_INPUT")
    def test_empty_sources_block(self): self.assertEqual(MODULE.compile_theme_research(brief(sources=[]))["status"],"NEEDS_INPUT")
    def test_empty_findings_block(self): self.assertEqual(MODULE.compile_theme_research(brief(findings=[]))["status"],"NEEDS_INPUT")
    def test_unreviewed_blocks(self): self.assertEqual(MODULE.compile_theme_research(brief(research_brief_reviewed=False))["status"],"NEEDS_INPUT")
    def test_empty_scope_blocks(self):
        d=brief(); d["scope"]["included"]=[]
        self.assertEqual(MODULE.compile_theme_research(d)["status"],"NEEDS_INPUT")
    def test_unknown_owner_rejected(self):
        d=brief(); d["research_questions"][0]["owner_id"]="ghost"
        with self.assertRaises(ValueError): MODULE.compile_theme_research(d)
    def test_duplicate_question_rejected(self):
        d=brief(); d["research_questions"].append(dict(d["research_questions"][0]))
        with self.assertRaises(ValueError): MODULE.compile_theme_research(d)
    def test_unknown_source_rejected(self):
        d=brief(); d["findings"][0]["source_ids"]=["MISSING"]
        with self.assertRaises(ValueError): MODULE.compile_theme_research(d)
    def test_unavailable_source_cannot_support(self):
        d=brief(); d["sources"][0]["access_status"]="unavailable"
        with self.assertRaises(ValueError): MODULE.compile_theme_research(d)
    def test_invalid_url_scheme_rejected(self):
        d=brief(); d["sources"][0]["url"]="file:///etc/passwd"
        with self.assertRaises(ValueError): MODULE.compile_theme_research(d)
    def test_invalid_finding_type_rejected(self):
        d=brief(); d["findings"][0]["finding_type"]="certain_fact"
        with self.assertRaises(ValueError): MODULE.compile_theme_research(d)
    def test_invalid_confidence_rejected(self):
        d=brief(); d["findings"][0]["confidence"]="absolute"
        with self.assertRaises(ValueError): MODULE.compile_theme_research(d)
    def test_open_question_is_explicit_open_research(self):
        d=brief(); d["research_questions"][0]["status"]="in_progress"
        r=MODULE.compile_theme_research(d)
        self.assertEqual(r["status"],"OPEN_RESEARCH")
        self.assertEqual(r["open_question_ids"],["Q-001"])
    def test_theme_unknown_finding_rejected(self):
        d=brief(); d["synthesis"]["themes"][0]["finding_ids"]=["UNKNOWN"]
        with self.assertRaises(ValueError): MODULE.compile_theme_research(d)
    def test_contradiction_needs_two_findings(self):
        d=brief(); d["synthesis"]["contradictions"]=[{"contradiction_id":"C-001","description":"Conflict","finding_ids":["F-001"],"resolution_status":"unresolved"}]
        with self.assertRaises(ValueError): MODULE.compile_theme_research(d)
    def test_contradiction_accepts_two_existing_findings(self):
        d=brief(); d["findings"].append({"finding_id":"F-002","question_id":"Q-001","statement":"Alternative","source_ids":["SRC-001"],"finding_type":"interpretation","confidence":"low","limitations":["Single source"]})
        d["synthesis"]["contradictions"]=[{"contradiction_id":"C-001","description":"Conflicting interpretations","finding_ids":["F-001","F-002"],"resolution_status":"unresolved"}]
        self.assertEqual(MODULE.compile_theme_research(d)["status"],"READY_FOR_APPROVAL")
    def test_finding_needs_limitations(self):
        d=brief(); d["findings"][0]["limitations"]=[]
        self.assertEqual(MODULE.compile_theme_research(d)["status"],"NEEDS_INPUT")
    def test_invalid_access_timestamp_rejected(self):
        d=brief(); d["sources"][0]["accessed_at"]="yesterday"
        with self.assertRaises(ValueError): MODULE.compile_theme_research(d)
    def test_approval_locks_complete_dossier(self):
        d=brief(decision={"status":"APPROVED","approved_by":"producer-01","approved_at":"2027-01-11T12:00:00Z"})
        self.assertEqual(MODULE.compile_theme_research(d)["status"],"LOCKED")
    def test_incomplete_cannot_lock(self):
        d=brief(findings=[],decision={"status":"APPROVED","approved_by":"producer-01","approved_at":"2027-01-11T12:00:00Z"})
        self.assertEqual(MODULE.compile_theme_research(d)["status"],"NEEDS_INPUT")
    def test_hash_is_deterministic(self):
        self.assertEqual(MODULE.compile_theme_research(brief())["dossier_sha256"],MODULE.compile_theme_research(brief())["dossier_sha256"])


if __name__=="__main__": unittest.main()
