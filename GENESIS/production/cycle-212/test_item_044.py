import copy
import unittest
from item_044_light_optics_perception import compile_dossier

def sample():
    return {
        "project_id":"DEMO-LIGHT-044",
        "sources":[{"id":"SRC-1","title":"Synthetic optics reference","creator":"Example Author","url":"https://example.invalid/optics","published_date":"2026-01-01","accessed_date":"2026-02-01","rights_status":"cleared","permitted_use":["internal_research","production"],"reviewer_id":"REV-1","limitations":"Synthetic placeholder; not measured."}],
        "lighting_setups":[{"id":"LIGHT-1","light_type":"area","position_or_direction":"above-left local coordinates","color_representation":"neutral white illustrative","intensity_representation":"relative scale 0-1","size_representation":"large emitter; no physical dimension","falloff_description":"not specified","shadow_behavior":"soft penumbra illustrative","environment_or_medium":"clear air","camera_context":"virtual camera A","target_surfaces":["matte sphere"],"visual_goals":["readable form"],"coordinate_system":"local right-handed","units":"arbitrary scene units","color_space":"sRGB","source_ids":["SRC-1"],"evidence_type":"hypothesis","confidence":"low","limitations":"Synthetic hypothesis only.","intended_use":"internal_research"}],
        "optical_observations":[{"id":"OPT-1","effect":"reflection","medium":"air/material interface","incident_conditions":"broad source assumed","observed_response":"broad highlight","measurement_or_visual_basis":"synthetic visual hypothesis","source_ids":["SRC-1"],"evidence_type":"hypothesis","confidence":"low","limitations":"Not empirical.","intended_use":"internal_research"}],
        "perception_profiles":[{"id":"PER-1","adaptation_context":"indoor adaptation assumed","contrast_context":"mid-tone background","luminance_range_representation":"relative uncalibrated","exposure_representation":"exposure index unspecified","white_balance":"neutral assumed","display_assumptions":"uncalibrated SDR display","color_appearance_notes":"illustrative only","color_space":"sRGB","related_setup_ids":["LIGHT-1"],"source_ids":["SRC-1"],"evidence_type":"hypothesis","confidence":"low","limitations":"No observer study or calibration.","intended_use":"internal_research"}]
    }

