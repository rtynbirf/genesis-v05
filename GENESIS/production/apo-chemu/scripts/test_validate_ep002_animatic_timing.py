#!/usr/bin/env python3
"""Regression tests for EP002 animatic EDL validation."""
import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("validate_ep002_animatic_timing.py")
SPEC = importlib.util.spec_from_file_location("ep002_validator", SCRIPT)
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)

DURATIONS = [5,7,6, 7,9,8, 10,12,10,8, 8,14,10,6, 12,12,10,8, 8,8,10, 8,8,8, 8,6,4]
CUE_GROUPS = [[1],[2,3],[], [4],[5],[6,7], [8],[9],[10],[11], [12],[13],[14,15],[16], [17],[18],[19],[20], [21],[22,23],[24,25], [26],[27],[], [28],[29],[30]]
SCENE_RANGES = [(1,3),(4,7),(8,11),(12,16),(17,20),(21,25),(26,27),(28,30)]
IDS = ["01A","01B","01C","02A","02B","02C","03A","03B","03C","03D","04A","04B","04C","04D","05A","05B","05C","05D","06A","06B","06C","07A","07B","07C","08A","08B","08C"]

def fixture():
    rows=[]
    cursor=0
    for i,(shot,duration,cues) in enumerate(zip(IDS,DURATIONS,CUE_GROUPS)):
        scene=int(shot[:2])
        start=cursor
        cursor+=duration
        refs=" ".join(f"v{n:02d}" for n in cues)
        rows.append(f"| {shot} | {start//60:02d}:{start%60:02d} | {cursor//60:02d}:{cursor%60:02d} | {duration} | action {refs} |")
    rows += ["| ID01 | 03:50 | 04:05 | 15 | series ident |","| ID02 | 04:05 | 04:20 | 15 | series ident |"]
    edl="# EDL\n\n"+"\n".join(rows)+"\n\nAdult visible; never point light at eyes. No strobing. 9:16 safe area."
    cues=[]
    for scene,(lo,hi) in enumerate(SCENE_RANGES,1):
        for n in range(lo,hi+1):
            cues.append(f"| v{n:02d}_s{scene}_voice.wav | {scene} | 2.0 s |")
    return edl,"\n".join(cues)

class ValidatorTests(unittest.TestCase):
    def test_valid_complete_edl(self):
        edl,cues=fixture()
        self.assertEqual(MOD.validate(edl,cues),[])

    def test_rejects_timeline_gap_or_overlap(self):
        edl,cues=fixture()
        edl=edl.replace("| 01B | 00:05 |","| 01B | 00:06 |")
        self.assertTrue(any("gap/overlap" in e for e in MOD.validate(edl,cues)))

    def test_rejects_missing_cue(self):
        edl,cues=fixture()
        edl=edl.replace("v30","v31")
        self.assertTrue(any("cue" in e.lower() for e in MOD.validate(edl,cues)))

    def test_rejects_wrong_scene_cue(self):
        edl,cues=fixture()
        edl=edl.replace("v01","v04")
        self.assertTrue(any("belongs to scene" in e for e in MOD.validate(edl,cues)))

    def test_rejects_overlong_timeline(self):
        edl,cues=fixture()
        edl=edl.replace("| ID02 | 04:05 | 04:20 | 15 |","| ID02 | 04:05 | 04:21 | 16 |")
        self.assertTrue(any("260s" in e for e in MOD.validate(edl,cues)))

if __name__ == "__main__":
    unittest.main(verbosity=2)
