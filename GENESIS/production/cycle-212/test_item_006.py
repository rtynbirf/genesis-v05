import importlib.util,sys,unittest
from pathlib import Path
P=Path(__file__).with_name("item_006_distribution_classifier.py");S=importlib.util.spec_from_file_location("item006",P);M=importlib.util.module_from_spec(S);sys.modules[S.name]=M;S.loader.exec_module(M)
ALIGN={"viewing_platforms_reviewed":True,"technical_delivery_reviewed":True,"rights_reviewed":True,"accessibility_reviewed":True}
BASE={"distribution":{"primary_channel":{"name":"YouTube","category":"youtube"},"release_model":"on_demand","release_territories":["Netherlands"],"localization_languages":["Russian"],"rights_status":"OWNED_OR_CLEARED","rationale":"Direct access for the intended audience.","platform_alignment":ALIGN}}
class DistributionTests(unittest.TestCase):
 def test_complete_record_ready(self):self.assertEqual(M.classify(BASE).status,"READY_FOR_APPROVAL")
 def test_missing_primary_needs_input(self):self.assertEqual(M.classify({"distribution":{}}).status,"NEEDS_INPUT")
 def test_unknown_channel_rejected(self):
  with self.assertRaises(ValueError):M.classify({"distribution":{"primary_channel":{"name":"X","category":"teleport"}}})
 def test_duplicate_channel_rejected(self):
  b={"distribution":{"primary_channel":{"name":"YouTube","category":"youtube"},"secondary_channels":[{"name":"youtube","category":"social_network"}]}}
  with self.assertRaises(ValueError):M.classify(b)
 def test_unknown_rights_needs_input(self):
  b={"distribution":{**BASE["distribution"],"rights_status":"UNKNOWN"}}
  self.assertEqual(M.classify(b).status,"NEEDS_INPUT")
 def test_license_required_needs_review(self):
  b={"distribution":{**BASE["distribution"],"rights_status":"LICENSE_REQUIRED"}}
  self.assertEqual(M.classify(b).status,"NEEDS_REVIEW")
 def test_missing_alignment_needs_review(self):
  b={"distribution":{**BASE["distribution"],"platform_alignment":{}}}
  self.assertEqual(M.classify(b).status,"NEEDS_REVIEW")
 def test_invalid_model_rejected(self):
  b={"distribution":{**BASE["distribution"],"release_model":"whenever"}}
  with self.assertRaises(ValueError):M.classify(b)
 def test_valid_approval_locks(self):
  b={"distribution":{**BASE["distribution"],"decision":{"status":"APPROVED","approved_by":"producer","approved_at":"2026-12-19T00:00:00Z"}}}
  self.assertEqual(M.classify(b).status,"LOCKED")
 def test_playback_platform_is_distinct(self):
  self.assertEqual(M.ITEM_ID,"GEN-PROD-006")
  self.assertNotEqual(M.ITEM_ID,"GEN-PROD-005")
  self.assertIn("primary_channel",BASE["distribution"])
  self.assertIn("GEN-PROD-005",M.classify(BASE).distinction_from_viewing_platform)

 def test_approval_rejects_malformed_timestamp(self):
  b={"distribution":{**BASE["distribution"],"decision":{"status":"APPROVED","approved_by":"producer","approved_at":"not-a-date"}}}
  self.assertEqual(M.classify(b).status,"NEEDS_REVIEW")
  self.assertIsNone(M.classify(b).decision)
 def test_approval_rejects_timezone_naive_timestamp(self):
  b={"distribution":{**BASE["distribution"],"decision":{"status":"APPROVED","approved_by":"producer","approved_at":"2026-12-19T00:00:00"}}}
  self.assertEqual(M.classify(b).status,"NEEDS_REVIEW")
if __name__=="__main__":unittest.main()
