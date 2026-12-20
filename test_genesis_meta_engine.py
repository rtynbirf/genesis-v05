#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regression tests for the additive GENESIS meta-engine."""
import unittest

from genesis_meta_engine import (
    Goal, MetaEngineError, Operation, ProcessGenerator, accept,
    execute_plan, validate_plan, verify_evidence,
)


class MetaEngineTests(unittest.TestCase):
    def setUp(self):
        self.ops = (
            Operation("op-source", "1.0", {}, {"source": "text"}),
            Operation("op-transform", "1.0", {"source": "text"}, {"result": "text"},
                      ("transform",)),
        )

    def test_generates_route_for_goal_without_prebuilt_dag(self):
        plan = ProcessGenerator(self.ops).generate(Goal({"result": "text"}))
        self.assertEqual([s.operation_id for s in plan.steps],
                         ["op-source", "op-transform"])
        self.assertEqual(plan.steps[1].dependencies, ("op-source",))
        validate_plan(plan, self.ops)

    def test_executes_and_accepts_real_implementations(self):
        plan = ProcessGenerator(self.ops).generate(
            Goal({"result": "text"}, ("transform",)))
        result = execute_plan(plan, self.ops, {
            "op-source": lambda _: {"source": "hello"},
            "op-transform": lambda values: {"result": values["source"].upper()},
        })
        self.assertEqual(result.outputs["result"], "HELLO")
        self.assertTrue(verify_evidence(plan, result, self.ops))
        self.assertEqual(accept(plan, result, self.ops), "PASS")

    def test_missing_output_is_explicit(self):
        plan = ProcessGenerator(self.ops).generate(Goal({"absent": "text"}))
        self.assertEqual(plan.missing_outputs, ("absent",))
        self.assertEqual(accept(plan, None, self.ops), "FAIL")

    def test_missing_capability_is_explicit(self):
        plan = ProcessGenerator(self.ops).generate(Goal({"source": "text"}, ("unknown",)))
        self.assertEqual(plan.missing_capabilities, ("unknown",))
        with self.assertRaises(MetaEngineError):
            validate_plan(plan, self.ops)

    def test_missing_implementation_blocks_without_fake_success(self):
        plan = ProcessGenerator(self.ops).generate(Goal({"source": "text"}))
        result = execute_plan(plan, self.ops, {})
        self.assertEqual(result.status, "BLOCKED")
        self.assertEqual(accept(plan, result, self.ops), "BLOCKED")

    def test_output_contract_violation_rejected(self):
        plan = ProcessGenerator(self.ops).generate(Goal({"source": "text"}))
        with self.assertRaises(MetaEngineError):
            execute_plan(plan, self.ops, {"op-source": lambda _: {"wrong": "x"}})

    def test_dependency_order_is_enforced(self):
        plan = ProcessGenerator(self.ops).generate(Goal({"result": "text"}))
        bad = type(plan)(plan.schema, plan.goal, tuple(reversed(plan.steps)),
                         plan.missing_outputs, plan.missing_capabilities, plan.plan_sha256)
        with self.assertRaises(MetaEngineError):
            validate_plan(bad, self.ops)

    def test_type_mismatch_is_not_selected(self):
        ops = (Operation("wrong-type", "1", {}, {"source": "integer"}),)
        plan = ProcessGenerator(ops).generate(Goal({"source": "text"}))
        self.assertEqual(plan.missing_outputs, ("source",))

    def test_runtime_output_type_violation_rejected(self):
        plan = ProcessGenerator(self.ops).generate(Goal({"source": "text"}))
        with self.assertRaises(MetaEngineError):
            execute_plan(plan, self.ops, {"op-source": lambda _: {"source": 42}})

    def test_duplicate_operation_id_rejected(self):
        with self.assertRaises(MetaEngineError):
            ProcessGenerator((self.ops[0], self.ops[0]))

    def test_dependency_cycle_rejected(self):
        ops = (
            Operation("a", "1", {"b": "text"}, {"a": "text"}),
            Operation("b", "1", {"a": "text"}, {"b": "text"}),
        )
        with self.assertRaises(MetaEngineError):
            ProcessGenerator(ops).generate(Goal({"a": "text"}))

    def test_evidence_tampering_detected(self):
        plan = ProcessGenerator(self.ops).generate(Goal({"source": "text"}))
        result = execute_plan(plan, self.ops, {"op-source": lambda _: {"source": "ok"}})
        tampered = type(result)(result.status, {"source": "tampered"},
                                result.evidence, result.blocked)
        self.assertFalse(verify_evidence(plan, tampered, self.ops))
        self.assertEqual(accept(plan, tampered, self.ops), "FAIL")

    def test_missing_evidence_record_detected(self):
        plan = ProcessGenerator(self.ops).generate(Goal({"result": "text"}))
        result = execute_plan(plan, self.ops, {
            "op-source": lambda _: {"source": "x"},
            "op-transform": lambda values: {"result": values["source"] + "y"},
        })
        incomplete = type(result)(result.status, result.outputs, result.evidence[:-1], ())
        self.assertFalse(verify_evidence(plan, incomplete, self.ops))
        self.assertEqual(accept(plan, incomplete, self.ops), "FAIL")

    def test_plan_tampering_detected(self):
        plan = ProcessGenerator(self.ops).generate(Goal({"source": "text"}))
        tampered = type(plan)(plan.schema, Goal({"other": "text"}), plan.steps,
                              plan.missing_outputs, plan.missing_capabilities, plan.plan_sha256)
        with self.assertRaises(MetaEngineError):
            validate_plan(tampered, self.ops)

    def test_capability_only_operation_is_included(self):
        ops = (Operation("cap", "1", {}, {}, ("review",)),)
        plan = ProcessGenerator(ops).generate(Goal({}, ("review",)))
        self.assertEqual([s.operation_id for s in plan.steps], ["cap"])
        result = execute_plan(plan, ops, {"cap": lambda _: {}})
        self.assertEqual(accept(plan, result, ops), "PASS")


if __name__ == "__main__":
    unittest.main(verbosity=2)
