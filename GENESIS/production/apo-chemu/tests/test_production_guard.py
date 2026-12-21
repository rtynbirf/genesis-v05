# -*- coding: utf-8 -*-
import ast
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
APO = HERE.parent
ROOT = APO.parents[2]
sys.path.insert(0, str(APO / "scripts"))
from production_guard import ensure_production_active  # noqa: E402


def write(directory, state, log=None):
    path = Path(directory) / "pipeline.json"
    path.write_text(json.dumps(state), encoding="utf-8")
    if log is not None:
        (Path(directory) / "DECISIONS_LOG.md").write_text(log, encoding="utf-8")
    return path


class ProductionGuardTests(unittest.TestCase):
    def test_explicit_active_allows_engine(self):
        with tempfile.TemporaryDirectory() as d:
            ensure_production_active(write(d, {"project_status": "ACTIVE"}))

    def test_paused_blocks_engine(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(RuntimeError, "PAUSED"):
                ensure_production_active(write(d, {"project_status": "PAUSED"}))

    def test_missing_status_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(RuntimeError, "None"):
                ensure_production_active(write(d, {"products": {}}))

    def test_invalid_json_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "pipeline.json"
            path.write_text("{", encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "cannot be verified"):
                ensure_production_active(path)

    def test_missing_file_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(RuntimeError, "missing"):
                ensure_production_active(Path(d) / "absent.json")

    def test_active_status_with_active_freeze_still_blocks(self):
        # одного поля project_status мало: пауза снимается только вместе с заморозкой
        with tempfile.TemporaryDirectory() as d:
            state = {"project_status": "ACTIVE", "operational_freeze": {"status": "ACTIVE"}}
            with self.assertRaisesRegex(RuntimeError, "not LIFTED"):
                ensure_production_active(write(d, state))

    def test_lifted_without_logged_decision_blocks(self):
        with tempfile.TemporaryDirectory() as d:
            state = {"project_status": "ACTIVE",
                     "operational_freeze": {"status": "LIFTED", "lift_decision": "РШ-099"}}
            with self.assertRaisesRegex(RuntimeError, "not recorded"):
                ensure_production_active(write(d, state, log="| РШ-027 | пауза |"))

    def test_lifted_with_logged_decision_allows(self):
        with tempfile.TemporaryDirectory() as d:
            state = {"project_status": "ACTIVE",
                     "operational_freeze": {"status": "LIFTED", "lift_decision": "РШ-099"}}
            ensure_production_active(write(d, state, log="| РШ-099 | снятие паузы |"))

    def test_real_repository_state_is_blocked_now(self):
        with self.assertRaises(RuntimeError):
            ensure_production_active(APO / "PRODUCTION_PIPELINE.json")


class NoBypassTests(unittest.TestCase):
    """Статическая защита: ни одна стадия производства не запускается мимо guard."""

    def test_every_engine_stage_is_decorated(self):
        tree = ast.parse((APO / "scripts" / "real_video_engine.py").read_text(encoding="utf-8"))
        stages = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name.startswith("stage_")]
        self.assertGreaterEqual(len(stages), 6)
        for fn in stages:
            names = {d.id for d in fn.decorator_list if isinstance(d, ast.Name)}
            self.assertIn("requires_active", names, f"{fn.name} без guard")

    def test_every_ffmpeg_script_references_guard(self):
        offenders = []
        for p in ROOT.rglob("*.py"):
            rel = p.relative_to(ROOT).as_posix()
            if "/tests/" in f"/{rel}" or p.name == "production_guard.py" or rel.startswith("."):
                continue
            try:
                text = p.read_text(encoding="utf-8")
            except (OSError, UnicodeError):
                continue
            if "ffmpeg" in text and "subprocess" in text and "production_guard" not in text:
                offenders.append(rel)
        self.assertEqual(offenders, [], "скрипты с ffmpeg без production_guard")


if __name__ == "__main__":
    unittest.main()
