import unittest
from GENESIS.production.stages.stage_15_previs_package import build_previs_package,validate_previs_inputs

def art(i): return {"artifact_id":i,"uri":"previs/"+i,"description":i,"version":"1"}
def payload():
    shots={"SH-01":{"scene":"SC-01"},"SH-02":{"scene":"SC-02"}}
    p={"scene_blockouts":{"SC-01":art("BL-01"),"SC-02":art("BL-02")}}
    for f in ("temp_characters","temp_props","temp_environments","previs_cameras","animation_blockouts"):
        p[f]={s:{"placement":"blockout "+f} for s in shots}
    p["animation_blockouts"]={s:art("AB-"+s) for s in shots}
    for f in ("angle_review","spatial_scale_review","motion_path_review","character_interaction_review","camera_motion_review","complex_staging_review","shot_transition_review","spatial_continuity_review"):
        p[f]={"result":"pass","reviewer":"previs lead","notes":"Reviewed"}
    p.update({"previs_package":art("PREVIS-01"),"approval":{"approved":False,"approver":"director","decision_id":"PREVIS-382"}})
    return p

class Stage15Tests(unittest.TestCase):
    def test_complete_previs_package_waits_for_approval(self):
        r=build_previs_package(payload(),animatic_package_sha256="a"*64,camera_package_sha256="b"*64,character_package_sha256="c"*64,environment_package_sha256="d"*64)
        self.assertEqual(r["status"],"HUMAN_APPROVAL_REQUIRED"); self.assertEqual(r["validation_issues"],[])
        self.assertEqual(r["source_items"],list(range(367,383))); self.assertEqual(len(r["sha256"]),64)
    def test_previs_elements_cover_all_shots(self):
        p=payload(); p["temp_props"].pop("SH-02")
        self.assertTrue(any(x["code"]=="SHOT_COVERAGE_MISMATCH" and x.field=="temp_props" for x in validate_previs_inputs(p)))
    def test_failed_camera_motion_review_blocks_approval(self):
        p=payload(); p["approval"]["approved"]=True; p["camera_motion_review"]["result"]="revise"
        self.assertTrue(any(x["code"]=="REVIEW_NOT_PASSED" for x in validate_previs_inputs(p)))
    def test_upstream_hashes_required(self):
        r=build_previs_package(payload(),animatic_package_sha256="bad",camera_package_sha256="b"*64,character_package_sha256="c"*64,environment_package_sha256="d"*64)
        self.assertEqual(r["status"],"NEEDS_INPUT")
if __name__=="__main__": unittest.main()
