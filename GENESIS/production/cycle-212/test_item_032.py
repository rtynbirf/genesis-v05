import importlib.util
import sys
import unittest
from pathlib import Path
SPEC=importlib.util.spec_from_file_location("item032",Path(__file__).with_name("item_032_context_study.py"))
MODULE=importlib.util.module_from_spec(SPEC); sys.modules[SPEC.name]=MODULE; SPEC.loader.exec_module(MODULE)


def brief(**overrides):
    d={"project_id":"GENESIS-PILOT-001","topic":"The cultural context of public libraries",
      "context_brief_reviewed":True,"team_member_ids":["researcher-01","producer-01"],
      "context_questions":[{"question_id":"CQ-001","question":"Which historical and cultural developments shaped public libraries?","owner_id":"researcher-01","status":"answered"}],
      "sources":[{"source_id":"SRC-001","title":"Illustrative Library History","source_type":"book","access_status":"available","url":"https://example.org/library","accessed_at":"2026-12-20T12:00:00Z","notes":"Illustrative source metadata only."}],
      "context_nodes":[
        {"node_id":"N-001","label":"Public library movement","node_type":"movement","description":"A broad movement supporting public access to collections.","time_start":"c. 19th century","time_end":None,"geography":"Europe and North America","source_ids":["SRC-001"],"certainty":"probable","limitations":["Regional development varied."]},
        {"node_id":"N-002","label":"Public education","node_type":"cultural_practice","description":"Expansion of public education and literacy.","time_start":"1800","time_end":"1900","geography":"Multiple regions","source_ids":["SRC-001"],"certainty":"established","limitations":["Period boundaries are simplified."]}],
      "context_edges":[{"edge_id":"E-001","from_node_id":"N-002","relation":"influenced","to_node_id":"N-001","source_ids":["SRC-001"],"temporal_qualification":"19th century; influence is attributed by the cited source","certainty":"probable"}],
      "synthesis":{"context_themes":[{"theme_id":"T-001","label":"Education and access","node_ids":["N-001","N-002"],"edge_ids":["E-001"]}],
        "unresolved_issues":["Regional chronology requires additional sources."],
        "relevance_to_work":["Provides historical grounding for a story about public knowledge."],
        "further_questions":["How did local institutions differ?"]}}
    d.update(overrides); return d


class ContextStudyTests(unittest.TestCase):
    def test_complete_context_ready(self): self.assertEqual(MODULE.compile_context_study(brief())["status"],"READY_FOR_APPROVAL")
    def test_missing_questions_needs_input(self): self.assertEqual(MODULE.compile_context_study(brief(context_questions=[]))["status"],"NEEDS_INPUT")
    def test_missing_nodes_needs_input(self): self.assertEqual(MODULE.compile_context_study(brief(context_nodes=[]))["status"],"NEEDS_INPUT")
    def test_missing_edges_needs_input(self): self.assertEqual(MODULE.compile_context_study(brief(context_edges=[]))["status"],"NEEDS_INPUT")
    def test_missing_sources_needs_input(self): self.assertEqual(MODULE.compile_context_study(brief(sources=[]))["status"],"NEEDS_INPUT")
    def test_unreviewed_brief_needs_input(self): self.assertEqual(MODULE.compile_context_study(brief(context_brief_reviewed=False))["status"],"NEEDS_INPUT")
    def test_unknown_question_owner_rejected(self):
        d=brief(); d["context_questions"][0]["owner_id"]="ghost"
        with self.assertRaises(ValueError): MODULE.compile_context_study(d)
    def test_duplicate_node_id_rejected(self):
        d=brief(); d["context_nodes"].append(dict(d["context_nodes"][0]))
        with self.assertRaises(ValueError): MODULE.compile_context_study(d)
    def test_unknown_node_type_rejected(self):
        d=brief(); d["context_nodes"][0]["node_type"]="rumour"
        with self.assertRaises(ValueError): MODULE.compile_context_study(d)
    def test_unknown_source_reference_rejected(self):
        d=brief(); d["context_nodes"][0]["source_ids"]=["MISSING"]
        with self.assertRaises(ValueError): MODULE.compile_context_study(d)
    def test_unavailable_source_cannot_support_node(self):
        d=brief(); d["sources"][0]["access_status"]="unavailable"
        with self.assertRaises(ValueError): MODULE.compile_context_study(d)
    def test_invalid_url_scheme_rejected(self):
        d=brief(); d["sources"][0]["url"]="file:///etc/passwd"
        with self.assertRaises(ValueError): MODULE.compile_context_study(d)
    def test_invalid_access_timestamp_rejected(self):
        d=brief(); d["sources"][0]["accessed_at"]="yesterday"
        with self.assertRaises(ValueError): MODULE.compile_context_study(d)
    def test_unknown_edge_endpoint_rejected(self):
        d=brief(); d["context_edges"][0]["to_node_id"]="MISSING"
        with self.assertRaises(ValueError): MODULE.compile_context_study(d)
    def test_edge_requires_own_source(self):
        d=brief(); d["context_edges"][0]["source_ids"]=[]
        with self.assertRaises(ValueError): MODULE.compile_context_study(d)
    def test_unavailable_source_cannot_support_edge(self):
        d=brief(); d["sources"][0]["access_status"]="unavailable"
        with self.assertRaises(ValueError): MODULE.compile_context_study(d)
    def test_unknown_relation_rejected(self):
        d=brief(); d["context_edges"][0]["relation"]="caused"
        with self.assertRaises(ValueError): MODULE.compile_context_study(d)
    def test_temporal_qualification_required(self):
        d=brief(); d["context_edges"][0]["temporal_qualification"]=""
        with self.assertRaises(ValueError): MODULE.compile_context_study(d)
    def test_invalid_date_rejected(self):
        d=brief(); d["context_nodes"][0]["time_start"]="2024-99-99"
        with self.assertRaises(ValueError): MODULE.compile_context_study(d)
    def test_reverse_year_interval_rejected(self):
        d=brief(); d["context_nodes"][1]["time_start"]="2000"; d["context_nodes"][1]["time_end"]="1900"
        with self.assertRaises(ValueError): MODULE.compile_context_study(d)
    def test_theme_unknown_reference_rejected(self):
        d=brief(); d["synthesis"]["context_themes"][0]["node_ids"]=["MISSING"]
        with self.assertRaises(ValueError): MODULE.compile_context_study(d)
    def test_open_question_is_open_context(self):
        d=brief(); d["context_questions"][0]["status"]="in_progress"
        self.assertEqual(MODULE.compile_context_study(d)["status"],"OPEN_CONTEXT")
    def test_incomplete_context_cannot_lock(self):
        d=brief(context_edges=[],decision={"status":"APPROVED","approved_by":"producer-01","approved_at":"2026-12-20T14:00:00Z"})
        self.assertEqual(MODULE.compile_context_study(d)["status"],"NEEDS_INPUT")
    def test_approval_locks_complete_context(self):
        d=brief(decision={"status":"APPROVED","approved_by":"producer-01","approved_at":"2026-12-20T14:00:00Z"})
        self.assertEqual(MODULE.compile_context_study(d)["status"],"LOCKED")
    def test_hash_is_deterministic(self):
        self.assertEqual(MODULE.compile_context_study(brief())["context_sha256"],MODULE.compile_context_study(brief())["context_sha256"])


if __name__=="__main__": unittest.main()
