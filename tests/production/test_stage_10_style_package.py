import unittest
from GENESIS.production.stages.stage_10_style_package import build_style_package,validate_style_inputs

def art(i): return {"artifact_id":i,"uri":"artifacts/"+i,"description":i,"version":"1"}
def payload():
    return {"style_direction":"Warm stylized tactile realism","line_character":"Soft confident contours",
    "shape_geometry":"Rounded primary forms with clear silhouettes","detail_level":{"hero":"medium","background":"low"},
    "surface_character":{"organic":"soft matte","glass":"clean translucent"},"texturing_principles":["Texture supports form","Avoid visual noise"],
    "material_stylization":{"wood":"simplified grain","glass":"readable highlights"},
    "primary_palette":[{"name":"warm yellow","value":"#F2C94C","usage":"hero accents"}],
    "secondary_palette":[{"name":"soft blue","value":"#56A6D8","usage":"supporting environment"}],
    "color_symbolism":{"yellow":"curiosity","blue":"calm discovery"},
    "lighting_principles":{"key":"soft directional","fill":"gentle"},
    "contrast":{"range":"moderate","focus":"story-critical action"},
    "shadow_character":{"edge":"soft","density":"controlled"},
    "image_depth":{"layers":"foreground, action plane, background","separation":"value and scale"},
    "aerial_perspective":{"distance":"reduced contrast","color":"slightly cooler"},
    "emotion_visual_language":{"joy":"open shapes and bright accents"},
    "comedy_visual_language":{"timing":"clear anticipation and readable exaggeration"},
    "drama_visual_language":{"focus":"simplified frame and controlled contrast"},
    "style_frames":[art("SF-01"),art("SF-02")],"style_guide":art("SG-01"),
    "cross_domain_style_review":{"result":"pass","reviewer":"art director","notes":"Character and environment belong to one visual world"},
    "view_lighting_robustness_review":{"result":"pass","reviewer":"lookdev lead","notes":"Identity holds across camera and lighting tests"},
    "style_identity_package":{"package_id":"STYLE-v1","immutable_rules":["Silhouette readability","Core palette relationships"],"allowed_variations":["lighting mood","shot-specific color accents"]},
    "approval":{"approved":False,"approver":"creative director","decision_id":"STYLE-266"}}

class Stage10Tests(unittest.TestCase):
    def test_complete_style_package_waits_for_human_approval(self):
        r=build_style_package(payload(),environment_package_sha256="b"*64,character_package_sha256="c"*64)
        self.assertEqual(r["status"],"HUMAN_APPROVAL_REQUIRED"); self.assertEqual(r["validation_issues"],[])
        self.assertEqual(r["source_items"],list(range(243,267))); self.assertEqual(len(r["sha256"]),64)
    def test_missing_palette_usage_is_invalid(self):
        p=payload(); p["primary_palette"][0].pop("usage")
        self.assertTrue(any(x["code"]=="INVALID" and x.source_number==250 for x in validate_style_inputs(p)))
    def test_style_approval_requires_passing_reviews(self):
        p=payload(); p["approval"]["approved"]=True; p["cross_domain_style_review"]["result"]="revise"
        self.assertTrue(any(x["code"]=="REVIEW_NOT_PASSED" for x in validate_style_inputs(p)))
    def test_upstream_hashes_required(self):
        r=build_style_package(payload(),environment_package_sha256="bad",character_package_sha256="c"*64)
        self.assertEqual(r["status"],"NEEDS_INPUT")
        self.assertTrue(any(x["field"]=="environment_package_sha256" for x in r["validation_issues"]))
if __name__=="__main__": unittest.main()