class LightOptics044Tests(unittest.TestCase):
    def test_complete_dossier_open_by_default(self): self.assertEqual(compile_dossier(sample())["status"],"OPEN_ANALYSIS")
    def test_requested_complete_dossier_ready(self):
        p=sample(); p["approval"]={"requested":True}; self.assertEqual(compile_dossier(p)["status"],"READY_FOR_APPROVAL")
    def test_human_approval_locks(self):
        p=sample(); p["approval"]={"approved":True,"reviewer_id":"REV-2","decision_ref":"DEC-9"}; self.assertEqual(compile_dossier(p)["status"],"LOCKED")
    def test_approval_without_reviewer_does_not_lock(self):
        p=sample(); p["approval"]={"approved":True,"decision_ref":"DEC-9"}; self.assertEqual(compile_dossier(p)["status"],"OPEN_ANALYSIS")
    def test_missing_project_id(self):
        p=sample(); p.pop("project_id"); self.assertIn("project_id is required",compile_dossier(p)["errors"])
    def test_missing_source_title(self):
        p=sample(); p["sources"][0].pop("title"); self.assertTrue(any("title is required" in e for e in compile_dossier(p)["errors"]))
    def test_non_http_url(self):
        p=sample(); p["sources"][0]["url"]="file:///tmp/x"; self.assertTrue(any("url must be http(s)" in e for e in compile_dossier(p)["errors"]))
    def test_invalid_rights(self):
        p=sample(); p["sources"][0]["rights_status"]="maybe"; self.assertTrue(any("invalid rights_status" in e for e in compile_dossier(p)["errors"]))
    def test_empty_permitted_use(self):
        p=sample(); p["sources"][0]["permitted_use"]=[]; self.assertTrue(any("permitted_use" in e for e in compile_dossier(p)["errors"]))
    def test_duplicate_source_id(self):
        p=sample(); p["sources"].append(copy.deepcopy(p["sources"][0])); self.assertTrue(any("duplicate sources id" in e for e in compile_dossier(p)["errors"]))
    def test_unknown_source_reference(self):
        p=sample(); p["lighting_setups"][0]["source_ids"]=["NOPE"]; self.assertTrue(any("unknown source_id" in e for e in compile_dossier(p)["errors"]))
    def test_production_requires_rights(self):
        p=sample(); p["sources"][0]["rights_status"]="unknown"; p["lighting_setups"][0]["intended_use"]="production"; self.assertTrue(any("not cleared for production" in e for e in compile_dossier(p)["errors"]))
    def test_production_requires_permitted_use(self):
        p=sample(); p["sources"][0]["permitted_use"]=["internal_research"]; p["optical_observations"][0]["intended_use"]="production"; self.assertTrue(any("not cleared for production" in e for e in compile_dossier(p)["errors"]))
    def test_hypothesis_cannot_be_high_confidence(self):
        p=sample(); p["optical_observations"][0]["confidence"]="high"; self.assertTrue(any("cannot have high confidence" in e for e in compile_dossier(p)["errors"]))
    def test_invalid_light_type(self):
        p=sample(); p["lighting_setups"][0]["light_type"]="laser_magic"; self.assertTrue(any("invalid light_type" in e for e in compile_dossier(p)["errors"]))
    def test_missing_coordinate_system(self):
        p=sample(); p["lighting_setups"][0].pop("coordinate_system"); self.assertTrue(any("coordinate_system is required" in e for e in compile_dossier(p)["errors"]))
    def test_missing_units(self):
        p=sample(); p["lighting_setups"][0].pop("units"); self.assertTrue(any("units is required" in e for e in compile_dossier(p)["errors"]))
    def test_missing_color_space(self):
        p=sample(); p["perception_profiles"][0].pop("color_space"); self.assertTrue(any("color_space is required" in e for e in compile_dossier(p)["errors"]))
    def test_invalid_optical_effect(self):
        p=sample(); p["optical_observations"][0]["effect"]="telepathy"; self.assertTrue(any("invalid effect" in e for e in compile_dossier(p)["errors"]))
    def test_unknown_related_setup(self):
        p=sample(); p["perception_profiles"][0]["related_setup_ids"]=["NO-LIGHT"]; self.assertTrue(any("unknown lighting setup" in e for e in compile_dossier(p)["errors"]))
    def test_missing_observation_basis(self):
        p=sample(); p["optical_observations"][0].pop("measurement_or_visual_basis"); self.assertTrue(any("measurement_or_visual_basis is required" in e for e in compile_dossier(p)["errors"]))
    def test_deterministic_hash(self): self.assertEqual(compile_dossier(sample())["sha256"],compile_dossier(sample())["sha256"])
    def test_content_change_changes_hash(self):
        p=sample(); before=compile_dossier(p)["sha256"]; p["lighting_setups"][0]["visual_goals"].append("edge separation"); self.assertNotEqual(before,compile_dossier(p)["sha256"])
    def test_errors_force_needs_input(self):
        p=sample(); p["sources"][0]["url"]="bad"; self.assertEqual(compile_dossier(p)["status"],"NEEDS_INPUT")
    def test_missing_groups_warn(self):
        p=sample(); p["perception_profiles"]=[]; self.assertTrue(any("no perception profiles" in w for w in compile_dossier(p)["warnings"]))
    def test_counts_are_reported(self):
        self.assertEqual(compile_dossier(sample())["counts"],{"sources":1,"lighting_setups":1,"optical_observations":1,"perception_profiles":1})

if __name__=="__main__": unittest.main()
