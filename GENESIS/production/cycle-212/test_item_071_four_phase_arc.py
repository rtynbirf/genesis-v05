import unittest
from item_071_four_phase_arc import compile_four_phase_arc, PHASES

def sample():
    beats=[{"beat_id":f"B{i+1}","phase":p,"order":i+1,"duration_seconds":20,"tension_score":[2,5,10,3][i],"dramatic_function":"advance","causal_link":"caused by prior state","evidence_refs":[f"SYNTH-{p}"]} for i,p in enumerate(PHASES)]
    notes={p:{"objective":"objective","entry_condition":"entry","exit_condition":"exit","transition_rationale":"causal transition","evidence_refs":[f"SYNTH-N-{p}"]} for p in PHASES}
    notes["resolution"]["closure"]="resolved"
    return {"project_id":"SYNTH","story_structure_ref":"item70-fixture.json","story_structure_sha256":"a"*64,"target_duration_seconds":100,"prepared_by":"WRITER","prepared_on":"2026-12-20","beats":beats,"phase_notes":notes,"human_review":{"status":"not_reviewed"}}

class Tests(unittest.TestCase):
    def test_valid_waits_for_approval(self): self.assertEqual(compile_four_phase_arc(sample())["status"],"HUMAN_APPROVAL_REQUIRED")
    def test_approved(self):
        d=sample();d["human_review"]={"status":"approved","reviewer_id":"PRODUCER","decision_ref":"DEC-71","reviewed_at":"2026-12-20"}
        self.assertEqual(compile_four_phase_arc(d)["status"],"IMPLEMENTED")
    def test_missing_phase(self):
        d=sample();d["beats"].pop();self.assertTrue(compile_four_phase_arc(d)["errors"])
    def test_wrong_order(self):
        d=sample();d["beats"][1]["phase"]="beginning";self.assertTrue(compile_four_phase_arc(d)["errors"])
    def test_non_contiguous(self):
        d=sample();d["beats"].insert(2,{**d["beats"][0],"beat_id":"B5","order":5});self.assertTrue(compile_four_phase_arc(d)["errors"])
    def test_duplicate_ids(self):
        d=sample();d["beats"][1]["beat_id"]="B1";self.assertTrue(compile_four_phase_arc(d)["errors"])
    def test_unhashable_phase_is_rejected(self):
        d=sample();d["beats"][0]["phase"]=[];self.assertTrue(compile_four_phase_arc(d)["errors"])
    def test_order_strict(self):
        d=sample();d["beats"][1]["order"]=1;self.assertTrue(compile_four_phase_arc(d)["errors"])
    def test_overrun(self):
        d=sample();d["beats"][0]["duration_seconds"]=200;self.assertTrue(compile_four_phase_arc(d)["errors"])
    def test_underallocation_warns(self):
        d=sample();d["target_duration_seconds"]=120;self.assertTrue(compile_four_phase_arc(d)["warnings"])
    def test_duration_positive(self):
        d=sample();d["beats"][0]["duration_seconds"]=0;self.assertTrue(compile_four_phase_arc(d)["errors"])
    def test_tension_range(self):
        d=sample();d["beats"][0]["tension_score"]=11;self.assertTrue(compile_four_phase_arc(d)["errors"])
    def test_bool_not_integer(self):
        d=sample();d["beats"][0]["tension_score"]=True;self.assertTrue(compile_four_phase_arc(d)["errors"])
    def test_climax_peak_warning(self):
        d=sample();d["beats"][2]["tension_score"]=2;self.assertTrue(any("highest tension" in x for x in compile_four_phase_arc(d)["warnings"]))
    def test_resolution_closure(self):
        d=sample();del d["phase_notes"]["resolution"]["closure"];self.assertTrue(compile_four_phase_arc(d)["errors"])
    def test_phase_evidence(self):
        d=sample();d["phase_notes"]["beginning"]["evidence_refs"]=[];self.assertTrue(compile_four_phase_arc(d)["errors"])
    def test_beat_evidence(self):
        d=sample();d["beats"][0]["evidence_refs"]=[];self.assertTrue(compile_four_phase_arc(d)["errors"])
    def test_upstream_hash(self):
        d=sample();d["story_structure_sha256"]="bad";self.assertTrue(compile_four_phase_arc(d)["errors"])
    def test_approval_provenance(self):
        d=sample();d["human_review"]={"status":"approved","reviewer_id":"P","reviewed_at":"now"};self.assertTrue(compile_four_phase_arc(d)["errors"])
    def test_revision_warning(self):
        d=sample();d["human_review"]={"status":"revise"};self.assertTrue(compile_four_phase_arc(d)["warnings"])
    def test_hash_deterministic(self): self.assertEqual(compile_four_phase_arc(sample())["output_sha256"],compile_four_phase_arc(sample())["output_sha256"])
    def test_no_mutation(self):
        d=sample();before=repr(d);compile_four_phase_arc(d);self.assertEqual(repr(d),before)
    def test_non_object(self): self.assertTrue(compile_four_phase_arc(None)["errors"])
    def test_phase_duration(self): self.assertEqual(compile_four_phase_arc(sample())["phase_duration_seconds"]["climax"],20)
if __name__=="__main__": unittest.main()
