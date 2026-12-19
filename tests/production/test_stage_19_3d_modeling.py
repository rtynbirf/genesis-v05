import unittest
from GENESIS.production.stages.stage_19_3d_modeling import build_3d_model_package,validate_3d_modeling
def art(i): return {"artifact_id":i,"uri":"models/"+i,"description":i,"version":"1"}
def payload():
    p={}
    for n,f,k in __import__("GENESIS.production.stages.stage_19_3d_modeling",fromlist=["FIELDS"]).FIELDS:
        if k=="artifact_map": p[f]={"CHAR-01":art(f)}
        elif k=="review": p[f]={"result":"pass","reviewer":"model lead","notes":"Reviewed"}
        else: p[f]={"approved":False,"approver":"director","decision_id":"M-466"}
    p["prop_models"]={"PROP-01":art("PROP-01")}; p["environment_models"]={"ENV-01":art("ENV-01")}
    return p
class Stage19Tests(unittest.TestCase):
    def test_package_validates_and_waits_for_approval(self):
        r=build_3d_model_package(payload(),previs_sha256="a"*64,asset_registry_sha256="b"*64,character_identity_sha256="c"*64,visual_bible_sha256="d"*64)
        self.assertEqual(r["validation_issues"],[]); self.assertEqual(r["status"],"HUMAN_APPROVAL_REQUIRED"); self.assertEqual(r["source_items"],list(range(441,467)))
    def test_missing_component_coverage_detected(self):
        p=payload(); p["hair"]={}
        self.assertTrue(any(x["code"]=="INVALID" and x.field=="hair" for x in validate_3d_modeling(p)))
    def test_failed_deformation_review_blocks_approval(self):
        p=payload(); p["approval"]["approved"]=True; p["deformation_tests"]["result"]="fail"
        self.assertTrue(any(x["code"]=="REVIEW_FAILED" for x in validate_3d_modeling(p)))
if __name__=="__main__": unittest.main()
