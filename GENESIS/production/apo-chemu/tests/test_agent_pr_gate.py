# -*- coding: utf-8 -*-
import copy
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import agent_pr_gate as g  # noqa: E402

APO = "GENESIS/production/apo-chemu"
RULES = json.loads((HERE.parent / "AGENT_WORK_RULES.json").read_text(encoding="utf-8"))
REAL_PIPE = json.loads((HERE.parent / "PRODUCTION_PIPELINE.json").read_text(encoding="utf-8"))


def pipe(**status):
    """Конвейер из двух изделий. status: 'p1G4'='PASS' и т.д."""
    def gates(prefix):
        return {f"G{i}": {"status": status.get(f"{prefix}G{i}", "PASS" if i < 4 else "NOT_STARTED"),
                          "evidence": [], "signoff": None} for i in range(8)}
    return {"version": "1", "updated": "x", "progress_snapshot": {},
            "products": {"apo-chemu-003": {"title": "t", "gates": gates("p3")}}}


class Glob(unittest.TestCase):
    def test_double_star(self):
        self.assertTrue(g.glob_match(f"{APO}/assets/audio/ep003/**", f"{APO}/assets/audio/ep003/a/b.wav"))
        self.assertFalse(g.glob_match(f"{APO}/assets/audio/ep003/**", f"{APO}/assets/audio/ep002/a.wav"))

    def test_single_star_no_slash(self):
        self.assertTrue(g.glob_match(f"{APO}/X_*.md", f"{APO}/X_1.md"))
        self.assertFalse(g.glob_match(f"{APO}/X_*.md", f"{APO}/sub/X_1.md"))

    def test_expand(self):
        out = g.expand(["{ep}/{pilot}/{episode}/{episode_short}"], "apo-chemu-003")
        self.assertEqual(out, ["ep003/PILOT_003/EPISODE_003/EP003"])


class State(unittest.TestCase):
    def test_open_in_review_accepted(self):
        p = pipe()
        self.assertEqual(g.gate_state(RULES, p, {}, "apo-chemu-003", "G4"), "open")
        p = pipe(p3G4="PASS")
        self.assertEqual(g.gate_state(RULES, p, {}, "apo-chemu-003", "G4"), "in_review")
        rv = {"apo-chemu-003:G4": [(1, {"verdict": "accepted"})]}
        self.assertEqual(g.gate_state(RULES, p, rv, "apo-chemu-003", "G4"), "accepted")

    def test_changes_requested_overrides_pass(self):
        p = pipe(p3G4="PASS")
        rv = {"apo-chemu-003:G4": [(1, {"verdict": "changes_requested"})]}
        self.assertEqual(g.gate_state(RULES, p, rv, "apo-chemu-003", "G4"), "changes_requested")

    def test_legacy_pass_is_accepted(self):
        self.assertEqual(g.gate_state(RULES, pipe(), {}, "apo-chemu-003", "G3"), "accepted")


