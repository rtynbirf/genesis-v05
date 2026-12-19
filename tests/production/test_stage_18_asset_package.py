import unittest
from GENESIS.production.stages.stage_18_asset_package import build_asset_package,validate_asset_inputs

def art(i): return {"artifact_id":i,"uri":"assets/"+i,"description":i,"version":"1"}
def payload():
    assets={"CHAR-01":"hero character","PROP-01":"magnifying glass"}
    return {"asset_inventory":assets,"asset_ids":{"CHAR-01":"AST-0001","PROP-01":"AST-0002"},
    "asset_types":{"CHAR-01":"character","PROP-01":"prop"},
    "priorities":{"CHAR-01":"critical","PROP-01":"high"},
    "dependencies":{"CHAR-01":[],"PROP-01":["CHAR-01"]},
    "owners":{"CHAR-01":"character team","PROP-01":"props team"},
    "asset_tracking":art("TRACKING"),
    "technical_specs":{"CHAR-01":{"format":"blend","rig":"required"},"PROP-01":{"format":"blend","rig":"not required"}},
    "file_templates":{"blender":art("BLEND-TEMPLATE")},
    "scene_templates":{"base_scene":art("SCENE-TEMPLATE")},
    "reusable_libraries":{"materials":art("MATERIAL-LIB")},
    "source_references":{"CHAR-01":["refs/hero.png"],"PROP-01":["refs/prop.png"]},
    "production_instructions":art("INSTRUCTIONS"),
    "visual_bible_review":{"result":"pass","reviewer":"art director","notes":"All assets comply with visual identity"},
    "asset_package":art("ASSET-PACKAGE"),
    "database_registration":{"registered":False,"database":"GENESIS Asset Registry","record_id":"pending"}}

class Stage18Tests(unittest.TestCase):
    def test_complete_asset_package_waits_for_registration(self):
        r=build_asset_package(payload(),visual_bible_sha256="a"*64,character_package_sha256="b"*64,environment_package_sha256="c"*64,previs_package_sha256="d"*64)
        self.assertEqual(r["status"],"HUMAN_APPROVAL_REQUIRED"); self.assertEqual(r["validation_issues"],[])
        self.assertEqual(r["source_items"],list(range(425,441))); self.assertEqual(len(r["sha256"]),64)
    def test_all_assets_need_unique_ids(self):
        p=payload(); p["asset_ids"]["PROP-01"]="AST-0001"
        self.assertTrue(any(x["code"]=="INVALID" and x.field=="asset_ids" for x in validate_asset_inputs(p)))
    def test_dependencies_must_exist(self):
        p=payload(); p["dependencies"]["PROP-01"]=["MISSING"]
        self.assertTrue(any(x["code"]=="UNKNOWN_DEPENDENCY" for x in validate_asset_inputs(p)))
    def test_metadata_must_cover_inventory(self):
        p=payload(); p["owners"].pop("PROP-01")
        self.assertTrue(any(x["code"]=="ASSET_COVERAGE_MISMATCH" and x.field=="owners" for x in validate_asset_inputs(p)))
    def test_visual_bible_failure_blocks_ready_status(self):
        p=payload(); p["visual_bible_review"]["result"]="fail"
        self.assertTrue(any(x["code"]=="VISUAL_BIBLE_MISMATCH" for x in validate_asset_inputs(p)))
if __name__=="__main__": unittest.main()
