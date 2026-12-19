import unittest
from format_engine import Candidate, evaluate_formats, approve_format, DIMENSIONS

def c(name, values=None, constraints=None):
    scores = {k: 0.5 for k in DIMENSIONS}
    scores.update(values or {})
    return Candidate(name, (name,), scores, constraints or {"rights": True})

class FormatEngineTests(unittest.TestCase):
    def test_preserves_incomparable_alternatives(self):
        film = c("feature", {"expressive_capacity": .9, "feasibility": .4})
        series = c("series", {"expressive_capacity": .6, "feasibility": .9})
        result = evaluate_formats([film, series])
        self.assertEqual({x.format_id for x in result.candidates}, {"feature", "series"})

    def test_hard_constraint_failure_cannot_be_scored_away(self):
        blocked = c("blocked", {"purpose_fit": 1.0}, {"rights": False})
        result = evaluate_formats([blocked])
        self.assertEqual(result.candidates, [])
        self.assertEqual(result.rejected, [blocked])

    def test_unknown_custom_format_is_allowed(self):
        custom = c("custom-immersive")
        result = evaluate_formats([custom], unknowns=["audience response"])
        self.assertEqual(result.candidates[0].format_id, "custom-immersive")
        self.assertIn("audience response", result.unknowns)

    def test_missing_dimensions_rejected(self):
        bad = Candidate("bad", ("bad",), {"purpose_fit": .5}, {"rights": True})
        with self.assertRaises(ValueError):
            evaluate_formats([bad])

    def test_approval_requires_human_action(self):
        package = evaluate_formats([c("short")])
        with self.assertRaises(PermissionError):
            approve_format(package, ["short"])
        approve_format(package, ["short"], human_approved=True)
        self.assertEqual(package.decision_status, "APPROVED")

    def test_dominated_candidate_removed(self):
        strong = c("strong", {k: .9 for k in DIMENSIONS})
        weak = c("weak", {k: .4 for k in DIMENSIONS})
        result = evaluate_formats([strong, weak])
        self.assertEqual([x.format_id for x in result.candidates], ["strong"])

if __name__ == "__main__":
    unittest.main()
