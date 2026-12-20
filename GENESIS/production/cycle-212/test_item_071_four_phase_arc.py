import copy
import unittest
from item_071_four_phase_arc import evaluate_four_phase_arc, PHASES

def sample():
    cards = {}
    for i, phase in enumerate(PHASES):
        cards[phase] = {
            "summary": phase + " summary",
            "dramatic_function": phase + " function",
            "entry_state": "S" + str(i),
            "exit_state": "S" + str(i+1),
            "turning_point": "TP" + str(i),
            "stakes": "stakes " + str(i),
            "evidence_refs": ["E-" + phase],
        }
    cards["climax"].update({"irreversible_choice":"choose X","consequence":"loss Y"})
    cards["resolution"].update({"outcome":"new state","open_threads":["thread A"],"closure_evidence_refs":["CLOSE-1"]})
    return {"project_id":"DEMO","story_structure_ref":"SYNTH-070","version":"1",
            "phases":cards,"human_review":{"status":"not_reviewed"}}

class FourPhaseArcTests(unittest.TestCase):
    def test_valid_requires_human_approval(self):
        self.assertEqual(evaluate_four_phase_arc(sample())["status"], "HUMAN_APPROVAL_REQUIRED")
    def test_approved(self):
        p=sample();p["human_review"]={"status":"approved","reviewer_id":"PRODUCER","decision_ref":"DEC-71","reviewed_at":"2026-12-20"}
        self.assertEqual(evaluate_four_phase_arc(p)["status"], "IMPLEMENTED")
    def test_missing_phase(self):
        p=sample();del p["phases"]["climax"];self.assertTrue(evaluate_four_phase_arc(p)["errors"])
    def test_extra_phase(self):
        p=sample();p["phases"]["epilogue"]={};self.assertTrue(evaluate_four_phase_arc(p)["errors"])
    def test_missing_climax_choice(self):
        p=sample();del p["phases"]["climax"]["irreversible_choice"];self.assertTrue(evaluate_four_phase_arc(p)["errors"])
    def test_missing_resolution_closure(self):
        p=sample();p["phases"]["resolution"]["closure_evidence_refs"]=[];self.assertTrue(evaluate_four_phase_arc(p)["errors"])
    def test_missing_evidence(self):
        p=sample();p["phases"]["beginning"]["evidence_refs"]=[];self.assertTrue(evaluate_four_phase_arc(p)["errors"])
    def test_evidence_limit(self):
        p=sample();p["phases"]["beginning"]["evidence_refs"]=["x"]*51;self.assertTrue(evaluate_four_phase_arc(p)["errors"])
    def test_transition_requires_support(self):
        p=sample();p["phases"]["development"]["entry_state"]="UNRELATED";self.assertTrue(evaluate_four_phase_arc(p)["errors"])
    def test_transition_reference_supports(self):
        p=sample();p["phases"]["development"]["entry_state"]="UNRELATED";p["phases"]["development"]["transition_ref"]="TR-1"
        self.assertFalse(any("transition beginning->development" in e for e in evaluate_four_phase_arc(p)["errors"]))
    def test_escalation_warning(self):
        p=sample();p["phases"]["climax"]["stakes"]=p["phases"]["development"]["stakes"]
        self.assertTrue(evaluate_four_phase_arc(p)["warnings"])
    def test_review_approval_metadata(self):
        p=sample();p["human_review"]={"status":"approved","reviewer_id":"P","reviewed_at":"now"}
        self.assertTrue(evaluate_four_phase_arc(p)["errors"])
    def test_review_revision_warning(self):
        p=sample();p["human_review"]={"status":"revise"}
        self.assertTrue(evaluate_four_phase_arc(p)["warnings"])
    def test_wrong_phase_container(self):
        p=sample();p["phases"]=None;self.assertTrue(evaluate_four_phase_arc(p)["errors"])
    def test_non_object(self):
        self.assertTrue(evaluate_four_phase_arc(None)["errors"])
    def test_deterministic_hash(self):
        p=sample();self.assertEqual(evaluate_four_phase_arc(p)["output_sha256"],evaluate_four_phase_arc(p)["output_sha256"])
    def test_hash_changes(self):
        p=sample();h=evaluate_four_phase_arc(p)["output_sha256"];p["version"]="2"
        self.assertNotEqual(h,evaluate_four_phase_arc(p)["output_sha256"])
    def test_input_immutable(self):
        p=sample();before=copy.deepcopy(p);evaluate_four_phase_arc(p);self.assertEqual(p,before)
    def test_climax_text_required(self):
        p=sample();p["phases"]["climax"]["consequence"]=" "
        self.assertTrue(evaluate_four_phase_arc(p)["errors"])
    def test_bad_evidence_type(self):
        p=sample();p["phases"]["resolution"]["evidence_refs"]="ref"
        self.assertTrue(evaluate_four_phase_arc(p)["errors"])

if __name__ == "__main__":
    unittest.main()
