import unittest
from item_072_dramatic_conflict import compile_dramatic_conflict

def sample():
    phases=("beginning","development","climax","resolution")
    return {"project_id":"SYNTH","story_arc_ref":"item71-fixture.json","story_arc_sha256":"b"*64,
      "central_question":"Can the lead protect the community at a personal cost?",
      "protagonist":{"entity_id":"P1","description":"Lead character","want":"Protect the community","need":"Accept shared responsibility"},
      "goal":"Protect the community","opposing_force":"A system that exploits the community",
      "stakes":"The community loses its home","obstacle":"The system controls access to resources",
      "incompatibility":"The protagonist's protection plan threatens the system's control",
      "escalation":"Each attempt increases personal and communal cost",
      "resolution_condition":"The community gains agency and the conflict reaches an authored outcome",
      "conflict_type":"institutional","evidence_refs":["SYNTH-CONFLICT"],
      "phase_alignment":{p:{"conflict_state":f"{p} state","change_from_previous":"Authored state change","evidence_refs":[f"SYNTH-{p}"]} for p in phases},
      "prepared_by":"WRITER","prepared_on":"2026-12-20","human_review":{"status":"not_reviewed"}}

class Tests(unittest.TestCase):
    def test_valid_waits_for_approval(self): self.assertEqual(compile_dramatic_conflict(sample())["status"],"HUMAN_APPROVAL_REQUIRED")
    def test_approved(self):
        d=sample();d["human_review"]={"status":"approved","reviewer_id":"PRODUCER","decision_ref":"DEC-72","reviewed_at":"2026-12-20"}
        self.assertEqual(compile_dramatic_conflict(d)["status"],"IMPLEMENTED")
    def test_bad_upstream_hash(self):
        d=sample();d["story_arc_sha256"]="bad";self.assertTrue(compile_dramatic_conflict(d)["errors"])
    def test_missing_stakes(self):
        d=sample();d["stakes"]="";self.assertTrue(compile_dramatic_conflict(d)["errors"])
    def test_no_stakes(self):
        d=sample();d["stakes"]="none";self.assertTrue(compile_dramatic_conflict(d)["errors"])
    def test_same_goal_and_opposition(self):
        d=sample();d["opposing_force"]=d["goal"];self.assertTrue(compile_dramatic_conflict(d)["errors"])
    def test_bad_conflict_type(self):
        d=sample();d["conflict_type"]="magic";self.assertTrue(compile_dramatic_conflict(d)["errors"])
    def test_missing_phase_alignment(self):
        d=sample();del d["phase_alignment"]["climax"];self.assertTrue(compile_dramatic_conflict(d)["errors"])
    def test_missing_phase_evidence(self):
        d=sample();d["phase_alignment"]["beginning"]["evidence_refs"]=[];self.assertTrue(compile_dramatic_conflict(d)["errors"])
    def test_missing_global_evidence(self):
        d=sample();d["evidence_refs"]=[];self.assertTrue(compile_dramatic_conflict(d)["errors"])
    def test_missing_protagonist_need(self):
        d=sample();d["protagonist"]["need"]="";self.assertTrue(compile_dramatic_conflict(d)["errors"])
    def test_invalid_review(self):
        d=sample();d["human_review"]={"status":"approved"};self.assertTrue(compile_dramatic_conflict(d)["errors"])
    def test_revision_warning(self):
        d=sample();d["human_review"]={"status":"revise"};self.assertTrue(compile_dramatic_conflict(d)["warnings"])
    def test_optional_resolution_mode(self): self.assertTrue(compile_dramatic_conflict(sample())["warnings"])
    def test_unhashable_conflict_type(self):
        d=sample();d["conflict_type"]=[];self.assertTrue(compile_dramatic_conflict(d)["errors"])
    def test_unhashable_resolution_mode(self):
        d=sample();d["resolution_mode"]=[];self.assertTrue(compile_dramatic_conflict(d)["errors"])
    def test_invalid_resolution_mode(self):
        d=sample();d["resolution_mode"]="erase";self.assertTrue(compile_dramatic_conflict(d)["errors"])
    def test_deterministic_hash(self): self.assertEqual(compile_dramatic_conflict(sample())["output_sha256"],compile_dramatic_conflict(sample())["output_sha256"])
    def test_no_input_mutation(self):
        d=sample();before=repr(d);compile_dramatic_conflict(d);self.assertEqual(repr(d),before)
    def test_non_object(self): self.assertTrue(compile_dramatic_conflict(None)["errors"])
if __name__=="__main__": unittest.main()