class Work(unittest.TestCase):
    P = "apo-chemu-003"

    def run_work(self, role="sound_designer", gate="G4", changed=None, base=None, head=None, reviews=None):
        base = base or pipe()
        return g.check_work(RULES, base, head or base, reviews or {}, role, self.P, gate,
                            changed or [f"{APO}/assets/audio/ep003/a.wav"])

    def test_ok(self):
        self.assertEqual(self.run_work(), [])

    def test_wrong_role(self):
        self.assertTrue(any("не владеет" in e for e in self.run_work(role="animatic_editor")))

    def test_outside_scope(self):
        e = self.run_work(changed=[f"{APO}/assets/audio/ep002/a.wav"])
        self.assertTrue(any("вне области" in x for x in e))

    def test_forbidden_paths(self):
        for f in (".github/workflows/x.yml", "AGENTS.md", f"{APO}/agent_pr_gate.py",
                  f"{APO}/reviews/apo-chemu-003__G4.r1.json", "dm/state.json"):
            self.assertTrue(any("запрещённый" in x for x in self.run_work(changed=[f])), f)

    def test_previous_gate_not_accepted(self):
        base = pipe(p3G4="PASS")  # G4 сдан, но не принят ревью
        e = self.run_work(role="animatic_editor", gate="G5", base=base,
                          changed=[f"{APO}/assets/video/ep003/a.mp4"])
        self.assertTrue(any("не приняты" in x for x in e))

    def test_next_gate_opens_after_acceptance(self):
        base = pipe(p3G4="PASS")
        rv = {"apo-chemu-003:G4": [(1, {"verdict": "accepted"})]}
        e = self.run_work(role="animatic_editor", gate="G5", base=base, reviews=rv,
                          changed=[f"{APO}/assets/video/ep003/a.mp4"])
        self.assertEqual(e, [])

    def test_frozen_while_in_review(self):
        e = self.run_work(base=pipe(p3G4="PASS"))
        self.assertTrue(any("не принимается" in x for x in e))

    def test_assignee_cannot_set_signoff(self):
        base = pipe()
        head = copy.deepcopy(base)
        head["products"][self.P]["gates"]["G4"].update(status="PASS", signoff="я сам")
        e = self.run_work(base=base, head=head, changed=[g.PIPE])
        self.assertTrue(any("signoff" in x for x in e))

    def test_assignee_may_set_own_gate_status(self):
        base = pipe()
        head = copy.deepcopy(base)
        head["products"][self.P]["gates"]["G4"]["status"] = "PASS"
        head["updated"] = "y"
        self.assertEqual(self.run_work(base=base, head=head, changed=[g.PIPE]), [])

    def test_cannot_touch_other_gate_in_registry(self):
        base = pipe()
        head = copy.deepcopy(base)
        head["products"][self.P]["gates"]["G7"]["status"] = "PASS"
        e = self.run_work(base=base, head=head, changed=[g.PIPE])
        self.assertTrue(any("вне своих ворот" in x for x in e))


class Review(unittest.TestCase):
    P, G = "apo-chemu-003", "G4"

    def doc(self, **kw):
        d = {"product": self.P, "gate": self.G, "reviewer_role": "science_editor", "verdict": "accepted",
             "date": "2026-12-18", "checklist": [{"item": "тексты песен сверены", "result": "pass"}],
             "findings": []}
        d.update(kw)
        return d

    def run_review(self, doc, role="science_editor", base=None, reviews=None, n=1):
        base = base or pipe(p3G4="PASS")
        f = f"{g.REVIEWS}/{self.P}__{self.G}.r{n}.json"
        return g.check_review(RULES, base, reviews or {}, role, self.P, self.G, [f],
                              lambda rel: json.dumps(doc) if rel == f else None)

    def test_ok(self):
        self.assertEqual(self.run_review(self.doc()), [])

    def test_executor_cannot_review_self(self):
        e = self.run_review(self.doc(reviewer_role="sound_designer"), role="sound_designer")
        self.assertTrue(any("совпадать с исполнителем" in x for x in e))

    def test_role_not_allowed(self):
        e = self.run_review(self.doc(reviewer_role="release_producer"), role="release_producer")
        self.assertTrue(any("не вправе" in x for x in e))

    def test_accepted_with_fail_item(self):
        d = self.doc(checklist=[{"item": "x", "result": "fail"}])
        self.assertTrue(any("fail" in x for x in self.run_review(d)))

    def test_accepted_requires_gate_pass(self):
        e = self.run_review(self.doc(), base=pipe())  # G4 не PASS
        self.assertTrue(any("не PASS" in x or "не принимается" in x for x in e))

    def test_changes_requested_needs_findings(self):
        d = self.doc(verdict="changes_requested", checklist=[{"item": "x", "result": "fail"}])
        self.assertTrue(any("findings" in x for x in self.run_review(d)))
        d["findings"] = [{"problem": "нет сведения", "required": "добавить микс"}]
        self.assertEqual(self.run_review(d), [])

    def test_must_be_single_next_numbered_file(self):
        e = g.check_review(RULES, pipe(p3G4="PASS"), {}, "science_editor", self.P, self.G,
                           [f"{g.REVIEWS}/{self.P}__{self.G}.r2.json"], lambda r: None)
        self.assertTrue(any("ровно один файл" in x for x in e))
        e = g.check_review(RULES, pipe(p3G4="PASS"), {}, "science_editor", self.P, self.G,
                           [f"{g.REVIEWS}/{self.P}__{self.G}.r1.json", "AGENTS.md"], lambda r: None)
        self.assertTrue(any("ровно один файл" in x for x in e))

    def test_no_second_review_after_accept(self):
        rv = {f"{self.P}:{self.G}": [(1, {"verdict": "accepted"})]}
        e = self.run_review(self.doc(), reviews=rv, n=2)
        self.assertTrue(any("не принимается" in x for x in e))


