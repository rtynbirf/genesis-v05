import unittest
from item_070_story_structure import compile_story_structure, REQUIRED_PHASES

def sample():
    phases={p:{"summary":p,"dramatic_function":"move story","entry_state":"state A","exit_state":"state B","evidence_refs":["SYNTH-"+p]} for p in REQUIRED_PHASES}
    beats=[{"beat_id":p,"phase":p,"order":i+1,"title":p,"description":"Synthetic placeholder","dramatic_function":"advance","owner_id":"WRITER","duration_seconds":10,"character_ids":[],"evidence_refs":["SYNTH-"+p]} for i,p in enumerate(REQUIRED_PHASES)]
    return {"project_id":"DEMO","concept_id":"C1","concept_package_ref":"PKG1","version":"1.0","prepared_by":"WRITER","prepared_on":"2026-12-20","target_duration_seconds":60,"phases":phases,"beats":beats,"human_review":{"status":"not_reviewed"},"source_refs":["SYNTHETIC"]}
class StoryStructure070Tests(unittest.TestCase):
    def test_valid_requires_human_approval(self): self.assertEqual(compile_story_structure(sample())["status"],"HUMAN_APPROVAL_REQUIRED")
    def test_approved(self):
        p=sample();p["human_review"]={"status":"approved","reviewer_id":"PRODUCER","decision_ref":"DEC-70","reviewed_at":"2026-12-20"}
        self.assertEqual(compile_story_structure(p)["status"],"IMPLEMENTED")
    def test_missing_phase(self):
        p=sample();del p["phases"]["climax"];self.assertTrue(compile_story_structure(p)["errors"])
    def test_beat_each_phase(self):
        p=sample();p["beats"].pop();self.assertTrue(compile_story_structure(p)["errors"])
    def test_duplicate_beat_id(self):
        p=sample();p["beats"][1]["beat_id"]=p["beats"][0]["beat_id"];self.assertTrue(compile_story_structure(p)["errors"])
    def test_order_strict(self):
        p=sample();p["beats"][1]["order"]=1;self.assertTrue(compile_story_structure(p)["errors"])
    def test_duration_overrun(self):
        p=sample();p["beats"][0]["duration_seconds"]=100;self.assertTrue(compile_story_structure(p)["errors"])
    def test_duration_underallocation_warns(self):
        p=sample();r=compile_story_structure(p);self.assertTrue(r["warnings"])
    def test_negative_duration(self):
        p=sample();p["beats"][0]["duration_seconds"]=-1;self.assertTrue(compile_story_structure(p)["errors"])
    def test_missing_evidence(self):
        p=sample();p["beats"][0]["evidence_refs"]=[];self.assertTrue(compile_story_structure(p)["errors"])
    def test_missing_phase_evidence(self):
        p=sample();p["phases"]["beginning"]["evidence_refs"]=[];self.assertTrue(compile_story_structure(p)["errors"])
    def test_review_approval_requires_ref(self):
        p=sample();p["human_review"]={"status":"approved","reviewer_id":"P","reviewed_at":"now"};self.assertTrue(compile_story_structure(p)["errors"])
    def test_revision_warning(self):
        p=sample();p["human_review"]={"status":"revise"};self.assertTrue(compile_story_structure(p)["warnings"])
    def test_wrong_duration_type(self):
        p=sample();p["target_duration_seconds"]=1.5;self.assertTrue(compile_story_structure(p)["errors"])
    def test_wrong_phase_enum(self):
        p=sample();p["beats"][0]["phase"]="epilogue";self.assertTrue(compile_story_structure(p)["errors"])
    def test_hash_deterministic(self): self.assertEqual(compile_story_structure(sample())["output_sha256"],compile_story_structure(sample())["output_sha256"])
    def test_hash_changes(self):
        p=sample();h=compile_story_structure(p)["output_sha256"];p["version"]="2";self.assertNotEqual(h,compile_story_structure(p)["output_sha256"])
    def test_input_not_mutated(self):
        p=sample();before=repr(p);compile_story_structure(p);self.assertEqual(repr(p),before)
    def test_non_object(self): self.assertTrue(compile_story_structure(None)["errors"])
    def test_beat_limit(self):
        p=sample();p["beats"]*=31;self.assertTrue(compile_story_structure(p)["errors"])
if __name__=="__main__": unittest.main()
