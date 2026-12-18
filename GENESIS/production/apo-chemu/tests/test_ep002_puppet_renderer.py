import importlib.util
from pathlib import Path
p=Path(__file__).parents[1]/"tools/ep002_puppet_renderer.py"
spec=importlib.util.spec_from_file_location("renderer",p)
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
def test_character_sheets_exist():
    assert all(x.is_file() for x in m.SHEETS.values())
def test_motion_timeline_is_not_still_hold():
    assert m.FPS==24 and m.DURATION>=30
    assert len(set(m.SHEETS))==5
