import unittest
from GENESIS.production.stages.stage_13_storyboard_package import build_storyboard_package,validate_storyboard_inputs

def art(i): return {"artifact_id":i,"uri":"artifacts/"+i,"description":i,"version":"1"}
def payload():
    shots={"SH-01":{"scene_id":"SC-01"},"SH-02":{"scene_id":"SC-01"}}
    p={"visual_sequence":shots,"visual_events":{s:{"event":"beat "+s} for s in shots}}
    for f in ("character_actions","character_reactions","staging","shot_sizes","angles","movement_directions","camera_positions","shot_transitions","screen_directions","expressive_poses","emotional_beats","visual_pauses","comedy_timing","action_dynamics"):
        p[f]={s:{"beat":f+" "+s} for s in shots}
    p["storyboard_panels"]={s:art(s) for s in shots}
    p["estimated_durations"]={s:3.5 for s in shots}
    for f in ("dialogue_markers","sound_markers","music_markers"):
        p[f]=[{"marker_id":f+"-1","shot_id":"SH-01","content":"cue"}]
    for f in ("action_continuity_review","spatial_logic_review","silent_comprehension_review","recheck"):
        p[f]={"result":"pass","reviewer":"director","notes":"Verified"}
    p.update({"director_review":{"reviewer":"director","review_date":"2026-12-20","decision":"revise then approved","notes":"Review recorded"},
    "feedback":[{"source":"editor","comment":"Clarify reaction beat","disposition":"addressed"}],
    "revision_record":{"revision_id":"SB-REV-02","summary":"Clarified reaction panel","changed_shots":["SH-02"]},
    "approval":{"approved":False,"approver":"director","decision_id":"SB-345"}})
    return p

class Stage13Tests(unittest.TestCase):
    def test_complete_package_waits_for_approval(self):
        r=build_storyboard_package(payload(),script_package_sha256="a"*64,camera_package_sha256="b"*64,composition_package_sha256="c"*64)
        self.assertEqual(r["status"],"HUMAN_APPROVAL_REQUIRED"); self.assertEqual(r["validation_issues"],[])
        self.assertEqual(r["source_items"],list(range(317,346))); self.assertEqual(len(r["sha256"]),64)
    def test_every_shot_requires_panel_and_duration(self):
        p=payload(); p["estimated_durations"].pop("SH-02")
        self.assertTrue(any(x["code"]=="SHOT_COVERAGE_MISMATCH" and x["field"]=="estimated_durations" for x in validate_storyboard_inputs(p)))
    def test_markers_must_reference_existing_shots(self):
        p=payload(); p["sound_markers"][0]["shot_id"]="MISSING"
        self.assertTrue(any(x["code"]=="UNKNOWN_SHOT_REFERENCE" for x in validate_storyboard_inputs(p)))
    def test_approval_requires_final_recheck(self):
        p=payload(); p["approval"]["approved"]=True; p["recheck"]["result"]="revise"
        self.assertTrue(any(x["code"]=="REVIEW_NOT_PASSED" for x in validate_storyboard_inputs(p)))
if __name__=="__main__": unittest.main()
