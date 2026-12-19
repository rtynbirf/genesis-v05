import unittest
from GENESIS.production.stages.stage_11_composition_package import build_composition_package,validate_composition_inputs

def art(): return {"artifact_id":"CB-01","uri":"artifacts/cb","description":"Approved scene composition blueprint","version":"1"}
def payload():
    scenes={"SC-01":{"description":"Lab discovery scene"},"SC-02":{"description":"Garden reveal"}}
    p={"scene_composition_analysis":scenes}
    fields=("primary_visual_subject","secondary_visual_subjects","compositional_center","image_planes","spatial_depth","image_balance","visual_directions","eye_flow_lines","character_frame_scale","character_placement","character_visual_interaction","prop_placement","compositional_accents","negative_space","visual_rhythm","composition_transitions")
    for f in fields: p[f]={s:{"decision":f+" for "+s} for s in scenes}
    p.update({"composition_alternatives":{"A":{"description":"Balanced centered layout"},"B":{"description":"Dynamic diagonal layout"}},
    "alternative_comparison":{"selected_option_id":"B","scores":{"A":7.5,"B":9.0},"rationale":"B clarifies action and directs gaze"},
    "action_readability_review":{"result":"pass","reviewer":"director","notes":"Action reads instantly"},
    "visual_expressiveness_review":{"result":"pass","reviewer":"art director","notes":"Strong focal hierarchy"},
    "small_screen_review":{"result":"pass","reviewer":"editor","notes":"Silhouette and action legible at phone size"},
    "composition_blueprint":art(),"approval":{"approved":False,"approver":"director","decision_id":"COMP-290"}})
    return p

class Stage11Tests(unittest.TestCase):
    def test_complete_package_waits_for_approval(self):
        r=build_composition_package(payload(),style_package_sha256="a"*64,environment_package_sha256="b"*64,script_package_sha256="c"*64)
        self.assertEqual(r["status"],"HUMAN_APPROVAL_REQUIRED"); self.assertEqual(r["validation_issues"],[])
        self.assertEqual(r["source_items"],list(range(267,291))); self.assertEqual(len(r["sha256"]),64)
    def test_scene_coverage_is_enforced(self):
        p=payload(); p["prop_placement"].pop("SC-02")
        self.assertTrue(any(x["code"]=="SCENE_COVERAGE_MISMATCH" and x.field=="prop_placement" for x in validate_composition_inputs(p)))
    def test_selected_alternative_must_exist(self):
        p=payload(); p["alternative_comparison"]["selected_option_id"]="C"
        self.assertTrue(any(x["code"]=="UNKNOWN_SELECTED_OPTION" for x in validate_composition_inputs(p)))
    def test_failed_small_screen_review_blocks_approval(self):
        p=payload(); p["approval"]["approved"]=True; p["small_screen_review"]["result"]="revise"
        self.assertTrue(any(x["code"]=="REVIEW_NOT_PASSED" for x in validate_composition_inputs(p)))
    def test_upstream_hashes_required(self):
        r=build_composition_package(payload(),style_package_sha256="bad",environment_package_sha256="b"*64,script_package_sha256="c"*64)
        self.assertEqual(r["status"],"NEEDS_INPUT")
if __name__=="__main__": unittest.main()
