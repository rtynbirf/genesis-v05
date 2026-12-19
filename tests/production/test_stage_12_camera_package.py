import unittest
from GENESIS.production.stages.stage_12_camera_package import build_camera_package,validate_camera_inputs

def art(): return {"artifact_id":"CAM-01","uri":"artifacts/camera","description":"Camera design package","version":"1"}
def payload():
    shots={"SH-001":{"scene_id":"SC-01"},"SH-002":{"scene_id":"SC-01"}}
    p={"point_of_view":shots}
    fields=("virtual_camera_type","camera_position","camera_height","camera_angle","focal_length","field_of_view","perspective","depth_of_field","subject_distance","shot_size","framing_type","camera_motion","pan","tilt","camera_path","dolly_zoom","character_tracking","static_shots","camera_transitions")
    for f in fields: p[f]={s:{"decision":f+" "+s} for s in shots}
    for f in ("action_axis_review","screen_direction_review","camera_motion_continuity_review","jump_cut_review"):
        p[f]={"result":"pass","reviewer":"cinematographer","notes":"Continuity verified"}
    p.update({"camera_package":art(),"approval":{"approved":False,"approver":"director","decision_id":"CAM-316"}})
    return p

class Stage12Tests(unittest.TestCase):
    def test_complete_camera_package_waits_for_approval(self):
        r=build_camera_package(payload(),composition_package_sha256="a"*64,script_package_sha256="b"*64)
        self.assertEqual(r["status"],"HUMAN_APPROVAL_REQUIRED"); self.assertEqual(r["validation_issues"],[])
        self.assertEqual(r["source_items"],list(range(291,317))); self.assertEqual(len(r["sha256"]),64)
    def test_camera_fields_cover_all_shots(self):
        p=payload(); p["camera_path"].pop("SH-002")
        self.assertTrue(any(x["code"]=="SHOT_COVERAGE_MISMATCH" and x.field=="camera_path" for x in validate_camera_inputs(p)))
    def test_axis_failure_blocks_approval(self):
        p=payload(); p["approval"]["approved"]=True; p["action_axis_review"]["result"]="fail"
        self.assertTrue(any(x["code"]=="REVIEW_NOT_PASSED" for x in validate_camera_inputs(p)))
    def test_upstream_evidence_required(self):
        r=build_camera_package(payload(),composition_package_sha256="bad",script_package_sha256="b"*64)
        self.assertEqual(r["status"],"NEEDS_INPUT")
if __name__=="__main__": unittest.main()
