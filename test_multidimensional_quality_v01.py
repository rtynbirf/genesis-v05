import unittest
from multidimensional_quality_v01 import QualityEvidenceError, assess_quality, pareto_dominates, pareto_front

ARTIFACT, EVIDENCE = "a" * 64, "b" * 64
POLICY = {"identity": 0.8, "motion": 0.7, "composition": 0.75}

def measurements():
    return [
        {"dimension":"identity","score":0.9,"evidence_sha256":EVIDENCE,"method":"reference-consistency-v1","sample_count":8},
        {"dimension":"motion","score":0.8,"evidence_sha256":EVIDENCE,"method":"temporal-coherence-v1","sample_count":12},
        {"dimension":"composition","score":0.75,"evidence_sha256":EVIDENCE,"method":"layout-rubric-v1","sample_count":4},
    ]

class QualityEvidenceTests(unittest.TestCase):
    def assess(self, **overrides):
        args = dict(artifact_sha256=ARTIFACT, producer_id="renderer", evaluator_id="independent-qa",
                    evaluator_version="1", measurements=measurements(), policy=POLICY)
        args.update(overrides)
        return assess_quality(**args)
    def test_all_dimensions_pass_without_scalar_score(self):
        report=self.assess()
        self.assertEqual(report["status"],"PASS")
        self.assertEqual(set(report["dimensions"]),set(POLICY))
        self.assertNotIn("overall_score",report)
        self.assertEqual(len(report["report_sha256"]),64)
    def test_missing_dimension_is_unknown(self):
        report=self.assess(measurements=measurements()[:2])
        self.assertEqual(report["status"],"UNKNOWN")
        self.assertEqual(report["missing_dimensions"],["composition"])
    def test_below_threshold_fails(self):
        items=measurements(); items[0]["score"]=0.79
        report=self.assess(measurements=items)
        self.assertEqual(report["status"],"FAIL")
        self.assertEqual(report["failed_dimensions"],["identity"])
    def test_generator_cannot_grade_itself(self):
        with self.assertRaisesRegex(QualityEvidenceError,"independent"):
            self.assess(evaluator_id="renderer")
    def test_rejects_non_finite_boolean_and_out_of_range_scores(self):
        for value in (True,float("nan"),float("inf"),-0.1,1.1):
            items=measurements(); items[0]["score"]=value
            with self.subTest(value=value), self.assertRaises(QualityEvidenceError):
                self.assess(measurements=items)
    def test_rejects_malformed_evidence_digest(self):
        items=measurements(); items[0]["evidence_sha256"]="not-a-digest"
        with self.assertRaises(QualityEvidenceError): self.assess(measurements=items)
    def test_rejects_duplicate_and_undeclared_dimensions(self):
        with self.assertRaisesRegex(QualityEvidenceError,"duplicate"):
            self.assess(measurements=measurements()+[measurements()[0]])
        items=measurements(); items[0]["dimension"]="vibes"
        with self.assertRaisesRegex(QualityEvidenceError,"undeclared"):
            self.assess(measurements=items)
    def test_pareto_dominance_requires_all_dimensions(self):
        self.assertTrue(pareto_dominates({"identity":0.9,"motion":0.8},{"identity":0.8,"motion":0.8}))
        self.assertFalse(pareto_dominates({"identity":0.9,"motion":0.7},{"identity":0.8,"motion":0.8}))
    def test_pareto_front_preserves_tradeoffs(self):
        a={"id":"A","scores":{"identity":0.9,"motion":0.7}}
        b={"id":"B","scores":{"identity":0.8,"motion":0.9}}
        c={"id":"C","scores":{"identity":0.7,"motion":0.6}}
        self.assertEqual(pareto_front([a,b,c]),[a,b])
    def test_pareto_rejects_dimension_mismatch(self):
        with self.assertRaises(QualityEvidenceError):
            pareto_front([{"id":"A","scores":{"identity":0.9}},{"id":"B","scores":{"motion":0.8}}])

if __name__ == "__main__":
    unittest.main()
