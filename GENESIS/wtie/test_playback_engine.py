import unittest
from playback_engine import validate_playback_profile


class TestPlaybackEngine(unittest.TestCase):
    def env(self):
        return {"environment_id":"PRIMARY-TV","class":"TV","importance":"PRIMARY",
                "rationale":"Initial candidate for living-room shared viewing",
                "evidence_type":"HYPOTHESIS",
                "capabilities":{"resolution":"UNKNOWN","hdr":"UNKNOWN",
                "color":"UNKNOWN","codec":"UNKNOWN","frame_rate":"UNKNOWN",
                "network":"UNKNOWN","audio":"UNKNOWN","interaction":"UNKNOWN",
                "orientation":"UNKNOWN","player":"UNKNOWN"},
                "accessibility":["captions","audio_description"]}

    def test_candidate_requires_research(self):
        result=validate_playback_profile({"environments":[self.env()]})
        self.assertEqual(result["status"],"NEEDS_RESEARCH")

    def test_requires_exactly_one_primary(self):
        env=self.env()
        env["importance"]="SECONDARY"
        result=validate_playback_profile({"environments":[env]})
        self.assertTrue(any("exactly one PRIMARY" in e for e in result["errors"]))

    def test_rejects_duplicate_ids(self):
        env=self.env()
        result=validate_playback_profile({"environments":[env,dict(env)]})
        self.assertTrue(any("duplicate" in e for e in result["errors"]))

    def test_separates_distribution_from_platform(self):
        result=validate_playback_profile({"environments":[self.env()],
                                          "distribution_format":"YouTube"})
        self.assertTrue(any("item 6" in w for w in result["warnings"]))

    def test_rejects_unknown_accessibility_flag(self):
        env=self.env()
        env["accessibility"]=["captions","invented"]
        result=validate_playback_profile({"environments":[env]})
        self.assertTrue(any("invalid accessibility" in e for e in result["errors"]))


if __name__=="__main__":
    unittest.main()