class Freeze(unittest.TestCase):
    def test_status_reports_pause(self):
        import argparse, contextlib, io, tempfile
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / APO).mkdir(parents=True)
            (root / g.RULES).write_text(json.dumps(RULES), encoding="utf-8")
            pl = pipe()
            pl["project_status"] = "PAUSED"
            (root / g.PIPE).write_text(json.dumps(pl), encoding="utf-8")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = g.cmd_status(argparse.Namespace(root=str(root)))
            out = json.loads(buf.getvalue())
            self.assertEqual(rc, 0)
            self.assertEqual(out["project_status"], "PAUSED")
            self.assertTrue(all(s == "PAUSED" for gates in out["episodes"].values() for s in gates.values()))


class Trailers(unittest.TestCase):
    def test_ok_missing_wrong(self):
        self.assertEqual(g.check_trailers(["a\n\nAgent-Role: sound_designer\n"], "sound_designer"), [])
        self.assertTrue(g.check_trailers(["a\n"], "sound_designer"))
        self.assertTrue(g.check_trailers(["a\n\nAgent-Role: other\n"], "sound_designer"))
        self.assertTrue(g.check_trailers([], "sound_designer"))


class RealRules(unittest.TestCase):
    def test_every_gate_has_role_reviewers_scope(self):
        for gate in g.GATES:
            self.assertIn(gate, RULES["roles"])
            self.assertTrue(RULES["reviewers"][gate], gate)
            self.assertNotIn(RULES["roles"][gate], RULES["reviewers"][gate], gate)
            self.assertTrue(RULES["scopes"][gate], gate)

    def test_roles_match_dispatcher_convention(self):
        self.assertEqual(RULES["roles"]["G4"], "sound_designer")
        self.assertEqual(RULES["roles"]["G7"], "release_producer")

    def test_scopes_do_not_overlap_forbidden(self):
        for gate, pats in RULES["scopes"].items():
            for pat in pats:
                sample = g.expand([pat.replace("**", "x").replace("*", "x")], "apo-chemu-001")[0]
                for forb in RULES["global_forbidden"]:
                    self.assertFalse(g.glob_match(forb, sample), f"{gate}: {pat} пересекает {forb}")

    def test_legacy_exempt_pairs_exist_in_real_pipeline(self):
        for key in RULES["legacy_exempt"]:
            prod, gate = key.split(":")
            self.assertIn(gate, REAL_PIPE["products"][prod]["gates"], key)

    def test_default_deny_for_unlisted_and_new_products(self):
        pl = pipe(p3G4="PASS")
        pl["products"]["apo-chemu-099"] = copy.deepcopy(pl["products"]["apo-chemu-003"])
        pl["products"]["apo-chemu-099"]["gates"]["G0"]["status"] = "PASS"
        # новое изделие без записи в правилах: PASS без ревью = in_review, а не accepted
        self.assertEqual(g.gate_state(RULES, pl, {}, "apo-chemu-099", "G0"), "in_review")
        # а legacy-ворота прежних изделий остаются accepted
        self.assertEqual(g.gate_state(RULES, pl, {}, "apo-chemu-003", "G0"), "accepted")

    def test_ep004_is_governed(self):
        for gate in g.GATES:
            self.assertNotIn(f"apo-chemu-004:{gate}", RULES["legacy_exempt"])

    def test_ep001_g4_g5_await_independent_review(self):
        for gate in ("G4", "G5"):
            self.assertEqual(g.gate_state(RULES, REAL_PIPE, {}, "apo-chemu-001", gate), "in_review")
        # пока G4/G5 не приняты, работа по G6 закрыта
        e = g.check_work(RULES, REAL_PIPE, REAL_PIPE, {}, "animation_postproduction", "apo-chemu-001", "G6",
                         [f"{APO}/assets/video/ep001/x.mp4"])
        self.assertTrue(any("не приняты" in x for x in e))

    def test_real_status_computes(self):
        for prod, p in REAL_PIPE["products"].items():
            for gate in g.GATES:
                self.assertIn(g.gate_state(RULES, REAL_PIPE, {}, prod, gate),
                              ("open", "in_review", "accepted"))


