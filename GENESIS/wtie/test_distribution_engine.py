import unittest
from distribution_engine import validate_distribution_plan


class TestDistributionEngine(unittest.TestCase):
    def channel(self):
        return {
            "channel_id":"PRIMARY","type":"VIDEO_PLATFORM","priority":"PRIMARY",
            "territory":"DE/EU","release_window":"TBD","business_model":"FREE",
            "owner":"release-producer","rationale":"Candidate pending review",
            "delivery_profile_ref":"PROFILE-TBD","policy_checked_at":"2026-12-18",
            "policy_source":"https://support.google.com/youtube/",
            "rights":{k:"CLEARED" for k in (
                "underlying_ip","script","artwork","music","voice_performance",
                "third_party_assets","ai_tool_terms")},
            "child_directed_compliance":"APPROVED",
            "ai_disclosure_decision":"NOT_REQUIRED_WITH_RATIONALE",
            "policy_current":True,"delivery_qc_passed":True,
            "human_release_approval":True
        }

    def test_complete_plan_ready_for_approval(self):
        result=validate_distribution_plan({"channels":[self.channel()]})
        self.assertEqual(result["status"],"READY_FOR_APPROVAL")

    def test_requires_exactly_one_primary(self):
        ch=self.channel()
        ch["priority"]="SECONDARY"
        result=validate_distribution_plan({"channels":[ch]})
        self.assertTrue(any("exactly one PRIMARY" in e for e in result["errors"]))

    def test_uncleared_music_blocks(self):
        ch=self.channel()
        ch["rights"]["music"]="PENDING"
        result=validate_distribution_plan({"channels":[ch]})
        self.assertTrue(any("music" in e and "not cleared" in e for e in result["errors"]))

    def test_missing_human_approval_blocks(self):
        ch=self.channel()
        ch["human_release_approval"]=False
        result=validate_distribution_plan({"channels":[ch]})
        self.assertTrue(any("human release approval" in e for e in result["errors"]))

    def test_duplicate_channel_id(self):
        ch=self.channel()
        result=validate_distribution_plan({"channels":[ch,dict(ch)]})
        self.assertTrue(any("duplicate channel_id" in e for e in result["errors"]))


if __name__=="__main__":
    unittest.main()
