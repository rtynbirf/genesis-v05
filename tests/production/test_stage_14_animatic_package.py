import unittest
from GENESIS.production.stages.stage_14_animatic_package import build_animatic_package,validate_animatic_inputs

def art(i): return {"artifact_id":i,"uri":"artifacts/"+i,"description":i,"version":"1"}
def payload():
    p={"sequence_assembly":art("ANIMATIC-SEQ"),"shot_durations":{"SH-01":4.0,"SH-02":6.0},
    "shot_to_scene":{"SH-01":"SC-01","SH-02":"SC-01"},"scene_durations":{"SC-01":10.0}}
    for f in ("temp_dialogue","temp_music","temp_sfx"):
        p[f]=[{"clip_id":f+"-1","uri":"audio/"+f+".wav","start_shot_id":"SH-01","start_seconds":0.0,"duration_seconds":2.0}]
    p.update({"av_sync":{"result":"pass","method":"timecode and waveform","notes":"Aligned"},
    "transitions":{"SC-01":"cut"},"rhythm":{"SC-01":"build then release"},"pauses":{"SH-02":"hold 0.5s"},
    "comedy_pacing":{"SH-02":"anticipation, action, reaction"},"emotional_rhythm_review":{"result":"pass","reviewer":"director","notes":"Emotional arc clear"},
    "dramatic_tension_review":{"result":"pass","reviewer":"writer","notes":"Tension builds and resolves"},
    "narrative_continuity_review":{"result":"pass","reviewer":"editor","notes":"Sequence coherent"},
    "runtime_review":{"result":"pass","actual_seconds":10.0,"target_seconds":10.0,"tolerance_seconds":0.1,"reviewer":"producer"},
    "director_review":{"reviewer":"director","review_date":"2026-12-20","decision":"revise","notes":"Adjust pause"},
    "editor_review":{"reviewer":"editor","review_date":"2026-12-20","decision":"approved after revision","notes":"Timing coherent"},
    "notes":[{"note_id":"N-1","source":"director","comment":"Extend reaction","disposition":"addressed"}],
    "edit_revision":{"revision_id":"AN-REV-1","summary":"Extended reaction shot","changed_shots":["SH-02"]},
    "rebuild":art("ANIMATIC-REBUILD"),"approval":{"approved":False,"approver":"producer","decision_id":"AN-366"}})
    return p

class Stage14Tests(unittest.TestCase):
    def test_complete_package_waits_for_approval(self):
        r=build_animatic_package(payload(),storyboard_package_sha256="a"*64,script_package_sha256="b"*64)
        self.assertEqual(r["status"],"HUMAN_APPROVAL_REQUIRED"); self.assertEqual(r["validation_issues"],[])
        self.assertEqual(r["source_items"],list(range(346,367))); self.assertEqual(len(r["sha256"]),64)
    def test_scene_duration_must_match_shots(self):
        p=payload(); p["scene_durations"]["SC-01"]=9.0
        self.assertTrue(any(x["code"]=="SCENE_DURATION_MISMATCH" for x in validate_animatic_inputs(p)))
    def test_audio_must_reference_existing_shots(self):
        p=payload(); p["temp_sfx"][0]["start_shot_id"]="SH-X"
        self.assertTrue(any(x["code"]=="UNKNOWN_SHOT_REFERENCE" for x in validate_animatic_inputs(p)))
    def test_runtime_tolerance_is_enforced(self):
        p=payload(); p["runtime_review"].update({"actual_seconds":12.0,"target_seconds":10.0,"tolerance_seconds":0.1})
        self.assertTrue(any(x["code"]=="RUNTIME_OUT_OF_TOLERANCE" for x in validate_animatic_inputs(p)))
    def test_approval_requires_final_rebuild(self):
        p=payload(); p["approval"]["approved"]=True; p["rebuild"]={}
        self.assertTrue(any(x["code"]=="INVALID" and x.field=="rebuild" for x in validate_animatic_inputs(p)))
if __name__=="__main__": unittest.main()
