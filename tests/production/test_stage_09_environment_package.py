import unittest
from GENESIS.production.stages.stage_09_environment_package import build_environment_package, validate_environment_inputs

def art(i): return {"artifact_id":i,"uri":"artifacts/"+i,"description":i,"version":"1"}
def payload():
    lid="LOC-01"; amap=lambda v:{lid:v}
    return {"locations":[{"location_id":lid,"name":"Bubble Lab","location_type":"interior"}],
    "world_geography":"A compact science village","spatial_logic":"Lab connects to garden through east door",
    "architecture":amap("Rounded accessible architecture"),"natural_environments":amap("Garden edge"),
    "interiors":amap("Bright lab"),"exteriors":amap("Garden facade"),"landscapes":amap("Small rolling lawn"),
    "vegetation":amap("Broad-leaf plants"),"environment_objects":amap("Science displays"),"transport":amap("Small delivery cart"),
    "furniture":amap("Child-height workbench"),"household_props":amap("Glass jars"),"interactive_props":amap("Bubble wand"),
    "object_scales":amap("Consistent child-relative scale"),"materials":amap("Wood, glass, rubber"),
    "color_solutions":amap("Soft greens and warm neutrals"),"object_states":amap("Clean and maintained"),
    "weather_conditions":amap("Clear"),"times_of_day":amap("Morning"),"seasonal_features":amap("Spring"),
    "atmospheric_conditions":amap("Gentle sunlit haze"),"environment_concept_art":amap(art("ECA")),
    "location_design_sheets":amap(art("LDS")),"environment_turnarounds":amap(art("ET")),"prop_design_sheets":amap(art("PDS")),
    "environment_bible":art("EB"),"spatial_continuity_review":{lid:{"result":"pass","reviewer":"layout","notes":"Door and screen direction consistent"}},
    "staging_suitability_review":{lid:{"result":"pass","reviewer":"director","notes":"Clear staging zones"}},
    "approval":{"approved":False,"approver":"art director","decision_id":"ENV-242"}}

class Stage09Tests(unittest.TestCase):
    def test_valid_package_waits_for_approval(self):
        r=build_environment_package(payload(),character_package_sha256="a"*64)
        self.assertEqual(r["status"],"HUMAN_APPROVAL_REQUIRED"); self.assertEqual(r["validation_issues"],[])
        self.assertEqual(r["source_items"],list(range(213,243))); self.assertEqual(len(r["sha256"]),64)
    def test_duplicate_location_ids(self):
        p=payload(); p["locations"].append(dict(p["locations"][0]))
        self.assertTrue(any(x["code"]=="DUPLICATE_LOCATION_ID" for x in validate_environment_inputs(p)))
    def test_all_locations_need_continuity_review(self):
        p=payload(); p["spatial_continuity_review"]={}
        self.assertTrue(any(x["code"]=="REVIEW_COVERAGE_MISMATCH" for x in validate_environment_inputs(p)))
    def test_failed_review_blocks_approval(self):
        p=payload(); p["approval"]["approved"]=True; p["staging_suitability_review"]["LOC-01"]["result"]="revise"
        self.assertTrue(any(x["code"]=="REVIEW_NOT_PASSED" for x in validate_environment_inputs(p)))
    def test_upstream_hash_required(self):
        r=build_environment_package(payload(),character_package_sha256="bad")
        self.assertEqual(r["status"],"NEEDS_INPUT")
        self.assertTrue(any(x["code"]=="INVALID_UPSTREAM_EVIDENCE" for x in r["validation_issues"]))
if __name__=="__main__": unittest.main()
