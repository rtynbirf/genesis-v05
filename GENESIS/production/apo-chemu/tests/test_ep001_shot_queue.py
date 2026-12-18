import importlib.util
from pathlib import Path
P=Path(__file__).resolve().parents[1]/"build_ep001_shot_queue.py"
spec=importlib.util.spec_from_file_location("shotqueue",P); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
def test_canonical_shotlist_is_35_contiguous_shots():
    rows=m.parse()
    assert len(rows)==35
    assert rows[0]["start_seconds"]==0 and rows[-1]["end_seconds"]==260
    assert sum(x["duration_frames"] for x in rows)==6500
def test_no_gaps_or_overlaps():
    assert m.validate(m.parse())==[]
def test_each_shot_has_editorial_and_asset_instructions():
    for shot in m.parse():
        assert shot["action"]
        assert shot["framing"]
        assert shot["notes"]
