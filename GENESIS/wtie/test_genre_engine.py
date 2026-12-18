import unittest
from genre_engine import validate_genre_record


class TestGenreEngine(unittest.TestCase):
    def base(self):
        return {"status":"APPROVED","primary_genre":"ADVENTURE",
                "secondary_genres":[],"audience_promise":"A curious, hopeful journey",
                "evidence":["protagonist goal","journey conflict","resolution"],
                "conventions":[{"decision":"HONOR"}],
                "audience_age_reviewed":True,"human_approved":True}

    def test_complete_record(self):
        self.assertEqual(validate_genre_record(self.base())["status"],"READY_FOR_APPROVAL")

    def test_animation_is_not_genre(self):
        r=self.base()
        r["is_animation_medium_mistaken_for_genre"]=True
        self.assertEqual(validate_genre_record(r)["status"],"BLOCKED")

    def test_approved_requires_primary(self):
        r=self.base()
        r["primary_genre"]=""
        self.assertEqual(validate_genre_record(r)["status"],"BLOCKED")

    def test_subversion_requires_rationale_warning(self):
        r=self.base()
        r["conventions"]=[{"decision":"SUBVERT"}]
        self.assertIn("needs rationale", " ".join(validate_genre_record(r)["warnings"]))

    def test_age_review_is_separate(self):
        r=self.base()
        r["audience_age_reviewed"]=False
        self.assertIn("age suitability", " ".join(validate_genre_record(r)["warnings"]))


if __name__ == "__main__":
    unittest.main()
