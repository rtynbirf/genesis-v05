import unittest
from item_045_copyright_clearance import compile_dossier

def sample():
    return {
      "project_id":"DEMO-RIGHTS-045",
      "team_member_ids":["PROD-1","LEGAL-1"],
      "materials":[{
        "id":"MAT-1","asset_type":"image","title":"Project-owned concept image","creator":"Artist A",
        "source_url":"https://example.invalid/material","rights_holder":"Project owner",
        "rights_status":"confirmed_owned","intended_use":"production","permitted_uses":["production","internal_reference"],
        "reviewer_id":"LEGAL-1","limitations":"Synthetic demonstration record.",
        "evidence_ids":["EV-1"],"modification_allowed":True,"commercial_use_allowed":True,
        "territories":["worldwide"],"expiry_date":"2099-12-31"
      }],
      "rights_evidence":[{
        "id":"EV-1","material_id":"MAT-1","evidence_type":"assignment",
        "reference":"DOC-DEMO-1","issuer_or_source":"Project owner","checked_by":"LEGAL-1",
        "checked_on":"2026-01-01","limitations":"Synthetic evidence placeholder."
      }]
    }

class CopyrightClearance045Tests(unittest.TestCase):
    def test_valid_open_dossier(self): self.assertEqual(compile_dossier(sample())["status"],"OPEN_ANALYSIS")
    def test_request_approval(self):
        p=sample(); p["decision"]={"requested":True}; self.assertEqual(compile_dossier(p)["status"],"READY_FOR_APPROVAL")
    def test_explicit_human_approval_locks(self):
        p=sample(); p["decision"]={"approved":True,"approved_by":"LEGAL-1","decision_ref":"DEC-45"}; self.assertEqual(compile_dossier(p)["status"],"LOCKED")
    def test_approval_by_non_member_rejected(self):
        p=sample(); p["decision"]={"approved":True,"approved_by":"OUTSIDER","decision_ref":"DEC-45"}; self.assertEqual(compile_dossier(p)["status"],"OPEN_ANALYSIS")
    def test_missing_project(self):
        p=sample(); p.pop("project_id"); self.assertTrue(any("project_id is required" in e for e in compile_dossier(p)["errors"]))
    def test_unknown_asset_type(self):
        p=sample(); p["materials"][0]["asset_type"]="magic"; self.assertTrue(any("invalid asset_type" in e for e in compile_dossier(p)["errors"]))
    def test_unknown_rights_status(self):
        p=sample(); p["materials"][0]["rights_status"]="maybe"; self.assertTrue(any("invalid rights_status" in e for e in compile_dossier(p)["errors"]))
    def test_pending_rights_block_production(self):
        p=sample(); p["materials"][0]["rights_status"]="pending"; self.assertTrue(any("unresolved rights block" in e for e in compile_dossier(p)["errors"]))
    def test_unknown_rights_block_publication(self):
        p=sample(); p["materials"][0]["rights_status"]="unknown"; p["materials"][0]["intended_use"]="publication"; p["materials"][0]["permitted_uses"]=["publication"]; self.assertTrue(any("unresolved rights block" in e for e in compile_dossier(p)["errors"]))
    def test_research_only_cannot_be_production(self):
        p=sample(); p["materials"][0]["permitted_uses"]=["research_only"]; self.assertTrue(any("not in permitted_uses" in e for e in compile_dossier(p)["errors"]))
    def test_unresolved_rights_cannot_lock(self):
        p=sample(); p["materials"][0]["rights_status"]="restricted"; p["decision"]={"approved":True,"approved_by":"LEGAL-1","decision_ref":"DEC-45"}; self.assertNotEqual(compile_dossier(p)["status"],"LOCKED")
    def test_evidence_required(self):
        p=sample(); p["materials"][0]["evidence_ids"]=[]; self.assertTrue(any("at least one evidence_id" in e for e in compile_dossier(p)["errors"]))
    def test_unknown_evidence_reference(self):
        p=sample(); p["materials"][0]["evidence_ids"]=["NOPE"]; self.assertTrue(any("unknown evidence_id" in e for e in compile_dossier(p)["errors"]))
    def test_evidence_must_match_material(self):
        p=sample(); p["rights_evidence"][0]["material_id"]="MAT-OTHER"; self.assertTrue(any("belongs to another material" in e for e in compile_dossier(p)["errors"]))
    def test_evidence_reviewer_must_be_team_member(self):
        p=sample(); p["rights_evidence"][0]["checked_by"]="OUTSIDER"; self.assertTrue(any("checker must belong to team" in e for e in compile_dossier(p)["errors"]))
    def test_material_reviewer_must_be_team_member(self):
        p=sample(); p["materials"][0]["reviewer_id"]="OUTSIDER"; self.assertTrue(any("reviewer must belong to team" in e for e in compile_dossier(p)["errors"]))
    def test_bad_source_url(self):
        p=sample(); p["materials"][0]["source_url"]="file:///tmp/x"; self.assertTrue(any("source_url must be http(s)" in e for e in compile_dossier(p)["errors"]))
    def test_intended_use_must_be_explicit(self):
        p=sample(); p["materials"][0]["permitted_uses"]=["internal_reference"]; self.assertTrue(any("not in permitted_uses" in e for e in compile_dossier(p)["errors"]))
    def test_modification_permission_must_be_boolean(self):
        p=sample(); p["materials"][0]["modification_allowed"]="yes"; self.assertTrue(any("modification_allowed must be boolean" in e for e in compile_dossier(p)["errors"]))
    def test_commercial_permission_must_be_boolean(self):
        p=sample(); p["materials"][0]["commercial_use_allowed"]=None; self.assertTrue(any("commercial_use_allowed must be boolean" in e for e in compile_dossier(p)["errors"]))
    def test_duplicate_material_ids(self):
        p=sample(); p["materials"].append(dict(p["materials"][0])); self.assertTrue(any("duplicate materials id" in e for e in compile_dossier(p)["errors"]))
    def test_deterministic_hash(self): self.assertEqual(compile_dossier(sample())["copyright_clearance_sha256"],compile_dossier(sample())["copyright_clearance_sha256"])
    def test_content_change_changes_hash(self):
        p=sample(); h=compile_dossier(p)["copyright_clearance_sha256"]; p["materials"][0]["territories"]=["DE"]; self.assertNotEqual(h,compile_dossier(p)["copyright_clearance_sha256"])
    def test_empty_materials_needs_input(self):
        p=sample(); p["materials"]=[]; self.assertEqual(compile_dossier(p)["status"],"NEEDS_INPUT")
    def test_counts(self): self.assertEqual(compile_dossier(sample())["counts"],{"materials":1,"rights_evidence":1})

if __name__=="__main__": unittest.main()
