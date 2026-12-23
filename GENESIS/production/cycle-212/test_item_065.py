import unittest

from item_065_animatic_expressiveness import (
    MIN_SCENE_CANDIDATES,
    SOURCE_TITLE,
    check_animatic_expressiveness,
)
from test_item_061 import package


def scenes(prefix):
    return [
        {
            "scene_ref": f"{prefix}-S1",
            "expressive_action": "Ant lifts ten times its own weight",
            "animation_techniques": ["squash-and-stretch", "exaggeration"],
        },
        {
            "scene_ref": f"{prefix}-S2",
            "expressive_action": "Pairing chains snap into a pattern",
            "animation_techniques": ["secondary motion", "rhythm"],
        },
    ]


def inputs(verdicts=None):
    pkg = package()
    verdicts = verdicts or {"V1": "PASS", "V2": "PASS", "V3": "PASS"}
    checks = []
    for vid, verdict in verdicts.items():
        if verdict == "PASS":
            checks.append({
                "variant_id": vid,
                "verdict": "PASS",
                "scene_candidates": scenes(vid),
                "evidence_refs": [f"ANIM-EVID-{vid}"],
            })
        else:
            checks.append({
                "variant_id": vid,
                "verdict": "FAIL",
                "findings": [f"{vid} has no scenes expressible through animation alone"],
                "evidence_refs": [f"ANIM-EVID-{vid}"],
            })
    return {
        "variants_package": pkg,
        "variants_package_sha256": pkg["variants_sha256"],
        "checks": checks,
        "checked_by": "Animation Lead",
    }


class AnimaticExpressiveness065Tests(unittest.TestCase):
    def test_verbatim_source_title(self):
        self.assertEqual(
            SOURCE_TITLE,
            "Проверка возможности создания выразительных анимационных сцен.")

    def test_all_pass(self):
        self.assertEqual(check_animatic_expressiveness(inputs())["gate_status"], "PASS")

    def test_single_fail_fails_gate(self):
        result = check_animatic_expressiveness(
            inputs({"V1": "PASS", "V2": "FAIL", "V3": "PASS"}))
        self.assertEqual(result["gate_status"], "FAIL")
        self.assertEqual(result["per_variant"]["V2"], "FAIL")

    def test_deterministic_hash(self):
        self.assertEqual(check_animatic_expressiveness(inputs())["gate_sha256"],
                         check_animatic_expressiveness(inputs())["gate_sha256"])

    def test_sha_binding_enforced(self):
        data = inputs()
        data["variants_package_sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            check_animatic_expressiveness(data)

    def test_wrong_upstream_item(self):
        data = inputs()
        data["variants_package"]["item_id"] = "GEN-PROD-059"
        with self.assertRaises(ValueError):
            check_animatic_expressiveness(data)

    def test_missing_check(self):
        data = inputs()
        data["checks"] = data["checks"][:2]
        with self.assertRaises(ValueError):
            check_animatic_expressiveness(data)

    def test_unknown_variant_check(self):
        data = inputs()
        data["checks"][0]["variant_id"] = "V9"
        with self.assertRaises(ValueError):
            check_animatic_expressiveness(data)

    def test_waive_not_allowed(self):
        data = inputs()
        data["checks"][0]["verdict"] = "WAIVED"
        with self.assertRaises(ValueError):
            check_animatic_expressiveness(data)

    def test_pass_requires_min_scene_candidates(self):
        data = inputs()
        data["checks"][0]["scene_candidates"] = data["checks"][0]["scene_candidates"][:1]
        with self.assertRaises(ValueError):
            check_animatic_expressiveness(data)

    def test_pass_requires_min_constant_is_two(self):
        self.assertEqual(MIN_SCENE_CANDIDATES, 2)

    def test_duplicate_scene_ref_rejected(self):
        data = inputs()
        data["checks"][0]["scene_candidates"][1]["scene_ref"] = \
            data["checks"][0]["scene_candidates"][0]["scene_ref"]
        with self.assertRaises(ValueError):
            check_animatic_expressiveness(data)

    def test_empty_techniques_rejected(self):
        data = inputs()
        data["checks"][0]["scene_candidates"][0]["animation_techniques"] = []
        with self.assertRaises(ValueError):
            check_animatic_expressiveness(data)

    def test_fail_requires_findings(self):
        data = inputs({"V1": "FAIL", "V2": "PASS", "V3": "PASS"})
        data["checks"][0]["findings"] = []
        with self.assertRaises(ValueError):
            check_animatic_expressiveness(data)

    def test_author_cannot_check(self):
        data = inputs()
        data["checked_by"] = "Writer A"
        with self.assertRaises(ValueError):
            check_animatic_expressiveness(data)

    def test_empty_evidence_rejected(self):
        data = inputs()
        data["checks"][0]["evidence_refs"] = []
        with self.assertRaises(ValueError):
            check_animatic_expressiveness(data)

    def test_unknown_input_field(self):
        data = inputs()
        data["extra"] = 1
        with self.assertRaises(ValueError):
            check_animatic_expressiveness(data)


if __name__ == "__main__":
    unittest.main()
