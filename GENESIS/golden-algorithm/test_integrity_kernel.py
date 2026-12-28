import unittest

from integrity_kernel import (
    Condition,
    IntegritySpec,
    Verdict,
    assess_trace,
    robust_successor_check,
)


class IntegrityKernelTests(unittest.TestCase):
    def setUp(self):
        self.spec = IntegritySpec(
            system_name="bounded-counter",
            boundary="one integer state x",
            mandatory=(Condition("x_nonnegative", lambda s: s["x"] >= 0),),
            identity=lambda trace: all(
                isinstance(s["x"], int) for s in trace
            ),
            scope_note="test fixture only",
        )

    def test_trace_confirmed_within_observed_scope(self):
        result = assess_trace(self.spec, [{"x": 0}, {"x": 1}, {"x": 2}])
        self.assertEqual(result.integrity, Verdict.CONFIRMED_WITHIN_SCOPE)
        self.assertEqual(result.identity, Verdict.CONFIRMED_WITHIN_SCOPE)
        self.assertEqual(result.checked_transitions, 2)

    def test_one_mandatory_condition_violation_fails(self):
        result = assess_trace(self.spec, [{"x": 0}, {"x": -1}])
        self.assertEqual(result.integrity, Verdict.VIOLATED)
        self.assertIn("state[1].x_nonnegative", result.violations)

    def test_missing_data_is_not_established(self):
        result = assess_trace(self.spec, [{"other": 1}])
        self.assertEqual(result.integrity, Verdict.NOT_ESTABLISHED)
        self.assertTrue(result.unknowns)

    def test_empty_criteria_cannot_confirm_integrity(self):
        spec = IntegritySpec("x", "x", mandatory=())
        result = assess_trace(spec, [{"x": 1}])
        self.assertEqual(result.integrity, Verdict.NOT_ESTABLISHED)

    def test_robust_check_rejects_any_bad_successor(self):
        result = robust_successor_check(
            self.spec,
            [{"x": 0}],
            lambda state: [{"x": 1}, {"x": -1}],
        )
        self.assertEqual(result.integrity, Verdict.VIOLATED)

    def test_robust_check_does_not_claim_identity(self):
        result = robust_successor_check(
            self.spec, [{"x": 0}], lambda state: [{"x": 1}]
        )
        self.assertEqual(result.integrity, Verdict.CONFIRMED_WITHIN_SCOPE)
        self.assertEqual(result.identity, Verdict.IDENTITY_NOT_ESTABLISHED)


if __name__ == "__main__":
    unittest.main()
