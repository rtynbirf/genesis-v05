import unittest
from item_047_reference_library import compile_dossier
def sample():
 return {"project_id":"DEMO-047","team_member_ids":["RESEARCH","PROD"],"references":[{"id":"REF1","kind":"visual","title":"Sample visual","creator_or_origin":"Example creator","source_url":"https://example.invalid/ref","accessed_on":"2026-01-01","purpose":"style_reference","status":"verified","recorded_by":"RESEARCH","limitations":"Synthetic placeholder","tags":["palette"],"rights_record_ids":["RIGHTS-1"],"verification_note":"Synthetic record only"}],"collections":[{"id":"COL1","title":"Visual direction","description":"Example collection","owner_id":"PROD","reference_ids":["REF1"],"created_on":"2026-01-01"}]}
class Reference047Tests(unittest.TestCase):
 def test_valid(self): self.assertEqual(compile_dossier(sample())["status"],"OPEN_ANALYSIS")
 def test_request(self):
  p=sample();p["decision"]={"requested":True};self.assertEqual(compile_dossier(p)["status"],"READY_FOR_APPROVAL")
 def test_lock(self):
  p=sample();p["decision"]={"approved":True,"approved_by":"PROD","decision_ref":"DEC-47"};self.assertEqual(compile_dossier(p)["status"],"LOCKED")
 def test_unverified_warning(self):
  p=sample();p["references"][0]["status"]="unverified";self.assertTrue(compile_dossier(p)["warnings"])
 def test_disputed_warning(self):
  p=sample();p["references"][0]["status"]="disputed";self.assertTrue(compile_dossier(p)["warnings"])
 def test_verified_note_required(self):
  p=sample();p["references"][0]["verification_note"]="";self.assertTrue(compile_dossier(p)["errors"])
 def test_unknown_collection_reference(self):
  p=sample();p["collections"][0]["reference_ids"]=["NO"];self.assertTrue(compile_dossier(p)["errors"])
 def test_recorder_membership(self):
  p=sample();p["references"][0]["recorded_by"]="OUT";self.assertTrue(compile_dossier(p)["errors"])
 def test_owner_membership(self):
  p=sample();p["collections"][0]["owner_id"]="OUT";self.assertTrue(compile_dossier(p)["errors"])
 def test_bad_url(self):
  p=sample();p["references"][0]["source_url"]="file:///x";self.assertTrue(compile_dossier(p)["errors"])
 def test_duplicate_reference(self):
  p=sample();p["references"].append(dict(p["references"][0]));self.assertTrue(compile_dossier(p)["errors"])
 def test_bad_kind(self):
  p=sample();p["references"][0]["kind"]="unknown-kind";self.assertTrue(compile_dossier(p)["errors"])
 def test_bad_purpose(self):
  p=sample();p["references"][0]["purpose"]="unknown-purpose";self.assertTrue(compile_dossier(p)["errors"])
 def test_duplicate_collection_links(self):
  p=sample();p["collections"][0]["reference_ids"]=["REF1","REF1"];self.assertTrue(compile_dossier(p)["errors"])
 def test_empty_refs(self):
  p=sample();p["references"]=[];self.assertEqual(compile_dossier(p)["status"],"NEEDS_INPUT")
 def test_deterministic_hash(self): self.assertEqual(compile_dossier(sample())["reference_library_sha256"],compile_dossier(sample())["reference_library_sha256"])
 def test_content_changes_hash(self):
  p=sample();h=compile_dossier(p)["reference_library_sha256"];p["references"][0]["title"]="Changed";self.assertNotEqual(h,compile_dossier(p)["reference_library_sha256"])
if __name__=="__main__": unittest.main()
