import unittest
from types import SimpleNamespace as NS

import intent_runtime
from previs_capability import animatic, storyboard
from previs_qc import check_animatic, previs_qc


def art(content, h):
    return NS(content=content, content_hash=h)


STORY = {"kind": "story_package", "beats": [{"id": "B1", "text": "a"}, {"id": "B2", "text": "b"}]}


def chain():
    sb = storyboard({}, {"s": art(STORY, "h-story")})
    an = animatic({"seconds_per_panel": 1.5}, {"b": art(sb, "h-sb")})
    return sb, an


class PrevisQC(unittest.TestCase):
    def test_pass(self):
        sb, an = chain()
        r = previs_qc({}, {"b": art(sb, "h-sb"), "a": art(an, "h-an")})
        self.assertTrue(r["passed"])
        self.assertEqual(r["checked"], ["storyboard", "animatic"])

    def test_media_not_null_fails(self):
        sb, an = chain()
        an["media"] = "x.mp4"
        with self.assertRaises(intent_runtime.ContractError):
            previs_qc({}, {"a": art(an, "h-an")})

    def test_bad_duration_types(self):
        for bad in ("2", None, float("nan"), True, -1, 0):
            _, an = chain()
            an["frames"][0]["duration_s"] = bad
            self.assertTrue(check_animatic(an), bad)

    def test_gap_and_overlap(self):
        _, an = chain()
        an["frames"][1]["start_s"] = 9.0
        self.assertTrue(any("gap" in i for i in check_animatic(an)))
        _, an = chain()
        an["frames"][1]["start_s"] = 0.5
        self.assertTrue(any("overlap" in i for i in check_animatic(an)))

    def test_duration_mismatch(self):
        _, an = chain()
        an["duration_s"] = 99
        self.assertTrue(any("sum of frames" in i for i in check_animatic(an)))

    def test_unknown_panel_and_dup_ids(self):
        sb, an = chain()
        an["frames"][0]["panel_id"] = "NOPE"
        with self.assertRaises(intent_runtime.ContractError):
            previs_qc({}, {"b": art(sb, "h-sb"), "a": art(an, "h-an")})
        sb, an = chain()
        sb["panels"][1]["id"] = sb["panels"][0]["id"]
        with self.assertRaises(intent_runtime.ContractError):
            previs_qc({}, {"b": art(sb, "h-sb")})

    def test_hash_link_mismatch(self):
        sb, an = chain()
        an["parent_storyboard_hash"] = "other"
        with self.assertRaises(intent_runtime.ContractError):
            previs_qc({}, {"b": art(sb, "h-sb"), "a": art(an, "h-an")})

    def test_no_parents(self):
        with self.assertRaises(intent_runtime.ContractError):
            previs_qc({}, {})


class Hardening(unittest.TestCase):
    def test_bad_seconds_per_panel(self):
        sb, _ = chain()
        for bad in (0, -1, float("nan"), float("inf"), True, "2"):
            with self.assertRaises(intent_runtime.ContractError):
                animatic({"seconds_per_panel": bad}, {"b": art(sb, "h-sb")})

    def test_explicit_frames_validated(self):
        for frames in ([{"id": "F1", "duration_s": -1}], [{"id": "F1"}], ["x"]):
            with self.assertRaises(intent_runtime.ContractError):
                animatic({"frames": frames}, {})

    def test_duplicate_panel_ids_rejected(self):
        p = {"id": "P1", "description": "d"}
        with self.assertRaises(intent_runtime.ContractError):
            storyboard({"panels": [p, dict(p)]}, {})

    def test_shim_reexports_canonical(self):
        import production_capabilities as pc
        self.assertIs(pc.storyboard, storyboard)
        self.assertIs(pc.animatic, animatic)


if __name__ == "__main__":
    unittest.main()
