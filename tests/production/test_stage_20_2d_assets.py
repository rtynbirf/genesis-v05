import unittest
from GENESIS.production.stages.stage_20_2d_assets import build_2d_asset_package,validate_2d_assets,FIELDS
def art(i): return {"artifact_id":i,"uri":"2d/"+i,"description":i,"version":"1"}
def payload():
    p={f:{"CHAR-01":art(f)} for n,f in FIELDS}
    p.update({"model_sheet_compliance":{"result":"pass","reviewer":"art lead","notes":"Turnarounds and proportions match"},"approval":{"approved":False,"approver":"director","decision_id":"2D-484"}})
    return p
class Stage20Tests(unittest.TestCase):
    def test_complete_package_waits_for_approval(self):
        r=build_2d_asset_package(payload(),visual_bible_sha256="a"*64,character_identity_sha256="b"*64,storyboard_sha256="c"*64)
        self.assertEqual(r["validation_issues"],[]); self.assertEqual(r["status"],"HUMAN_APPROVAL_REQUIRED"); self.assertEqual(r["source_items"],list(range(467,485)))
    def test_missing_turnaround_is_reported(self):
        p=payload(); p.pop("turnaround_sheets")
        self.assertTrue(any(x.source_number==468 for x in validate_2d_assets(p)))
    def test_compliance_failure_blocks_approval(self):
        p=payload(); p["approval"]["approved"]=True; p["model_sheet_compliance"]["result"]="fail"
        self.assertTrue(any(x["code"]=="COMPLIANCE_FAILED" for x in validate_2d_assets(p)))
if __name__=="__main__": unittest.main()