class FailClosedBranch(unittest.TestCase):
    """Refs #57: agent/review-ветка вне канона не должна проходить гейт молча.

    Старое поведение: ветка, не совпавшая с WORK_BRANCH/REVIEW_BRANCH,
    возвращала 0 ДО чтения реестра и проверки PAUSE (fail-open).
    Новое: пространство имён agent/* и review/* вне канона = BLOCKED (1).
    Ветки вне этих пространств (dependabot/*, fix/*, governance/*) по-прежнему
    не управляются политикой (0) — их CI-джоб вообще не запускает.
    """

    def _run(self, branch, root=".", base="origin/main", head="HEAD"):
        import argparse, contextlib, io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = g.cmd_check_pr(argparse.Namespace(root=root, base=base, head=head, branch=branch))
        return rc, buf.getvalue()

    def test_malformed_agent_branch_blocked_before_any_read(self):
        # имя как у PR #291: agent/genesis-r0-intent-spine-v11 — вне канона
        rc, out = self._run("agent/genesis-r0-intent-spine-v11")
        self.assertEqual(rc, 1)
        self.assertIn("BLOCKED", out)

    def test_malformed_review_branch_blocked(self):
        rc, out = self._run("review/some-role/ep003")  # нет сегмента ворот
        self.assertEqual(rc, 1)
        self.assertIn("BLOCKED", out)

    def test_non_agent_branch_not_governed(self):
        rc, out = self._run("dependabot/npm_and_yarn/prettier-3.10.3")
        self.assertEqual(rc, 0)
        self.assertIn("не управляется", out)

    def _git_repo(self, paused=False):
        import subprocess, tempfile
        d = tempfile.mkdtemp()
        self.addCleanup(lambda: __import__("shutil").rmtree(d, ignore_errors=True))

        def git(*a):
            subprocess.run(["git", "-C", d, *a], check=True, capture_output=True)

        git("init", "-q", "-b", "main")
        git("config", "user.email", "t@t.local")
        git("config", "user.name", "t")
        (Path(d) / APO).mkdir(parents=True)
        (Path(d) / g.RULES).write_text(json.dumps(RULES), encoding="utf-8")
        pl = pipe()
        if paused:
            pl["project_status"] = "PAUSED"
        (Path(d) / g.PIPE).write_text(json.dumps(pl), encoding="utf-8")
        git("add", "-A")
        git("commit", "-qm", "base")
        git("checkout", "-qb", "agent/sound_designer/apo-chemu-003/G4")
        (Path(d) / APO / "assets" / "audio" / "ep003").mkdir(parents=True)
        (Path(d) / APO / "assets" / "audio" / "ep003" / "a.wav").write_text("x", encoding="utf-8")
        git("add", "-A")
        git("commit", "-qm", "work\n\nAgent-Role: sound_designer")
        return d

    def test_pause_blocks_canonical_agent_branch(self):
        d = self._git_repo(paused=True)
        rc, out = self._run("agent/sound_designer/apo-chemu-003/G4", root=d, base="main")
        self.assertEqual(rc, 1)
        self.assertIn("GLOBAL FREEZE", out)

    def test_canonical_agent_branch_valid_work_passes(self):
        d = self._git_repo(paused=False)
        rc, out = self._run("agent/sound_designer/apo-chemu-003/G4", root=d, base="main")
        self.assertEqual(rc, 0)
        self.assertIn("нарушений нет", out)


if __name__ == "__main__":
    unittest.main()
